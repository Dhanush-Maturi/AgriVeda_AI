"""Stage 3 & Stage 4 Structured Generator + Ollama Offline Fallback (`backend/services/generator.py`)."""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import re
import time
from typing import Any

import httpx
from google import genai
from google.genai import types
from groq import AsyncGroq
from pydantic import BaseModel, ConfigDict

from backend.core.config import settings
from backend.land_service import get_land_profile
from backend.router import search_web_grounded
from backend.schemas import AgriResponse, RouteDecision
from backend.services.geo_ml import predict_crop_from_telemetry
from backend.services.rag import retrieve_and_rerank
from backend.services.router import route_query

logger = logging.getLogger("agriveda.generator")

_TELUGU_SCRIPT_RE = re.compile(r"[\u0C00-\u0C7F]")
_HINDI_SCRIPT_RE = re.compile(r"[\u0900-\u097F]")

DEFAULT_LOCATION = {"lat": 16.5062, "lon": 80.6480}
CLOUD_TIMEOUT_SEC = 26.0
CLOUD_VISION_TIMEOUT_SEC = 28.0
OLLAMA_TIMEOUT_SEC = 35.0
GROQ_VISION_MODEL = "qwen/qwen3.8-27b"

_CROP_REC_RE = re.compile(
    r"\b(which crop|best crop|suitable crop|recommend.*crop|what to grow|what to sow|crop selection|soil suitability|ml)\b",
    re.IGNORECASE,
)
_GENERIC_IMAGE_PROMPTS = {
    "",
    "analyze this crop leaf image for disease, symptoms, and safe treatment dosage.",
    "analyze this crop leaf image for disease, symptoms, and treatment dosage.",
    "identify the crop leaf disease, severity, and practical treatment steps from this photo.",
    "ఈ పంట ఆకు ఫోటోను పరిశీలించి తెగులు, తీవ్రత మరియు నివారణ చర్యలు చెప్పండి.",
    "इस फसल की पत्ती की फोटो देखकर रोग, गंभीरता और उपचार के उपाय बताएं।",
    "analyze the attached leaf image.",
}


def _is_photo_only_query(query: str) -> bool:
    norm = re.sub(r"\s+", " ", (query or "").strip().lower())
    return norm in _GENERIC_IMAGE_PROMPTS


class _GroqMetricPair(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: str
    value: str


class _GroqWireOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    direct_answer: str
    action_steps: list[str]
    key_metrics: list[_GroqMetricPair] | None
    warning: str | None


class _GeminiMetricPair(BaseModel):
    label: str
    value: str


class _GeminiWireOut(BaseModel):
    direct_answer: str
    action_steps: list[str]
    key_metrics: list[_GeminiMetricPair] | None = None
    warning: str | None = None


def _wire_to_agri_response(wire: _GroqWireOut | _GeminiWireOut, source_used: str) -> AgriResponse:
    metrics_dict: dict[str, str] | None = None
    if wire.key_metrics:
        metrics_dict = {
            m.label.strip(): m.value.strip()
            for m in wire.key_metrics
            if m.label.strip() and m.value.strip()
        } or None

    steps = [s.strip() for s in wire.action_steps if s.strip()][:3]
    warning = wire.warning.strip() if wire.warning and wire.warning.strip() else None

    return AgriResponse(
        direct_answer=wire.direct_answer.strip(),
        action_steps=steps,
        key_metrics=metrics_dict,
        warning=warning,
        source_used=source_used,
    )


_LANG_LABELS: dict[str, str] = {
    "en": "English",
    "te": "Telugu (తెలుగు script)",
    "hi": "Hindi (हिन्दी / Devanagari script)",
    "ta": "Tamil (தமிழ் script)",
    "kn": "Kannada (ಕನ್ನಡ script)",
    "mr": "Marathi (मराठी script)",
}


def _build_system_prompt(language: str, rag_missed: bool = False, has_image: bool = False) -> str:
    lang_code = (language or "en").lower().split("-")[0]
    lang_label = _LANG_LABELS.get(lang_code, lang_code)
    grounding_rule = (
        "Local ICAR RAG cards did not match this specific crop or topic. "
        "Provide helpful, accurate guidance from standard ICAR agronomic knowledge (and any Live Web Search Snippets if provided), "
        "and include a concise warning recommending confirmation with a local soil test or KVK. "
        if rag_missed
        else "Base dosages, timings, and scheme rules on the provided Verified Agricultural Knowledge and telemetry when available. "
    )
    vision_rule = (
        "Examine the uploaded photo honestly first. Describe ONLY what is genuinely visible in the photo; "
        "if it is healthy, blurry, or not a crop/plant leaf, state clearly what is actually shown instead of inventing a plant disease or chemical spray. "
        if has_image
        else ""
    )
    return (
        "You are AgriVeda, a precision agricultural advisor. "
        f"CRITICAL: Write ALL output text (direct_answer, action_steps, warning, and key_metrics) strictly in {lang_label}, "
        "even if the farmer query or retrieved context snippets are in English. "
        f"{vision_rule}"
        f"{grounding_rule}"
        "NEVER ask the farmer to supply NPK schedules, fertilizer dosages, or technical agricultural data. "
        "No greetings, filler, or generic advice. "
        "Answer EVERY part of a multi-part question completely. "
        "When live weather telemetry is provided alongside spraying, fertilizer, or crop questions: "
        "state the live spray suitability FIRST in direct_answer with exact temperature (°C), live precipitation (mm) and rain chance (%), and wind speed (km/h), "
        "followed by the exact agronomic dosage/steps; AND include those live weather metrics inside key_metrics alongside any dosage/price metrics. Never invent or cite an unrequested 'Estimated Rainfall' value when live rain chance is reported. "
        "When answering market/mandi price questions using Live Web Search Snippets: "
        "report exact ₹/quintal prices (min, max, modal/average), market name, and latest report date in direct_answer and key_metrics (Modal Price / Average Price, Market, Date). "
        "If the exact requested city mandi has no same-day listing in the snippets, report the nearest major AP/regional mandi rate present in the snippets (e.g., Guntur Mirchi Yard or Andhra Pradesh average) with the market name and date clearly stated instead of saying 'not available'. "
        "Always write agricultural dosages in plain farmer-friendly units such as g/litre, ml/litre, kg/acre, and g/acre (NEVER use superscripts like L⁻¹ or acre⁻¹). "
        "Keep direct_answer concise (2-3 short sentences covering all parts) and action_steps to max 3 short steps under 15 words each."
    )


def _build_user_prompt(
    query: str,
    rag_context: str,
    ml_summary: str,
    web_context: str,
) -> str:
    sections: list[str] = []
    if rag_context:
        rag_hdr = (
            "Verified Agricultural Knowledge (Cloud RAG):"
            if settings.is_cloud_rag()
            else "Verified Agricultural Knowledge (RAG + FlashRank):"
        )
        sections.append(f"{rag_hdr}\n{rag_context}")
    if ml_summary:
        sections.append(f"Satellite & Crop ML Telemetry Summary:\n{ml_summary}")
    if web_context:
        sections.append(f"Live Web Search Snippets:\n{web_context}")
    if not sections:
        sections.append("No external tool context was required or available.")
    sections.append(f"Farmer Query:\n{query.strip()}")
    return "\n\n".join(sections)


async def _gather_satellite_ml(
    location: dict[str, Any] | None,
    soil_data: dict[str, Any] | None,
    language: str,
    force_offline: bool,
    include_ml: bool = True,
) -> str:
    """Fetch Open-Meteo/SoilGrids telemetry; include ML crops only when crop suitability is requested."""
    lat = float((location or {}).get("lat", DEFAULT_LOCATION["lat"]))
    lon = float((location or {}).get("lon", DEFAULT_LOCATION["lon"]))

    satellite_payload: dict[str, Any] = {}
    merged_soil: dict[str, Any] | None = dict(soil_data) if soil_data else None
    spray_note = ""

    try:
        profile = await get_land_profile(
            lat=lat,
            lon=lon,
            force_offline=force_offline,
            lang=language,
        )
        weather = profile.get("weather") or {}
        if weather:
            satellite_payload = {
                "temperature": weather.get("temperature_2m"),
                "humidity": weather.get("relative_humidity_2m"),
                "rainfall": weather.get("precipitation"),
                "precipitation_probability": weather.get("precipitation_probability"),
                "wind_speed_10m": weather.get("wind_speed_10m"),
                "soil_moisture": weather.get("soil_moisture_0_to_1cm"),
            }
        sg = profile.get("soilgrids") or {}
        if sg or merged_soil:
            merged_soil = {**(sg or {}), **(merged_soil or {})}
        advisories = profile.get("advisories") or []
        spray_note = next(
            (a.get("message") for a in advisories if a.get("type") == "spray_window" and a.get("message")),
            "",
        )
    except Exception:
        spray_note = ""

    if not satellite_payload and location:
        satellite_payload = {
            k: v
            for k, v in location.items()
            if k in {"ndvi", "temperature", "humidity", "rainfall", "rain_chance", "wind_speed_10m"}
        }

    if not include_ml:
        t = satellite_payload.get("temperature")
        h = satellite_payload.get("humidity")
        p = satellite_payload.get("rainfall")
        rp = satellite_payload.get("precipitation_probability")
        w = satellite_payload.get("wind_speed_10m")
        w_parts = [f"Live Weather ({lat:.2f}°, {lon:.2f}°)"]
        if t is not None:
            w_parts.append(f"Temp: {float(t):.1f}°C")
        if h is not None:
            w_parts.append(f"Humidity: {float(h):.0f}%")
        if p is not None:
            w_parts.append(f"Precipitation: {float(p):.1f} mm")
        if rp is not None:
            w_parts.append(f"Rain Chance: {float(rp):.0f}%")
        if w is not None:
            w_parts.append(f"Wind: {float(w):.1f} km/h")
        if spray_note:
            w_parts.append(f"Spray Window: {spray_note}")
        return " | ".join(w_parts)

    summary = await asyncio.to_thread(predict_crop_from_telemetry, satellite_payload, merged_soil)
    prefix = f"Location ({lat:.2f}°, {lon:.2f}°)"
    if spray_note:
        return f"{prefix} | {summary} | Spray Window: {spray_note}"
    return f"{prefix} | {summary}"


async def _gather_web_snippets(english_query: str, intent: str = "") -> tuple[str, str]:
    """Run grounded web search (10m TTL cache + Gemini Search primary + ddgs fallback)."""
    return await search_web_grounded(english_query, intent=intent, max_results=5)


_GEMINI_GEO_BLOCKED_UNTIL = 0.0


def _call_gemini_structured_sync(
    system_prompt: str,
    user_prompt: str,
    image_bytes: bytes | None,
) -> _GeminiWireOut:
    global _GEMINI_GEO_BLOCKED_UNTIL
    if time.monotonic() < _GEMINI_GEO_BLOCKED_UNTIL:
        raise RuntimeError("Gemini temporarily skipped (region unsupported cooldown)")
    api_key = settings.GEMINI_API_KEY.strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not configured")

    client = genai.Client(api_key=api_key)
    contents: list[Any] = []
    if image_bytes:
        contents.append(types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"))
    contents.append(user_prompt)

    candidates: list[str] = []
    vision_order = (
        "gemini-2.5-flash",
        "gemini-flash-lite-latest",
        settings.GEMINI_VISION_MODEL,
        "gemini-3-flash-preview",
        "gemini-flash-latest",
    )
    text_order = (
        "gemini-flash-lite-latest",
        "gemini-3.1-flash-lite",
        settings.GEMINI_VISION_MODEL,
        "gemini-3-flash-preview",
        "gemini-flash-latest",
    )
    for m in (vision_order if image_bytes else text_order):
        if m and m not in candidates:
            candidates.append(m)

    http_ms = 20000 if image_bytes else 12000
    last_exc: Exception | None = None
    for model_name in candidates:
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.2,
                    response_mime_type="application/json",
                    response_schema=_GeminiWireOut,
                    http_options={"timeout": http_ms},
                ),
            )
            raw_text = (getattr(resp, "text", None) or "").strip()
            if raw_text:
                return _GeminiWireOut.model_validate_json(raw_text)
        except Exception as exc:
            last_exc = exc
            msg = str(exc)
            if "FAILED_PRECONDITION" in msg or "location is not supported" in msg:
                _GEMINI_GEO_BLOCKED_UNTIL = time.monotonic() + 600.0
                break
            continue
    raise last_exc or RuntimeError("Empty Gemini structured response")


def _parse_json_to_agri_response(raw_text: str, source_used: str) -> AgriResponse:
    cleaned = (raw_text or "").strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        cleaned = fence.group(1).strip()
    data = json.loads(cleaned)
    raw_metrics = data.get("key_metrics")
    metrics_dict: dict[str, str] | None = None
    if isinstance(raw_metrics, dict):
        metrics_dict = {
            str(k).strip(): str(v).strip()
            for k, v in raw_metrics.items()
            if str(k).strip() and v is not None and str(v).strip()
        } or None
    elif isinstance(raw_metrics, list):
        tmp: dict[str, str] = {}
        for item in raw_metrics:
            if isinstance(item, dict) and item.get("label") and item.get("value") is not None:
                tmp[str(item["label"]).strip()] = str(item["value"]).strip()
        metrics_dict = tmp or None
    steps_raw = data.get("action_steps") or []
    steps = [str(s).strip() for s in steps_raw if str(s).strip()][:3]
    warn_raw = data.get("warning")
    warning = str(warn_raw).strip() if warn_raw and str(warn_raw).strip() else None
    direct = str(data.get("direct_answer") or "").strip()
    if not direct:
        raise ValueError("Missing direct_answer in Groq Vision output")
    return AgriResponse(
        direct_answer=direct,
        action_steps=steps,
        key_metrics=metrics_dict,
        warning=warning,
        source_used=source_used,
    )


async def _call_groq_vision_structured(
    system_prompt: str,
    user_prompt: str,
    image_bytes: bytes,
    source_used: str,
) -> AgriResponse:
    api_key = settings.GROQ_API_KEY.strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not configured")
    b64 = base64.b64encode(image_bytes).decode("ascii")
    vision_sys = (
        f"{system_prompt} Return ONLY valid JSON with keys: "
        '{"direct_answer": string, "action_steps": [string], "key_metrics": object|null, "warning": string|null}.'
    )
    async with AsyncGroq(api_key=api_key, timeout=CLOUD_VISION_TIMEOUT_SEC) as client:
        completion = await asyncio.wait_for(
            client.chat.completions.create(
                model=GROQ_VISION_MODEL,
                messages=[
                    {"role": "system", "content": vision_sys},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": user_prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                        ],
                    },
                ],
                temperature=0.2,
                max_tokens=900,
                response_format={"type": "json_object"},
            ),
            timeout=CLOUD_VISION_TIMEOUT_SEC,
        )
    raw = (completion.choices[0].message.content or "").strip()
    return _parse_json_to_agri_response(raw, source_used=source_used)


_VISION_UNAVAILABLE: dict[str, dict[str, Any]] = {
    "en": {
        "direct_answer": "Live photo analysis is temporarily unavailable right now. Please tap retry or switch to the Describe tab to enter visible symptoms for text guidance.",
        "action_steps": [
            "Tap Upload Leaf again to retry cloud photo analysis",
            "Or switch to the Describe tab and pick visible symptoms for offline guidance",
        ],
        "warning": "No disease or chemical dosage can be diagnosed from the photo while cloud Vision is unreachable.",
    },
    "te": {
        "direct_answer": "ప్రస్తుతం లైవ్ ఫోటో విశ్లేషణ తాత్కాలికంగా అందుబాటులో లేదు. దయచేసి మళ్లీ ప్రయత్నించండి లేదా ఆఫ్‌లైన్ సలహా కోసం 'వివరించండి' ట్యాబ్‌లో లక్షణాలను నమోదు చేయండి.",
        "action_steps": [
            "క్లౌడ్ ఫోటో విశ్లేషణ కోసం మళ్లీ ఆకు ఫోటో అప్‌లోడ్ చేయండి",
            "లేదా 'వివరించండి' ట్యాబ్‌కు మారి కనిపించే ఆకు లక్షణాలను ఎంచుకోండి",
        ],
        "warning": "క్లౌడ్ విజన్ అందుబాటులో లేనప్పుడు ఫోటో ఆధారంగా వ్యాధి లేదా మందు మోతాదు నిర్ధారించబడదు.",
    },
    "hi": {
        "direct_answer": "लाइव फोटो विश्लेषण अभी अस्थायी रूप से उपलब्ध नहीं है। कृपया पुनः प्रयास करें या ऑफ़लाइन सलाह के लिए 'लक्षण बताएं' टैब में दिख रहे लक्षण चुनें।",
        "action_steps": [
            "क्लाउड फोटो जांच के लिए पत्ती की फोटो दोबारा अपलोड करें",
            "या 'लक्षण बताएं' टैब पर जाकर पत्तियों के लक्षण चुनें",
        ],
        "warning": "क्लाउड विज़न अनुपलब्ध होने पर फोटो से किसी रोग या कीटनाशक मात्रा का अनुमान नहीं लगाया जा सकता।",
    },
}


async def _call_groq_structured(
    system_prompt: str,
    user_prompt: str,
) -> _GroqWireOut:
    api_key = settings.GROQ_API_KEY.strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not configured")

    candidates: list[str] = []
    for m in (settings.GROQ_MODEL, "openai/gpt-oss-120b", "openai/gpt-oss-20b"):
        if m and m not in candidates:
            candidates.append(m)

    last_exc: Exception | None = None
    async with AsyncGroq(api_key=api_key, timeout=CLOUD_TIMEOUT_SEC) as client:
        for model_name in candidates:
            try:
                completion = await asyncio.wait_for(
                    client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=0.2,
                        max_tokens=1500,
                        response_format={
                            "type": "json_schema",
                            "json_schema": {
                                "name": "agri_response",
                                "strict": True,
                                "schema": _GroqWireOut.model_json_schema(),
                            },
                        },
                    ),
                    timeout=CLOUD_TIMEOUT_SEC,
                )
                raw_content = (completion.choices[0].message.content or "").strip()
                if raw_content:
                    return _GroqWireOut.model_validate_json(raw_content)
            except Exception as exc:
                last_exc = exc
                continue
    raise last_exc or RuntimeError("Empty Groq structured response")


async def _call_ollama_structured(
    system_prompt: str,
    user_prompt: str,
    source_used: str,
) -> AgriResponse:
    """Call local Ollama with JSON schema constraint and validate into `AgriResponse`."""
    if not settings.ENABLE_OLLAMA:
        raise RuntimeError("Ollama disabled via ENABLE_OLLAMA=false")

    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    schema = AgriResponse.model_json_schema()
    payload = {
        "model": settings.OLLAMA_MODEL,
        "stream": False,
        "format": schema,
        "messages": [
            {
                "role": "system",
                "content": (
                    f"{system_prompt} Return ONLY valid JSON matching the AgriResponse schema "
                    "(direct_answer, action_steps, key_metrics, warning, source_used)."
                ),
            },
            {"role": "user", "content": user_prompt},
        ],
        "options": {"temperature": 0.2},
    }
    async with httpx.AsyncClient(timeout=OLLAMA_TIMEOUT_SEC) as client:
        resp = await asyncio.wait_for(client.post(url, json=payload), timeout=OLLAMA_TIMEOUT_SEC)
        resp.raise_for_status()
        data = resp.json()

    content = ((data.get("message") or {}).get("content") or "").strip()
    if not content:
        raise RuntimeError("Empty Ollama response")

    parsed = AgriResponse.model_validate_json(content)
    parsed.source_used = source_used
    return parsed


def _build_offline_cards_fallback(
    rag_context: str,
    ml_summary: str,
    web_context: str,
    source_used: str,
) -> AgriResponse:
    """Honest deterministic fallback if cloud AND local Ollama are both unavailable."""
    snippets = [line.strip() for line in rag_context.splitlines() if line.strip()][:3]
    if snippets:
        return AgriResponse(
            direct_answer=snippets[0][:240],
            action_steps=[s[:110] for s in snippets],
            key_metrics=None,
            warning="Offline fallback active without live LLM synthesis; showing verified ICAR cards.",
            source_used=source_used,
        )
    if ml_summary:
        return AgriResponse(
            direct_answer=ml_summary,
            action_steps=["Verify field moisture and soil nutrients before sowing."],
            key_metrics=None,
            warning="Offline ML fallback active; cloud LLM unreachable.",
            source_used=source_used,
        )
    if web_context:
        first_line = web_context.splitlines()[0][:240]
        return AgriResponse(
            direct_answer=first_line,
            action_steps=["Confirm local mandi/weather rates with local officer."],
            key_metrics=None,
            warning=None,
            source_used=source_used,
        )
    return AgriResponse(
        direct_answer="Unable to synthesize a response while both cloud AI and local Ollama are offline.",
        action_steps=["Check internet connection or start local Ollama (qwen2.5:3b)."],
        key_metrics=None,
        warning="Both cloud LLMs and offline Ollama are unavailable.",
        source_used=source_used,
    )


_GREETINGS: dict[str, dict[str, Any]] = {
    "en": {
        "direct_answer": "Namaste! I am AgriVeda, your AI farming advisor for crop diseases, weather spray timing, fertilizers, and live mandi rates.",
        "action_steps": [
            "Upload a leaf photo or describe symptoms for crop disease diagnosis",
            "Ask about today's weather spray window or best crops for your soil",
            "Check live mandi prices or government schemes like PM-KISAN and PMFBY",
        ],
    },
    "te": {
        "direct_answer": "నమస్కారం! నేను అగ్రివేద, పంట తెగుళ్లు, వాతావరణ స్ప్రే సమయం, ఎరువులు మరియు మండి ధరలపై సలహాలిచ్చే మీ AI వ్యవసాయ సహాయకుడిని.",
        "action_steps": [
            "ఆకు ఫోటో అప్‌లోడ్ చేసి తెగులు గుర్తింపు మరియు మందు మోతాదు తెలుసుకోండి",
            "మీ పొలం వాతావరణం బట్టి స్ప్రే సమయం మరియు అనువైన పంటలను చూడండి",
            "ఈరోజు మండి ధరలు లేదా PM-KISAN, PMFBY పథకాల వివరాలు అడగండి",
        ],
    },
    "hi": {
        "direct_answer": "नमस्ते! मैं एग्रीवेदा, फसल रोग, मौसम छिड़काव सलाह, खाद और ताज़ा मंडी भाव बताने वाला आपका AI कृषि सलाहकार हूँ।",
        "action_steps": [
            "तुरंत रोग पहचान और दवा मात्रा के लिए पत्ती की फोटो अपलोड करें",
            "खेत के मौसम के अनुसार छिड़काव का समय और सही फसल जानें",
            "ताज़ा मंडी भाव या PM-KISAN और PMFBY योजनाओं के बारे में पूछें",
        ],
    },
}


_OUT_OF_SCOPE: dict[str, dict[str, Any]] = {
    "en": {
        "direct_answer": "I am AgriVeda, a dedicated farming assistant—I can only help with crops, soil, weather, fertilizers, schemes, and mandi prices.",
        "action_steps": [
            "Ask about paddy leaf spots or pest control dosages",
            "Check today's weather spray timing for your field",
            "Ask for cotton mandi prices or PM-KISAN scheme details",
        ],
    },
    "te": {
        "direct_answer": "నేను అగ్రివేద వ్యవసాయ సహాయకుడిని—పంటలు, నేల, వాతావరణం, ఎరువులు, ప్రభుత్వ పథకాలు మరియు మండి ధరలపై మాత్రమే సహాయం చేయగలను.",
        "action_steps": [
            "వరి ఆకు మచ్చలు లేదా తెగులు మందు మోతాదు గురించి అడగండి",
            "మీ పొలంలో ఈరోజు స్ప్రే సమయం తెలుసుకోండి",
            "పత్తి మండి ధరలు లేదా PM-KISAN వివరాలు అడగండి",
        ],
    },
    "hi": {
        "direct_answer": "मैं एग्रीवेदा कृषि सहायक हूँ—मैं केवल फसल, मिट्टी, मौसम, खाद, सरकारी योजनाओं और मंडी भाव में मदद कर सकता हूँ।",
        "action_steps": [
            "धान के पत्ती धब्बों या कीटनाशक मात्रा के बारे में पूछें",
            "अपने खेत के लिए आज छिड़काव का सही समय जानें",
            "कपास के मंडी भाव या PM-KISAN योजना की जानकारी पूछें",
        ],
    },
}


async def generate_agri_response(
    query: str,
    image_bytes: bytes | None = None,
    location: dict[str, Any] | None = None,
    soil_data: dict[str, Any] | None = None,
    force_offline: bool = False,
    preferred_language: str | None = None,
) -> AgriResponse:
    """Execute the full 6-stage AgriVeda pipeline and return a strict `AgriResponse`."""
    # Step A: Intent & Language Router (0 external calls when force_offline=True)
    decision: RouteDecision = await route_query(
        query,
        has_image=bool(image_bytes),
        force_offline=force_offline,
        preferred_language=preferred_language,
    )

    # Ensure Telugu/Hindi script in query always routes to regional language (Gemini) even if UI is on "en"
    if _TELUGU_SCRIPT_RE.search(query or ""):
        decision.language = "te"
    elif _HINDI_SCRIPT_RE.search(query or ""):
        decision.language = "hi"

    if decision.intent == "out_of_scope" and not image_bytes:
        lang_key = decision.language.lower().split("-")[0]
        tpl = _OUT_OF_SCOPE.get(lang_key, _OUT_OF_SCOPE["en"])
        return AgriResponse(
            direct_answer=tpl["direct_answer"],
            action_steps=list(tpl["action_steps"]),
            key_metrics=None,
            warning=None,
            source_used="AgriVeda Guardrail",
        )

    if decision.intent == "general" and not image_bytes:
        lang_key = decision.language.lower().split("-")[0]
        tpl = _GREETINGS.get(lang_key, _GREETINGS["en"])
        return AgriResponse(
            direct_answer=tpl["direct_answer"],
            action_steps=list(tpl["action_steps"]),
            key_metrics=None,
            warning=None,
            source_used="AgriVeda Assistant",
        )

    # Step B: Selective Context Gathering (run ONLY flagged tools concurrently)
    photo_only = bool(image_bytes and _is_photo_only_query(query))
    include_ml = (not photo_only) and (
        decision.intent == "weather_geo"
        or bool(_CROP_REC_RE.search(f"{query} {decision.english_query}"))
    )

    if photo_only:
        decision.use_rag = False
        decision.use_satellite = False
        decision.use_web_search = False

    rag_task = (
        asyncio.to_thread(retrieve_and_rerank, decision.english_query)
        if decision.use_rag
        else asyncio.sleep(0, result="")
    )
    sat_task = (
        _gather_satellite_ml(location, soil_data, decision.language, force_offline, include_ml=include_ml)
        if decision.use_satellite
        else asyncio.sleep(0, result="")
    )
    web_task = (
        _gather_web_snippets(decision.english_query, intent=decision.intent)
        if (decision.use_web_search and not force_offline)
        else asyncio.sleep(0, result=("", ""))
    )

    rag_context, ml_summary, web_result = await asyncio.gather(rag_task, sat_task, web_task)
    web_context, web_source = web_result if isinstance(web_result, tuple) else (web_result, "")

    rag_hit = bool(decision.use_rag and rag_context and rag_context.strip())
    rag_missed = bool(decision.use_rag and not rag_hit)

    # Smart RAG-Miss Fallback (Online): trigger targeted web search if RAG missed and web wasn't already run
    if rag_missed and not force_offline and not web_context:
        try:
            web_context, web_source = await _gather_web_snippets(
                decision.english_query or query,
                intent=decision.intent,
            )
        except Exception:
            web_context, web_source = "", ""

    tools_used: list[str] = []
    if rag_hit:
        tools_used.append("RAG" if settings.is_cloud_rag() else "RAG + FlashRank")
    if decision.use_satellite:
        tools_used.append("Satellite + ML" if include_ml else "Live Weather")
    if web_context:
        tools_used.append(web_source or "Web Search")
    elif rag_missed and not force_offline:
        tools_used.append("General AI")
    if image_bytes and not photo_only:
        tools_used.append("Vision")

    if not tools_used and decision.intent == "weather_geo":
        tools_used.append("Satellite + ML")

    # Step C: Strict System + Context Prompt
    system_prompt = _build_system_prompt(decision.language, rag_missed=rag_missed, has_image=bool(image_bytes))
    user_prompt = (
        "Inspect the attached uploaded photo honestly and respond in the requested JSON fields."
        if photo_only
        else _build_user_prompt(query, rag_context, ml_summary, web_context)
    )

    # Step D: Model Routing + Strict Schema
    if not force_offline:
        use_gemini_primary = bool(image_bytes) or decision.language.lower() != "en"
        call_timeout = CLOUD_VISION_TIMEOUT_SEC if image_bytes else CLOUD_TIMEOUT_SEC
        try:
            if use_gemini_primary:
                wire = await asyncio.wait_for(
                    asyncio.to_thread(_call_gemini_structured_sync, system_prompt, user_prompt, image_bytes),
                    timeout=call_timeout,
                )
                vision_tools = [*tools_used, "Vision"] if (image_bytes and "Vision" not in tools_used) else tools_used
                source_used = " + ".join([*vision_tools, "Gemini"])
            else:
                wire = await _call_groq_structured(system_prompt, user_prompt)
                source_used = " + ".join([*tools_used, "Groq"])
            return _wire_to_agri_response(wire, source_used=source_used)
        except Exception as exc:
            logger.warning(
                "Primary LLM (%s) failed (%s): %s",
                "Gemini" if use_gemini_primary else "Groq",
                type(exc).__name__,
                str(exc)[:200],
            )
            if image_bytes:
                try:
                    groq_src = "Groq Vision" if not tools_used else " + ".join([*tools_used, "Groq Vision"])
                    return await _call_groq_vision_structured(
                        system_prompt, user_prompt, image_bytes, source_used=groq_src
                    )
                except Exception as gexc:
                    logger.warning("Groq Vision fallback failed (%s): %s", type(gexc).__name__, str(gexc)[:200])
            else:
                # Cross-cloud fallback for text queries if primary provider had a transient 503/504
                try:
                    if use_gemini_primary:
                        wire = await _call_groq_structured(system_prompt, user_prompt)
                        source_used = " + ".join([*tools_used, "Groq"])
                    else:
                        wire = await asyncio.wait_for(
                            asyncio.to_thread(_call_gemini_structured_sync, system_prompt, user_prompt, None),
                            timeout=CLOUD_TIMEOUT_SEC,
                        )
                        source_used = " + ".join([*tools_used, "Gemini"])
                    return _wire_to_agri_response(wire, source_used=source_used)
                except Exception:
                    pass

    # Hard Safety Guardrail: NEVER route photo-only uploads to text-only Ollama or fake disease cards
    if photo_only:
        lang_key = decision.language.lower().split("-")[0]
        tpl = _VISION_UNAVAILABLE.get(lang_key, _VISION_UNAVAILABLE["en"])
        return AgriResponse(
            direct_answer=tpl["direct_answer"],
            action_steps=list(tpl["action_steps"]),
            key_metrics=None,
            warning=tpl["warning"],
            source_used="Vision Unavailable",
        )

    # Step E: Ollama Offline Fallback on cloud timeout / 429 / network error (text/Describe only)
    offline_tools = [t for t in tools_used if t != "Vision"] if image_bytes else tools_used
    ollama_source = " + ".join([*offline_tools, "Offline Ollama"])
    try:
        res = await _call_ollama_structured(system_prompt, user_prompt, source_used=ollama_source)
        if image_bytes:
            notice = "Cloud Vision AI was temporarily unavailable; this guidance is from typed symptom text only."
            res.warning = f"{notice} {res.warning}".strip() if res.warning else notice
        return res
    except Exception:
        fallback_source = " + ".join([*offline_tools, "Offline Fallback"])
        res = _build_offline_cards_fallback(
            rag_context=rag_context,
            ml_summary=ml_summary,
            web_context=web_context,
            source_used=fallback_source,
        )
        if image_bytes:
            notice = "Cloud Vision AI was temporarily unavailable; showing local ICAR text reference."
            res.warning = f"{notice} {res.warning}".strip() if res.warning else notice
        return res
