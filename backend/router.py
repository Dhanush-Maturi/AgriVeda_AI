"""AgriVeda 4-tier adaptive router for text RAG and leaf disease vision."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import threading
import time
from io import BytesIO
from pathlib import Path
from typing import Any

# Force CPU-only execution for local embeddings
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import chromadb
import httpx
from ddgs import DDGS
from ddgs.exceptions import DDGSException
from fastapi import HTTPException, UploadFile
from google import genai
from google.genai import types
from groq import AsyncGroq
from PIL import Image, UnidentifiedImageError

from backend.cache import (
    get_cached_answer,
    make_coord_key,
    normalize_category,
    normalize_language,
    save_cached_answer,
)
from backend.core.config import settings
from backend.land_service import get_land_profile
from backend.schemas import ChatRequest, ChatResponse, CitationItem, DiagnoseResponse

_chroma_lock = threading.Lock()
_chroma_client: chromadb.PersistentClient | None = None
_embedding_fn: Any = None
_chroma_collection: chromadb.Collection | None = None
_chroma_cloud_collection: chromadb.Collection | None = None

LANGUAGE_NAMES = {
    "en": "English",
    "te": "Telugu (తెలుగు)",
    "hi": "Hindi (हिन्दी)",
}


def get_chroma_collection() -> chromadb.Collection:
    """Return the singleton ChromaDB collection matching active `RAG_MODE` (`local` vs `cloud`)."""
    global _chroma_client, _embedding_fn, _chroma_collection, _chroma_cloud_collection
    cloud_mode = settings.is_cloud_rag()
    if cloud_mode and _chroma_cloud_collection is not None:
        return _chroma_cloud_collection
    if not cloud_mode and _chroma_collection is not None:
        return _chroma_collection

    with _chroma_lock:
        if _chroma_client is None:
            chroma_dir = settings.resolved_chroma_dir()
            chroma_dir.mkdir(parents=True, exist_ok=True)
            _chroma_client = chromadb.PersistentClient(path=str(chroma_dir))

        if cloud_mode:
            if _chroma_cloud_collection is None:
                _chroma_cloud_collection = _chroma_client.get_or_create_collection(
                    name=settings.CHROMA_CLOUD_COLLECTION,
                    embedding_function=None,
                    metadata={"hnsw:space": "cosine"},
                )
            return _chroma_cloud_collection

        if _chroma_collection is None:
            from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

            _embedding_fn = SentenceTransformerEmbeddingFunction(
                model_name=settings.EMBEDDING_MODEL,
                device="cpu",
                normalize_embeddings=True,
            )
            _chroma_collection = _chroma_client.get_or_create_collection(
                name=settings.CHROMA_COLLECTION,
                embedding_function=_embedding_fn,
                metadata={"hnsw:space": "cosine"},
            )
    return _chroma_collection


def get_chroma_doc_count() -> int:
    """Return total document count for active `RAG_MODE` collection without loading PyTorch."""
    try:
        cloud_mode = settings.is_cloud_rag()
        cached = _chroma_cloud_collection if cloud_mode else _chroma_collection
        if cached is not None:
            c = cached.count()
            if c > 0 or not cloud_mode:
                return c
        chroma_dir = settings.resolved_chroma_dir()
        if (chroma_dir / "chroma.sqlite3").exists():
            client = chromadb.PersistentClient(path=str(chroma_dir))
            c = client.get_collection(name=settings.active_chroma_collection()).count()
            if c > 0 or not cloud_mode:
                return c
        if cloud_mode:
            from backend.services.rag import _get_cloud_index

            return len(_get_cloud_index()["ids"])
        return 0
    except Exception:
        if settings.is_cloud_rag():
            try:
                from backend.services.rag import _get_cloud_index

                return len(_get_cloud_index()["ids"])
            except Exception:
                return 0
        return 0


def query_rag_passages(
    query: str,
    category: str | None = None,
    top_k: int = 4,
) -> tuple[list[CitationItem], float | None]:
    """Query active ChromaDB collection (`local` E5 prefix or `cloud` TF-IDF/BM25 fallback)."""
    if settings.is_cloud_rag():
        from backend.services.rag import search_cloud_candidates

        hits = search_cloud_candidates(query.strip(), top_k=top_k)
        citations = [
            CitationItem(
                id=str(item["id"]),
                title=str((item.get("meta") or {}).get("title", "ICAR Knowledge Card")),
                source=str((item.get("meta") or {}).get("source", "ICAR")),
                category=str((item.get("meta") or {}).get("category", "general")),
                distance=round(max(0.0, 1.0 - float(item.get("score", 0.0))), 4),
                snippet=str(item.get("text") or "").removeprefix("passage: ").strip(),
            )
            for item in hits
        ]
        min_dist = citations[0].distance if citations else None
        return citations, min_dist

    collection = get_chroma_collection()
    if collection.count() == 0:
        return [], None

    norm_cat = normalize_category(category)
    where_filter: dict[str, str] | None = (
        {"category": norm_cat}
        if norm_cat in {"crops", "pests", "fertilizers", "schemes"}
        else None
    )

    res = collection.query(
        query_texts=[f"query: {query.strip()}"],
        n_results=min(top_k, collection.count()),
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )

    ids = (res.get("ids") or [[]])[0]
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]

    citations: list[CitationItem] = []
    for doc_id, raw_doc, meta, dist in zip(ids, docs, metas, dists):
        clean_text = raw_doc.removeprefix("passage: ").strip()
        citations.append(
            CitationItem(
                id=str(doc_id),
                title=str((meta or {}).get("title", "ICAR Knowledge Card")),
                source=str((meta or {}).get("source", "ICAR")),
                category=str((meta or {}).get("category", "general")),
                distance=round(float(dist), 4),
                snippet=clean_text,
            )
        )

    min_dist = citations[0].distance if citations else None
    return citations, min_dist


async def check_connectivity(timeout: float | None = None) -> bool:
    """Fast 1.5s check verifying external internet reachability."""
    probe_timeout = timeout or settings.CONNECTIVITY_TIMEOUT_SEC
    try:
        async with httpx.AsyncClient(timeout=probe_timeout) as client:
            await client.head("https://api.groq.com")
        return True
    except Exception:
        return False


async def check_ollama_available(timeout: float | None = None) -> bool:
    """Check local Ollama availability only when `ENABLE_OLLAMA=true`."""
    if not settings.ENABLE_OLLAMA:
        return False
    probe_timeout = timeout or settings.CONNECTIVITY_TIMEOUT_SEC
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/tags"
    try:
        async with httpx.AsyncClient(timeout=probe_timeout) as client:
            resp = await client.get(url)
        return resp.status_code == 200
    except Exception:
        return False


_WEB_CACHE_TTL_SEC = 600.0
_WEB_GROUNDED_CACHE: dict[str, tuple[float, str, str]] = {}
_GEMINI_GROUNDING_COOLDOWN_UNTIL = 0.0
_AP_NEARBY_CITIES = (
    "vijayawada", "amaravati", "tenali", "mangalagiri", "eluru", "ongole",
    "nellore", "rajahmundry", "kakinada", "tirupati", "kurnool", "anantapur",
    "kadapa", "vizag", "visakhapatnam",
)
_MARKET_STOP = {"today", "today's", "latest", "current", "what", "is", "in", "per", "rupees", "rate", "mandi", "price", "rates", "prices", "market", "of", "the", "for"}


def _dedupe_tokens(text: str) -> str:
    seen: set[str] = set()
    out: list[str] = []
    for raw in (text or "").split():
        norm = raw.strip(".,?!").lower()
        if norm and norm not in seen:
            seen.add(norm)
            out.append(raw.strip(".,?!"))
    return " ".join(out)


def _enrich_search_query(query: str, intent: str = "") -> str:
    """Enrich market_price queries concisely for Gemini Grounding."""
    base = _dedupe_tokens(query)
    if not base or intent != "market_price":
        return base
    existing = {w.lower() for w in base.split()}
    extra = [w for w in ("mandi", "rate", "today", "per", "quintal", "rupees") if w not in existing]
    return f"{base} {' '.join(extra)}".strip()


def _extract_commodity_and_place(query: str) -> tuple[str, str]:
    """Extract concise non-filler tokens (commodity + location) without duplicating mandi/price."""
    tokens = [w.strip(".,?!") for w in (query or "").split() if w.strip(".,?!")]
    core_tokens = [w for w in tokens if w.lower() not in _MARKET_STOP]
    city_tokens = [w for w in core_tokens if w.lower() in _AP_NEARBY_CITIES or w.lower() == "guntur"]
    crop_tokens = [w for w in core_tokens if w not in city_tokens]
    return " ".join(crop_tokens).strip() or " ".join(core_tokens), " ".join(city_tokens).strip()


def search_with_gemini_grounding(query: str) -> str:
    """Query Gemini with built-in Google Search grounding tool for live factual/mandi snippets."""
    global _GEMINI_GROUNDING_COOLDOWN_UNTIL
    if time.monotonic() < _GEMINI_GROUNDING_COOLDOWN_UNTIL:
        return ""
    api_key = settings.GEMINI_API_KEY.strip()
    if not api_key or not query.strip():
        return ""

    logger = logging.getLogger(__name__)
    try:
        client = genai.Client(api_key=api_key)
    except Exception as exc:
        logger.warning("Gemini grounding client init failed: %s", str(exc)[:180])
        return ""
    prompt = (
        f"Search for live, up-to-date facts for: {query.strip()}\n"
        "If asking for mandi or commodity prices in India, return exact ₹/quintal (min, max, modal/average), "
        "market/mandi name, and latest available date. If the exact city has no same-day listing, "
        "also provide the nearest major state/regional mandi rate (for AP cities include Guntur / Andhra Pradesh)."
    )
    candidates: list[str] = []
    for m in ("gemini-flash-lite-latest", "gemini-3.1-flash-lite", settings.GEMINI_VISION_MODEL, "gemini-3-flash-preview", "gemini-flash-latest"):
        if m and m not in candidates:
            candidates.append(m)

    for model_name in candidates:
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config={
                    "tools": [{"google_search": {}}],
                    "temperature": 0.1,
                    "http_options": {"timeout": 12000},
                },
            )
            text = (getattr(resp, "text", None) or "").strip()
            if text and any(ch.isdigit() for ch in text):
                return text[:1200]
        except Exception as exc:
            msg = str(exc)
            logger.warning("Gemini google_search failed (%s): %s", model_name, msg[:180])
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg or "FAILED_PRECONDITION" in msg or "location is not supported" in msg:
                _GEMINI_GROUNDING_COOLDOWN_UNTIL = time.monotonic() + 300.0
                break
    return ""


_NOISE_TOKENS = ("menu", "restaurant", "zomato", "swiggy", "dining", "hotel", "tripadvisor")


def _is_noisy_snippet(title: str, body: str, href: str) -> bool:
    blob = f"{title} {body} {href}".lower()
    return any(tok in blob for tok in _NOISE_TOKENS)


def _ddgs_search_sync(
    query: str,
    max_results: int = 5,
    intent: str = "",
) -> list[dict[str, str]]:
    """Run concise `ddgs` queries with valid 9.x backends and agricultural noise filtering."""
    logger = logging.getLogger(__name__)
    base = _dedupe_tokens(query)
    crop_part, place_part = _extract_commodity_and_place(base)
    q_lower = base.lower()

    attempts: list[tuple[str, str]] = []
    is_price_query = intent == "market_price" or any(
        tok in q_lower for tok in ("mandi", "price", "rate", "apmc", "quintal", "msp", "bhav")
    )
    if is_price_query and crop_part:
        if place_part:
            attempts.append((f"{crop_part} mandi rate quintal apmc {place_part}", "duckduckgo,yahoo"))
        else:
            attempts.append((f"{crop_part} mandi rate quintal apmc India", "duckduckgo,yahoo"))
        if any(city in q_lower for city in _AP_NEARBY_CITIES) or not place_part:
            attempts.append((f"{crop_part} mandi price Andhra Pradesh Guntur", "duckduckgo,yahoo"))
        if place_part:
            attempts.append((f"{crop_part} mandi price {place_part}", "auto"))
    else:
        attempts.append((base, "duckduckgo,yahoo"))
        attempts.append((f"{crop_part or base} India", "auto"))

    results: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    deadline = time.monotonic() + 8.0
    for q_try, backend_try in attempts:
        if time.monotonic() >= deadline and results:
            break
        q_clean = _dedupe_tokens(q_try)
        key = (q_clean.lower(), backend_try)
        if not q_clean or key in seen:
            continue
        seen.add(key)
        try:
            res = DDGS(timeout=6).text(
                q_clean,
                region="in-en",
                backend=backend_try,
                max_results=max_results,
            )
            filtered_batch = [
                it
                for it in (res or [])
                if not _is_noisy_snippet(
                    str(it.get("title") or ""),
                    str(it.get("body") or it.get("snippet") or ""),
                    str(it.get("href") or ""),
                )
            ]
            if filtered_batch:
                results.extend(filtered_batch)
                has_price = any(
                    ("quintal" in str(it.get("body") or "").lower() or "₹" in str(it.get("body") or ""))
                    for it in results
                )
                if intent != "market_price" or has_price:
                    break
        except DDGSException as exc:
            logger.warning("DDGSException (backend=%s, query=%r): %s", backend_try, q_clean, exc)
        except Exception as exc:
            logger.warning("DDGS search error (backend=%s, query=%r): %s", backend_try, q_clean, exc)

    results.sort(
        key=lambda it: (
            "₹" in str(it.get("body") or "") or "quintal" in str(it.get("body") or "").lower(),
        ),
        reverse=True,
    )
    cleaned: list[dict[str, str]] = []
    seen_titles: set[str] = set()
    for item in results:
        title = str(item.get("title") or "").strip()
        body = str(item.get("body") or item.get("snippet") or "").strip()
        href = str(item.get("href") or "").strip()
        if _is_noisy_snippet(title, body, href):
            continue
        dedup_k = (href or title).lower()
        if (title or body) and dedup_k not in seen_titles:
            seen_titles.add(dedup_k)
            cleaned.append({"title": title, "body": body, "href": href})
            if len(cleaned) >= max_results:
                break
    return cleaned


async def _search_duckduckgo(
    query: str,
    max_results: int = 5,
    intent: str = "",
) -> list[dict[str, str]]:
    """Safely search web via `ddgs` within 10s, logging errors instead of failing silently."""
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(_ddgs_search_sync, query, max_results, intent),
            timeout=10.0,
        )
    except Exception as exc:
        logging.getLogger(__name__).warning("Web search timed out/failed for %r: %r", query, exc)
        return []


async def search_web_grounded(
    query: str,
    intent: str = "",
    max_results: int = 5,
) -> tuple[str, str]:
    """10-min TTL cached web search: `ddgs` primary; optional Gemini Search if enabled."""
    norm = " ".join((query or "").lower().split())
    cache_key = f"{intent}:{norm}"
    now = time.monotonic()

    cached = _WEB_GROUNDED_CACHE.get(cache_key)
    if cached and cached[0] > now:
        return cached[1], cached[2]

    # Optional Gemini Google Search Grounding ONLY when explicitly enabled
    if settings.ENABLE_GEMINI_GROUNDING:
        enriched = _enrich_search_query(query, intent=intent)
        try:
            grounded_text = await asyncio.wait_for(
                asyncio.to_thread(search_with_gemini_grounding, enriched),
                timeout=14.0,
            )
        except Exception:
            grounded_text = ""

        if grounded_text:
            _WEB_GROUNDED_CACHE[cache_key] = (now + _WEB_CACHE_TTL_SEC, grounded_text, "Google Search")
            return grounded_text, "Google Search"

    # Primary keyless search: ddgs
    ddgs_results = await _search_duckduckgo(query, max_results=max_results, intent=intent)
    if ddgs_results:
        formatted = "\n".join(
            f"[{i}] {r['title']}: {r['body'][:240]}"
            for i, r in enumerate(ddgs_results[:max_results], start=1)
        )
        _WEB_GROUNDED_CACHE[cache_key] = (now + _WEB_CACHE_TTL_SEC, formatted, "Web Search")
        return formatted, "Web Search"

    return "", ""


def _build_rag_prompts(
    query: str,
    language: str,
    citations: list[CitationItem],
    geo_context: dict[str, Any] | None = None,
    land_summary: str | None = None,
    web_snippets: list[dict[str, str]] | None = None,
) -> tuple[str, str]:
    """Construct system + user prompt enforcing native language & <250-word bulleted answers."""
    if language in LANGUAGE_NAMES:
        lang_instruction = (
            f"Reply strictly in {LANGUAGE_NAMES[language]} using natural, farmer-friendly wording."
        )
    else:
        lang_instruction = (
            "Detect the farmer's input language (English, Telugu, or Hindi) and reply "
            "natively in that exact same language and script."
        )

    land_system_block = f"\n\nLive Local Farm Profile:\n{land_summary}" if land_summary else ""

    system_prompt = (
        "You are AgriVeda, a trustworthy agricultural advisor for Indian farmers. "
        f"{lang_instruction} "
        "Format your response in concise, bulleted action steps under 250 words using plain clean text (no ** markdown asterisks or backticks). "
        "Base all dosages, timings, and scheme rules strictly on the Verified Context below. "
        "If the context lacks a specific detail, state that honestly rather than guessing."
        f"{land_system_block}"
    )

    context_blocks = [
        f"[{idx + 1}] {c.title} ({c.source}):\n{c.snippet}"
        for idx, c in enumerate(citations[:4])
    ]
    context_text = "\n\n".join(context_blocks) if context_blocks else "No matching cards found."

    web_text = ""
    if web_snippets:
        web_lines = [
            f"[Web {idx + 1}] {item['title']}: {item['body']} ({item['href']})"
            for idx, item in enumerate(web_snippets)
        ]
        web_text = "\n\nLive Web Search Results:\n" + "\n".join(web_lines)

    geo_text = ""
    if geo_context:
        geo_text = f"\n\nLocal Farm Soil & Weather Context:\n{json.dumps(geo_context, ensure_ascii=False)}"

    user_prompt = (
        f"Verified Context:\n{context_text}{web_text}{geo_text}\n\n"
        f"Farmer Question: {query.strip()}"
    )
    return system_prompt, user_prompt


async def _call_groq_chat(system_prompt: str, user_prompt: str) -> tuple[str, float]:
    """Call Groq chat model with bounded timeout and model fallback on 404."""
    candidates = []
    for m in (settings.GROQ_MODEL, "openai/gpt-oss-120b", "qwen/qwen3.8-27b", "llama-3.3-70b-versatile"):
        if m and m not in candidates:
            candidates.append(m)

    last_exc: Exception | None = None
    text = ""
    async with AsyncGroq(api_key=settings.GROQ_API_KEY, timeout=settings.LLM_TIMEOUT_SEC) as client:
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
                        max_tokens=900,
                    ),
                    timeout=settings.LLM_TIMEOUT_SEC,
                )
                text = (completion.choices[0].message.content or "").strip()
                if text:
                    break
            except Exception as exc:
                last_exc = exc
                continue

    if not text:
        raise last_exc or RuntimeError("Empty response from Groq")
    approx_kb = round((len(system_prompt.encode("utf-8")) + len(user_prompt.encode("utf-8")) + len(text.encode("utf-8"))) / 1024.0, 2)
    return text, approx_kb


async def _call_ollama_chat(system_prompt: str, user_prompt: str) -> str:
    """Call local Ollama qwen2.5:3b with bounded timeout."""
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "options": {"temperature": 0.2},
    }
    async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SEC) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    content = (data.get("message", {}) or {}).get("content", "").strip()
    if not content:
        raise RuntimeError("Empty response from Ollama")
    return content


def _format_offline_rag_cards(citations: list[CitationItem], language: str) -> str:
    """Format top 2 verified ChromaDB passages cleanly without fabricating LLM prose."""
    top_cards = citations[:2]
    headers = {
        "te": "ఆఫ్‌లైన్ మోడ్ — ధృవీకరించబడిన ICAR / ప్రభుత్వ మార్గదర్శకాలు:",
        "hi": "ऑफ़लाइन मोड — सत्यापित ICAR / सरकारी दिशानिर्देश:",
        "en": "Offline Mode — Verified ICAR / Govt Reference Cards:",
        "auto": "Offline Mode — Verified ICAR / Govt Reference Cards:",
    }
    if not top_cards:
        empty_msgs = {
            "te": "ఆఫ్‌లైన్ మోడ్‌లో సంబంధిత కార్డులు లభించలేదు. దయచేసి పంట లేదా పథకం పేరుతో మళ్లీ అడగండి.",
            "hi": "ऑफ़लाइन मोड में संबंधित कार्ड नहीं मिले। कृपया फसल या योजना के नाम के साथ पुनः पूछें।",
        }
        return empty_msgs.get(
            language,
            "Offline mode active and no matching verified reference cards were found. Please rephrase with a crop, pest, NPK, or scheme name.",
        )

    lines = [headers.get(language, headers["en"])]
    for card in top_cards:
        lines.append(f"\n• {card.title} ({card.source})")
        for raw_line in card.snippet.splitlines():
            clean = raw_line.strip()
            if clean and clean != card.title:
                if not clean.startswith(("-", "•")):
                    lines.append(f"  - {clean}")
                else:
                    lines.append(f"  {clean}")
    return "\n".join(lines).strip()


async def route_chat(
    request: ChatRequest,
    db_path: Path | None = None,
) -> ChatResponse:
    """Execute the 4-tier AgriVeda waterfall for `/api/chat`."""
    started = time.perf_counter()
    norm_lang = normalize_language(request.language)
    norm_cat = normalize_category(request.category)
    has_coords = request.lat is not None and request.lon is not None
    geo_key = make_coord_key(request.lat, request.lon) if has_coords else ""

    # Tier 1: Local SQLite Cache (0 KB network)
    if not request.force_offline:
        cached = get_cached_answer(
            query=request.query,
            category=norm_cat,
            language=norm_lang,
            geo_key=geo_key,
            db_path=db_path,
        )
        if cached is not None:
            cached_citations = [CitationItem(**c) for c in cached.get("citations", [])]
            elapsed_ms = int((time.perf_counter() - started) * 1000)
            return ChatResponse(
                answer=cached["answer"],
                mode="cache",
                tier_used="cache",
                data_kb=0.0,
                cached=True,
                language=norm_lang,
                lang=norm_lang,
                category=norm_cat,
                min_cosine_distance=cached_citations[0].distance if cached_citations else None,
                web_search_used=False,
                citations=cached_citations,
                latency_ms=elapsed_ms,
            )

    # Optional Geospatial Context Injection when (lat, lon) are supplied
    land_summary: str | None = None
    if has_coords:
        try:
            land_profile = await get_land_profile(
                lat=float(request.lat),  # type: ignore[arg-type]
                lon=float(request.lon),  # type: ignore[arg-type]
                force_offline=request.force_offline,
                lang=norm_lang if norm_lang != "auto" else "en",
                db_path=db_path,
            )
            land_summary = land_profile.get("land_summary") or None
        except Exception:
            land_summary = None

    # Tier 2: ChromaDB Local Vector RAG (`query: ` prefix)
    citations, min_dist = query_rag_passages(
        query=request.query,
        category=norm_cat,
        top_k=4,
    )

    # Tier 3: Adaptive Connectivity Router
    answer_text: str | None = None
    mode: str = "offline_rag_cards"
    data_kb = 0.0
    web_search_used = False
    web_snippets: list[dict[str, str]] = []

    is_online = False
    if not request.force_offline and settings.GROQ_API_KEY:
        is_online = await check_connectivity(timeout=settings.CONNECTIVITY_TIMEOUT_SEC)

    if is_online and settings.GROQ_API_KEY:
        # Safe DuckDuckGo Auto-Search ONLY when online AND best_distance >= 0.40
        if min_dist is None or min_dist >= 0.40:
            web_snippets = await _search_duckduckgo(request.query, max_results=3)
            if web_snippets:
                web_search_used = True

        system_prompt, user_prompt = _build_rag_prompts(
            query=request.query,
            language=norm_lang,
            citations=citations,
            geo_context=request.geo_context,
            land_summary=land_summary,
            web_snippets=web_snippets,
        )
        try:
            answer_text, data_kb = await _call_groq_chat(system_prompt, user_prompt)
            mode = "online_groq"
        except Exception:
            answer_text = None
    else:
        system_prompt, user_prompt = _build_rag_prompts(
            query=request.query,
            language=norm_lang,
            citations=citations,
            geo_context=request.geo_context,
            land_summary=land_summary,
        )

    if answer_text is None:
        if settings.ENABLE_OLLAMA and await check_ollama_available(timeout=settings.CONNECTIVITY_TIMEOUT_SEC):
            try:
                answer_text = await _call_ollama_chat(system_prompt, user_prompt)
                mode = "offline_ollama"
                data_kb = 0.0
            except Exception:
                answer_text = None

    if answer_text is None:
        answer_text = _format_offline_rag_cards(citations, norm_lang)
        mode = "offline_rag_cards"
        data_kb = 0.0

    # Tier 4: Persist valid answers to SQLite cache (skip overwrite during force_offline tests)
    if not request.force_offline and answer_text.strip():
        ttl = 300 if mode == "offline_rag_cards" else 7 * 24 * 3600
        save_cached_answer(
            query=request.query,
            category=norm_cat,
            language=norm_lang,
            answer=answer_text,
            source_mode=mode,
            citations=[c.model_dump() for c in citations],
            ttl_seconds=ttl,
            geo_key=geo_key,
            db_path=db_path,
        )

    elapsed_ms = int((time.perf_counter() - started) * 1000)
    return ChatResponse(
        answer=answer_text,
        mode=mode,  # type: ignore[arg-type]
        tier_used=mode,
        data_kb=data_kb,
        cached=False,
        language=norm_lang,
        lang=norm_lang,
        category=norm_cat,
        min_cosine_distance=min_dist,
        web_search_used=web_search_used,
        citations=citations,
        latency_ms=elapsed_ms,
    )


def _validate_and_prepare_image(raw_bytes: bytes) -> tuple[bytes, str, float, bool]:
    """Validate uploaded image bytes with Pillow and compress to <= 80 KB if > 100 KB."""
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")

    try:
        with Image.open(BytesIO(raw_bytes)) as probe_img:
            probe_img.verify()
        with Image.open(BytesIO(raw_bytes)) as img:
            img.load()
            original_format = (img.format or "JPEG").upper()
            rgb_img = img.convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Invalid or corrupted image file.") from exc

    size_bytes = len(raw_bytes)
    compressed = False
    out_bytes = raw_bytes
    mime_type = "image/jpeg" if original_format == "JPEG" else f"image/{original_format.lower()}"

    if size_bytes > 100 * 1024 or original_format not in {"JPEG", "PNG", "WEBP"}:
        compressed = True
        mime_type = "image/jpeg"
        working = rgb_img
        for max_dim in (1024, 800, 640, 480):
            copy_img = working.copy()
            copy_img.thumbnail((max_dim, max_dim))
            for quality in (82, 68, 55, 42, 30):
                buf = BytesIO()
                copy_img.save(buf, format="JPEG", quality=quality, optimize=True)
                candidate = buf.getvalue()
                out_bytes = candidate
                if len(candidate) <= 80 * 1024:
                    break
            if len(out_bytes) <= 80 * 1024:
                break

    size_kb = round(len(out_bytes) / 1024.0, 2)
    return out_bytes, mime_type, size_kb, compressed


def _parse_gemini_json(raw_text: str) -> dict[str, Any]:
    """Extract structured JSON from Gemini response text safely."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    return {
        "disease_name": "Leaf Inspection Result",
        "confidence": "medium",
        "is_healthy": None,
        "symptoms": [],
        "treatment_steps": [cleaned] if cleaned else [],
        "organic_options": [],
        "prevention": [],
        "summary_text": cleaned[:400],
    }


def _call_gemini_vision_sync(
    image_bytes: bytes,
    mime_type: str,
    prompt: str,
) -> dict[str, Any]:
    """Synchronous Gemini Vision call executed via `asyncio.to_thread` with active model fallback."""
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    candidates = []
    for m in ("gemini-2.5-flash", "gemini-flash-lite-latest", settings.GEMINI_VISION_MODEL, "gemini-3-flash-preview", "gemini-flash-latest", "gemini-3.1-flash-lite"):
        if m and m not in candidates:
            candidates.append(m)

    last_exc: Exception | None = None
    for model_name in candidates:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                    prompt,
                ],
            )
            text = (getattr(response, "text", None) or "").strip()
            if text:
                return _parse_gemini_json(text)
        except Exception as exc:
            last_exc = exc
            msg = str(exc)
            if "FAILED_PRECONDITION" in msg or "location is not supported" in msg:
                break
            continue
    raise last_exc or RuntimeError("Empty response from Gemini Vision")


async def diagnose_leaf(
    image: UploadFile | None,
    query: str | None = None,
    crop: str | None = None,
    language: str = "en",
    force_offline: bool = False,
) -> DiagnoseResponse:
    """Validate/compress leaf image and diagnose via Gemini Vision or offline ChromaDB cards."""
    started = time.perf_counter()
    if image is None or not image.filename:
        raise HTTPException(status_code=400, detail="Missing leaf image file.")

    raw_bytes = await image.read()
    img_bytes, mime_type, size_kb, compressed = _validate_and_prepare_image(raw_bytes)
    norm_lang = normalize_language(language)
    reply_lang = "en" if norm_lang == "auto" else norm_lang
    target_lang_name = LANGUAGE_NAMES.get(reply_lang, "English")

    is_online = False
    if not force_offline and settings.GEMINI_API_KEY:
        is_online = await check_connectivity(timeout=settings.CONNECTIVITY_TIMEOUT_SEC)

    if is_online and settings.GEMINI_API_KEY:
        hint_parts = []
        if crop:
            hint_parts.append(f"Crop: {crop.strip()}")
        if query:
            hint_parts.append(f"Farmer note: {query.strip()}")
        hint_text = " | ".join(hint_parts) if hint_parts else "No extra notes provided."

        vision_prompt = (
            "You are AgriVeda, an Indian plant pathologist. Analyze this leaf image carefully. "
            f"Context: {hint_text}. "
            f"Respond strictly in {target_lang_name} as valid JSON with keys: "
            "disease_name (string), confidence ('high'|'medium'|'low'), is_healthy (boolean), "
            "symptoms (list of strings), treatment_steps (list of strings with exact safe chemical dosages in g/L or mL/L), "
            "organic_options (list of strings), prevention (list of strings), summary_text (string <= 60 words)."
        )
        try:
            parsed = await asyncio.wait_for(
                asyncio.to_thread(_call_gemini_vision_sync, img_bytes, mime_type, vision_prompt),
                timeout=settings.LLM_TIMEOUT_SEC,
            )
            summary = str(parsed.get("summary_text") or parsed.get("disease_name") or "Diagnosis complete.")
            disease_name = str(parsed.get("disease_name") or "Leaf Diagnosis")
            treatment_steps = [str(s) for s in (parsed.get("treatment_steps") or [])]
            diagnosis_text = summary if not treatment_steps else f"{disease_name}: {summary}"

            elapsed_ms = int((time.perf_counter() - started) * 1000)
            return DiagnoseResponse(
                diagnosis=diagnosis_text,
                disease_name=disease_name,
                confidence=str(parsed.get("confidence") or "medium"),
                is_healthy=parsed.get("is_healthy"),
                symptoms=[str(s) for s in (parsed.get("symptoms") or [])],
                treatment_steps=treatment_steps,
                organic_options=[str(s) for s in (parsed.get("organic_options") or [])],
                prevention=[str(s) for s in (parsed.get("prevention") or [])],
                summary_text=summary,
                language=reply_lang,
                lang=reply_lang,
                image_size_kb=size_kb,
                compressed=compressed,
                under_80kb=size_kb <= 80.0,
                mode="online_gemini",
                tier_used="online_gemini",
                citations=[],
                latency_ms=elapsed_ms,
            )
        except Exception:
            pass

    # Honest Offline / Unavailable Fallback (never fabricate visual diagnosis)
    search_hint = " ".join(p for p in [crop, query] if p and p.strip()).strip()
    rag_query = search_hint or "paddy cotton leaf spot blast pest treatment"
    citations, _ = query_rag_passages(rag_query, category="pests", top_k=2)

    offline_titles = {
        "te": "ఆఫ్‌లైన్ మోడ్ — చిత్ర విశ్లేషణ అందుబాటులో లేదు (ICAR తెగులు కార్డులు)",
        "hi": "ऑफ़लाइन मोड — छवि जांच उपलब्ध नहीं है (ICAR कीट कार्ड)",
        "en": "Offline Mode — Visual scan unavailable (Verified ICAR Pest Cards)",
    }
    offline_summaries = {
        "te": "ఇంటర్నెట్/Gemini అందుబాటులో లేనందున ఫోటో విశ్లేషణ చేయలేము. దిగువ ధృవీకరించబడిన ICAR పురుగుమందు సూచనలు చూడండి.",
        "hi": "इंटरनेट/Gemini उपलब्ध न होने से फोटो जांच नहीं हो सकी। नीचे सत्यापित ICAR उपचार कार्ड देखें।",
        "en": "Visual image diagnosis requires online Gemini Vision. Showing verified ICAR pest management cards based on your crop/notes instead.",
    }
    treatment_fallback = [
        f"{c.title}: {c.snippet.splitlines()[1] if len(c.snippet.splitlines()) > 1 else c.snippet[:180]}"
        for c in citations
    ]
    mode = "offline_rag_cards" if citations else "offline_notice"
    elapsed_ms = int((time.perf_counter() - started) * 1000)

    return DiagnoseResponse(
        diagnosis=offline_summaries.get(reply_lang, offline_summaries["en"]),
        disease_name=offline_titles.get(reply_lang, offline_titles["en"]),
        confidence="unavailable",
        is_healthy=None,
        symptoms=[],
        treatment_steps=treatment_fallback,
        organic_options=[],
        prevention=[],
        summary_text=offline_summaries.get(reply_lang, offline_summaries["en"]),
        language=reply_lang,
        lang=reply_lang,
        image_size_kb=size_kb,
        compressed=compressed,
        under_80kb=size_kb <= 80.0,
        mode=mode,  # type: ignore[arg-type]
        tier_used=mode,
        citations=citations,
        latency_ms=elapsed_ms,
    )
