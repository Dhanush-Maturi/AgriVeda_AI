"""Stage 2 Multilingual RAG + FlashRank (local) / Cloud Cosine-Lexical (cloud) Reranker."""

from __future__ import annotations

import re
import threading
from pathlib import Path
from typing import Any

from backend.core.config import REPO_ROOT, settings
from backend.router import get_chroma_collection

FLASHRANK_MODEL = "ms-marco-MultiBERT-L-12"
FLASHRANK_CACHE_DIR = REPO_ROOT / ".cache" / "flashrank"
FLASHRANK_MAX_PASSAGE_CHARS = 450

_ranker_lock = threading.Lock()
_ranker_instance: Any = None


def get_ranker() -> Any:
    """Lazily initialize and return the singleton CPU ONNX FlashRank ranker (local mode only)."""
    global _ranker_instance
    if _ranker_instance is not None:
        return _ranker_instance

    with _ranker_lock:
        if _ranker_instance is None:
            from flashrank import Ranker

            FLASHRANK_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            _ranker_instance = Ranker(
                model_name=FLASHRANK_MODEL,
                cache_dir=str(FLASHRANK_CACHE_DIR),
            )
    return _ranker_instance


def _collapse_whitespace(text: str) -> str:
    cleaned = text.removeprefix("passage: ").strip()
    return re.sub(r"\s+", " ", cleaned).strip()


def rerank_candidates(
    query: str,
    passages: list[dict[str, Any]],
    top_k: int = 3,
    min_score: float = 0.5,
) -> tuple[list[dict[str, Any]], str]:
    """Rerank formatted passages with FlashRank and apply threshold + fallback rules."""
    if not passages:
        return [], ""

    from flashrank import RerankRequest

    ranker = get_ranker()
    results = ranker.rerank(RerankRequest(query=query.strip(), passages=passages))
    if not results:
        return [], ""

    # Keep only passages meeting min_score, capped to top_k (max 3)
    kept = [r for r in results if float(r.get("score", 0.0)) >= min_score][: min(top_k, 3)]

    # Safe fallback: if all passages fall below min_score, keep top-1 if score >= 0.3
    if not kept:
        best = results[0]
        if float(best.get("score", 0.0)) >= 0.3:
            kept = [best]
        else:
            return [], ""

    lines: list[str] = []
    for idx, item in enumerate(kept, start=1):
        meta = item.get("meta") or {}
        title = str(meta.get("title") or "").strip()
        source = str(meta.get("source") or "").strip()
        header = f"{title} ({source})" if title and source else title or source
        text = _collapse_whitespace(str(meta.get("_full_text") or item.get("text") or ""))
        prefix = f"[{idx}] {header}: " if header else f"[{idx}] "
        lines.append(f"{prefix}{text}")

    return kept, "\n".join(lines)


_CROP_ALIASES: dict[str, tuple[str, ...]] = {
    "paddy": ("paddy", "rice", "వరి", "धान"),
    "wheat": ("wheat", "గోధుమ", "गेहूं", "गेहूँ"),
    "maize": ("maize", "corn", "మొక్కజొన్న", "मक्का"),
    "cotton": ("cotton", "పత్తి", "कपास"),
    "chilli": ("chilli", "chili", "mirchi", "మిర్చి", "मिर्च"),
    "tomato": ("tomato", "టమాట", "టొమాట", "टमाटर"),
    "groundnut": ("groundnut", "peanut", "వేరుశనగ", "మూంగ్ఫలీ", "मूंगफली"),
    "sugarcane": ("sugarcane", "sugar cane", "చెరకు", "गन्ना"),
    "banana": ("banana", "plantain", "అరటి", "केला"),
    "turmeric": ("turmeric", "పసుపు", "हल्दी"),
    "onion": ("onion", "ఉల్లి", "प्याज"),
    "potato": ("potato", "బంగాళదుంప", "आलू"),
    "soybean": ("soybean", "soya", "सोयाबीन"),
    "pigeonpea": ("pigeonpea", "redgram", "red gram", "toor", "కంది", "अरहर", "तूर"),
    "chickpea": ("chickpea", "bengal gram", "శనగ", "चना"),
    "mustard": ("mustard", "ఆవాలు", "सरसों"),
    "mango": ("mango", "మామిడి", "आम"),
    "coconut": ("coconut", "కొబ్బరి", "नारियल"),
}


def _detect_requested_crops(query: str) -> list[str]:
    q_low = (query or "").lower()
    matched: list[str] = []
    for canonical, aliases in _CROP_ALIASES.items():
        for alias in aliases:
            if alias.isascii():
                if re.search(rf"\b{re.escape(alias)}s?\b", q_low):
                    matched.append(canonical)
                    break
            elif alias in q_low:
                matched.append(canonical)
                break
    return matched


def _passage_matches_crops(passage_text: str, requested_crops: list[str]) -> bool:
    if not requested_crops:
        return True
    p_low = (passage_text or "").lower()
    for crop in requested_crops:
        for alias in _CROP_ALIASES.get(crop, (crop,)):
            if alias.isascii():
                if re.search(rf"\b{re.escape(alias)}s?\b", p_low):
                    return True
            elif alias in p_low:
                return True
    return False


def _format_passages(items: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for idx, item in enumerate(items, start=1):
        meta = item.get("meta") or {}
        title = str(meta.get("title") or "").strip()
        source = str(meta.get("source") or "").strip()
        header = f"{title} ({source})" if title and source else title or source
        text = _collapse_whitespace(str(meta.get("_full_text") or item.get("text") or ""))
        prefix = f"[{idx}] {header}: " if header else f"[{idx}] "
        lines.append(f"{prefix}{text}")
    return "\n".join(lines)


_LEXICAL_STOPWORDS = {
    "what", "which", "when", "where", "how", "should", "for", "and", "the",
    "with", "from", "this", "that", "into", "about", "need", "use", "crop",
}


def _lexical_overlap_boost(query: str, text: str) -> float:
    tokens = [
        tok
        for tok in re.findall(r"[a-z0-9]+|[^\W\d_]+", (query or "").lower())
        if len(tok) >= 3 and tok not in _LEXICAL_STOPWORDS
    ]
    if not tokens:
        return 0.0
    hay = (text or "").lower()
    hits = sum(1 for tok in tokens if tok in hay)
    return 0.15 * (hits / len(tokens))


def _retrieve_cloud(
    cleaned_query: str,
    collection: Any,
    total: int,
    initial_k: int,
    top_k: int,
) -> str:
    """Query 768-dim Gemini embeddings + crop-alias filter + cosine & lexical rank."""
    from backend.core.embeddings import embed_cloud_texts

    q_vec = embed_cloud_texts([cleaned_query], task_type="RETRIEVAL_QUERY")[0]
    res = collection.query(
        query_embeddings=[q_vec],
        n_results=min(initial_k, total),
        include=["documents", "metadatas", "distances"],
    )
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]
    if not docs:
        return ""

    requested_crops = _detect_requested_crops(cleaned_query)
    scored: list[tuple[float, dict[str, Any]]] = []
    for doc, meta, dist in zip(docs, metas, dists):
        full_text = _collapse_whitespace(doc)
        meta_copy = dict(meta or {})
        title = str(meta_copy.get("title") or "")
        combined_text = f"{title} {full_text}"
        if not _passage_matches_crops(combined_text, requested_crops):
            continue
        cosine_sim = max(0.0, 1.0 - float(dist))
        min_cos = 0.30 if requested_crops else 0.42
        if cosine_sim < min_cos:
            continue
        score = cosine_sim + _lexical_overlap_boost(cleaned_query, combined_text)
        meta_copy["_full_text"] = full_text
        scored.append((score, {"text": full_text, "meta": meta_copy}))

    if not scored:
        return ""
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return _format_passages([item for _, item in scored[: min(top_k, 3)]])


def retrieve_and_rerank(
    query: str,
    initial_k: int = 16,
    top_k: int = 3,
    min_score: float = 0.5,
) -> str:
    """Query active ChromaDB collection (`local` FlashRank or `cloud` cosine+lexical rank)."""
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        return ""

    collection = get_chroma_collection()
    total = collection.count()
    if total == 0:
        return ""

    if settings.is_cloud_rag():
        return _retrieve_cloud(
            cleaned_query=cleaned_query,
            collection=collection,
            total=total,
            initial_k=initial_k,
            top_k=top_k,
        )

    res = collection.query(
        query_texts=[f"query: {cleaned_query}"],
        n_results=min(initial_k, total),
        include=["documents", "metadatas"],
    )

    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    if not docs:
        return ""

    requested_crops = _detect_requested_crops(cleaned_query)
    passages = []
    for i, (doc, meta) in enumerate(zip(docs, metas)):
        full_text = _collapse_whitespace(doc)
        meta_copy = dict(meta or {})
        title = str(meta_copy.get("title") or "")
        if not _passage_matches_crops(f"{title} {full_text}", requested_crops):
            continue
        meta_copy["_full_text"] = full_text
        passages.append(
            {
                "id": i,
                "text": full_text[:FLASHRANK_MAX_PASSAGE_CHARS],
                "meta": meta_copy,
            }
        )
    if not passages:
        return ""
    _, formatted_context = rerank_candidates(
        query=cleaned_query,
        passages=passages,
        top_k=top_k,
        min_score=min_score,
    )
    if not formatted_context and requested_crops and not cleaned_query.isascii():
        # MS MARCO FlashRank downweights non-Latin scripts; keep top crop-matched E5 hits for offline TE/HI
        return _format_passages(passages[: min(top_k, 2)])
    return formatted_context
