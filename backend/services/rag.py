"""Stage 2 Multilingual RAG + FlashRank Reranker (`backend/services/rag.py`)."""

from __future__ import annotations

import re
import threading
from pathlib import Path
from typing import Any

from flashrank import Ranker, RerankRequest

from backend.core.config import REPO_ROOT
from backend.router import get_chroma_collection

FLASHRANK_MODEL = "ms-marco-MultiBERT-L-12"
FLASHRANK_CACHE_DIR = REPO_ROOT / ".cache" / "flashrank"
FLASHRANK_MAX_PASSAGE_CHARS = 450

_ranker_lock = threading.Lock()
_ranker_instance: Ranker | None = None


def get_ranker() -> Ranker:
    """Lazily initialize and return the singleton CPU ONNX FlashRank ranker."""
    global _ranker_instance
    if _ranker_instance is not None:
        return _ranker_instance

    with _ranker_lock:
        if _ranker_instance is None:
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


def retrieve_and_rerank(
    query: str,
    initial_k: int = 5,
    top_k: int = 3,
    min_score: float = 0.5,
) -> str:
    """Query ChromaDB for `initial_k` candidates and rerank to top `top_k` via FlashRank."""
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        return ""

    collection = get_chroma_collection()
    total = collection.count()
    if total == 0:
        return ""

    res = collection.query(
        query_texts=[f"query: {cleaned_query}"],
        n_results=min(initial_k, total),
        include=["documents", "metadatas"],
    )

    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    if not docs:
        return ""

    passages = []
    for i, (doc, meta) in enumerate(zip(docs, metas)):
        full_text = _collapse_whitespace(doc)
        meta_copy = dict(meta or {})
        meta_copy["_full_text"] = full_text
        passages.append(
            {
                "id": i,
                "text": full_text[:FLASHRANK_MAX_PASSAGE_CHARS],
                "meta": meta_copy,
            }
        )
    _, formatted_context = rerank_candidates(
        query=cleaned_query,
        passages=passages,
        top_k=top_k,
        min_score=min_score,
    )
    return formatted_context
