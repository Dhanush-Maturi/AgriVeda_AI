"""Stage 1 Groq Intent Router (`route_query` -> `RouteDecision`)."""

from __future__ import annotations

import asyncio
import re

from groq import AsyncGroq

from backend.core.config import settings
from backend.schemas import RouteDecision

ROUTER_MODEL = "openai/gpt-oss-20b"
ROUTER_TIMEOUT_SEC = 5.0

_GREETING_RE = re.compile(
    r"^(hi|hello|hey|namaste|namaskaram|thanks|thank you|who are you|నమస్తే|నమస్కారం|नमस्ते|हेलो)\b",
    re.IGNORECASE,
)
_DISEASE_RE = re.compile(
    r"(spot|spots|blight|blast|pest|aphid|worm|mildew|yellow|leaf|disease|fungus|తెగు|మచ్చ|ఆకు|रोग|पत्ती|कीट)",
    re.IGNORECASE,
)
_WEATHER_SPRAY_RE = re.compile(
    r"\b(weather|whether|rain|rainy|wind|spray|spraying|temperature|humidity|forecast|today|climate|ndvi)\b",
    re.IGNORECASE,
)
_PRICE_RE = re.compile(
    r"\b(mandi|price|prices|rate|rates|market|apmc|msp|quintal|cost|bhav)\b",
    re.IGNORECASE,
)


def _augment_multi_intent(decision: RouteDecision, raw_query: str) -> RouteDecision:
    """Ensure multi-domain farming queries activate both weather/satellite and live search."""
    if decision.intent in ("general", "out_of_scope"):
        return decision
    combined = f"{raw_query} {decision.english_query}"
    if _WEATHER_SPRAY_RE.search(combined):
        decision.use_satellite = True
    if _PRICE_RE.search(combined):
        decision.use_web_search = True
    return decision


def _detect_script_language(text: str, preferred_language: str | None = None) -> str:
    """Detect Telugu/Hindi Unicode script first; otherwise honor explicit UI language."""
    if any("\u0c00" <= ch <= "\u0c7f" for ch in text):
        return "te"
    if any("\u0900" <= ch <= "\u097f" for ch in text):
        return "hi"
    pref = (preferred_language or "").strip().lower().split("-")[0]
    if pref and pref != "auto":
        return pref
    return "en"


def _apply_language_preference(
    decision: RouteDecision,
    raw_query: str,
    preferred_language: str | None,
) -> RouteDecision:
    """Respect explicit typed script, else enforce UI dropdown language when set."""
    if any("\u0c00" <= ch <= "\u0c7f" for ch in raw_query):
        decision.language = "te"
        return decision
    if any("\u0900" <= ch <= "\u097f" for ch in raw_query):
        decision.language = "hi"
        return decision
    pref = (preferred_language or "").strip().lower().split("-")[0]
    if pref and pref != "auto":
        decision.language = pref
    return decision


def _fallback_decision(query: str, preferred_language: str | None = None) -> RouteDecision:
    return RouteDecision(
        intent="crop_advice",
        language=_detect_script_language(query, preferred_language),
        english_query=query,
        use_rag=True,
        use_satellite=False,
        use_web_search=False,
    )


_SYSTEM_PROMPT = """You are the Stage 1 Intent Router for AgriVeda, an Indian agricultural advisory system.
Analyze the farmer's query (and whether an image is attached) and return a strict RouteDecision JSON object.

Rules:
1. language: Detect the user's input language and output its ISO 639-1 code (e.g. "en", "te", "hi", "ta", "kn", "mr").
2. english_query: Always populate with a clean, typo-corrected English translation/search query for vector RAG and web search.
   - Fix farmer typos and phonetic misspellings cleanly (e.g., "whether" -> "weather", "pestiside" -> "pesticide", "fertlizer" -> "fertilizer", "mandi" -> "mandi price", "spry" -> "spray").
   - Example: "can i spray pesticides today and tell me whether conditions" -> "spray pesticides weather rain wind conditions today".
3. intent: Classify into the best primary category:
   - "crop_advice": sowing, crop recommendation, cultivation calendars, NPK/urea/fertilizers, spraying timing, irrigation, government schemes.
   - "disease": leaf spots, crop diseases, pests, insects, fungal/viral symptoms, or image-based plant diagnosis.
   - "market_price": live mandi prices, commodity rates, MSP news, today's market rates.
   - "weather_geo": NDVI, satellite field health, soil moisture telemetry, or farm location weather/geo checks.
   - "general": ONLY greetings, thanks, or bot-identity questions ("hi", "hello", "namaste", "who are you?", "thanks").
   - "out_of_scope": non-agricultural queries unrelated to farming (politics, CMs/PMs like "cm of AP" or "cm of tamilnadu", movies, sports, coding, general trivia).
4. Multi-Tool Gatekeeping (set MULTIPLE flags to true whenever a query spans domains):
   - use_rag: true for crop diseases, pests, pesticide/fungicide/fertilizer spraying rules, crop cultivation practices, or government schemes.
   - use_satellite: true for ANY mention of weather ("whether"/weather, rain, wind, temperature, humidity), spray suitability today, NDVI, soil moisture, field conditions, OR crop recommendations suited to the farmer's land/soil (which triggers Open-Meteo + crop_model.pkl).
   - use_web_search: true ONLY for live mandi/market prices, current commodity rates, breaking agricultural news, or latest 2025/2026 government scheme updates/deadlines. Keep use_web_search=false for general spraying weather (use_satellite handles live weather!).
   - Examples of REQUIRED multi-tool combinations:
     * "can i spray pesticides today and tell me whether conditions" -> use_rag=true, use_satellite=true, use_web_search=false
     * "which crop is best for my black soil and climate?" -> use_rag=true, use_satellite=true, use_web_search=false
     * "what is today's cotton mandi price in Guntur?" -> use_rag=false, use_satellite=false, use_web_search=true
     * "వరి ఆకులపై మచ్చలు ఉన్నాయి, ఏ మందు వాడాలి?" -> use_rag=true, use_satellite=false, use_web_search=false
     * "cm of tamilnadu" or "cm of AP" -> intent="out_of_scope", use_rag=false, use_satellite=false, use_web_search=false
   - For "general" and "out_of_scope", set ALL THREE (use_rag, use_satellite, use_web_search) to false."""


async def route_query(
    query: str,
    has_image: bool = False,
    force_offline: bool = False,
    preferred_language: str | None = None,
) -> RouteDecision:
    """Classify farmer query into a strict `RouteDecision` using Groq Structured Outputs.

    When `force_offline=True`, returns an immediate deterministic `RouteDecision`
    with zero external network calls.
    """
    cleaned = (query or "").strip()
    if not cleaned and not has_image:
        return RouteDecision(
            intent="general",
            language=_detect_script_language("", preferred_language),
            english_query="",
            use_rag=False,
            use_satellite=False,
            use_web_search=False,
        )

    if force_offline:
        lang = _detect_script_language(cleaned, preferred_language)
        if _GREETING_RE.search(cleaned) and not has_image:
            return RouteDecision(
                intent="general",
                language=lang,
                english_query=cleaned,
                use_rag=False,
                use_satellite=False,
                use_web_search=False,
            )
        intent = "disease" if (has_image or _DISEASE_RE.search(cleaned)) else "crop_advice"
        return RouteDecision(
            intent=intent,
            language=lang,
            english_query=cleaned,
            use_rag=True,
            use_satellite=False,
            use_web_search=False,
        )

    api_key = settings.GROQ_API_KEY.strip()
    if not api_key:
        return _fallback_decision(query, preferred_language)

    user_message = (
        f"Image attached: {'yes' if has_image else 'no'}\n"
        f"Query: {cleaned or 'Analyze the attached leaf image.'}"
    )

    try:
        async with AsyncGroq(api_key=api_key, timeout=ROUTER_TIMEOUT_SEC) as client:
            completion = await asyncio.wait_for(
                client.chat.completions.create(
                    model=ROUTER_MODEL,
                    messages=[
                        {"role": "system", "content": _SYSTEM_PROMPT},
                        {"role": "user", "content": user_message},
                    ],
                    temperature=0,
                    max_tokens=512,
                    response_format={
                        "type": "json_schema",
                        "json_schema": {
                            "name": "route_decision",
                            "strict": True,
                            "schema": RouteDecision.model_json_schema(),
                        },
                    },
                ),
                timeout=ROUTER_TIMEOUT_SEC,
            )
            raw_content = (completion.choices[0].message.content or "").strip()
            if not raw_content:
                return _fallback_decision(query, preferred_language)
            decision = RouteDecision.model_validate_json(raw_content)
            decision = _augment_multi_intent(decision, cleaned)
            return _apply_language_preference(decision, cleaned, preferred_language)
    except Exception:
        return _augment_multi_intent(_fallback_decision(query, preferred_language), cleaned)
