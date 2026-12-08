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
    "tea": ("tea", "తేయాకు", "चाय"),
    "coffee": ("coffee", "కాఫీ", "कॉफी"),
    "rubber": ("rubber",),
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
    "crops", "recommended", "recommend", "spray", "best", "give", "tell",
}

_NON_EN_AGRI_HINTS: tuple[tuple[str, str], ...] = (
    (r"ఎరువ|ఖాద|खाद|उर्वरक", "fertilizer npk urea dap mop"),
    (r"తెగు|మచ్చ|పురుగు|रोग|कीट|धब्ब", "pest disease blast spot spray control"),
    (r"పంట|విత్త|साग|बुवाई|बोवाई", "cultivation sowing calendar"),
    (r"నీరు|నీటి|సిंच|सिंचाई|drip", "irrigation drip water"),
    (r"బీమా|రుణ|కిసాన్|किसान|बीमा|ऋण", "pm-kisan pmfby kcc scheme"),
)

_cloud_index_lock = threading.Lock()
_cloud_index_cache: dict[str, Any] | None = None


def _tokenize_bm25(text: str) -> list[str]:
    return [
        tok
        for tok in re.findall(r"[a-z0-9]+|[^\W\d_]+", (text or "").lower())
        if len(tok) >= 2 and tok not in _LEXICAL_STOPWORDS
    ]


def _get_cloud_index() -> dict[str, Any]:
    """Build deterministic in-memory TF-IDF + BM25 index over the 54 ICAR chunks (zero API calls)."""
    global _cloud_index_cache
    if _cloud_index_cache is not None:
        return _cloud_index_cache

    with _cloud_index_lock:
        if _cloud_index_cache is None:
            import math
            from collections import Counter

            from sklearn.feature_extraction.text import TfidfVectorizer

            from backend.ingest import build_records

            ids, documents, metadatas = build_records(prefix_passage=False)
            combined_texts: list[str] = []
            bm25_docs: list[Counter[str]] = []
            df: Counter[str] = Counter()
            doc_lens: list[int] = []
            for doc, meta in zip(documents, metadatas):
                full_text = _collapse_whitespace(doc)
                title = str((meta or {}).get("title") or "")
                hay = f"{title} {full_text}".strip()
                combined_texts.append(hay)
                toks = _tokenize_bm25(hay)
                counts = Counter(toks)
                bm25_docs.append(counts)
                doc_lens.append(len(toks))
                for t in counts:
                    df[t] += 1

            n_docs = max(1, len(combined_texts))
            avgdl = sum(doc_lens) / n_docs if doc_lens else 1.0
            idf = {t: math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5)) for t, freq in df.items()}

            word_vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
            char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
            word_mat = word_vec.fit_transform(combined_texts)
            char_mat = char_vec.fit_transform(combined_texts)

            _cloud_index_cache = {
                "ids": ids,
                "documents": documents,
                "metadatas": metadatas,
                "combined_texts": combined_texts,
                "bm25_docs": bm25_docs,
                "doc_lens": doc_lens,
                "avgdl": avgdl,
                "idf": idf,
                "word_vec": word_vec,
                "char_vec": char_vec,
                "word_mat": word_mat,
                "char_mat": char_mat,
            }
    return _cloud_index_cache


def _expand_cloud_query(query: str, requested_crops: list[str]) -> str:
    """Append canonical English crop & agronomy hints when query contains Telugu/Hindi scripts."""
    parts = [query.strip()]
    if requested_crops:
        for crop in requested_crops:
            aliases = _CROP_ALIASES.get(crop, (crop,))
            parts.extend(a for a in aliases if a.isascii())
    if not query.isascii():
        for pat, eng in _NON_EN_AGRI_HINTS:
            if re.search(pat, query):
                parts.append(eng)
    return " ".join(parts).strip()


def search_cloud_candidates(cleaned_query: str, top_k: int = 3) -> list[dict[str, Any]]:
    """Deterministic zero-API-call TF-IDF (word + char_wb) + BM25 + crop-alias search."""
    idx = _get_cloud_index()
    requested_crops = _detect_requested_crops(cleaned_query)
    expanded_q = _expand_cloud_query(cleaned_query, requested_crops)

    q_word = idx["word_vec"].transform([expanded_q])
    q_char = idx["char_vec"].transform([expanded_q])
    word_sims = (idx["word_mat"] @ q_word.T).toarray().ravel()
    char_sims = (idx["char_mat"] @ q_char.T).toarray().ravel()

    q_toks = _tokenize_bm25(expanded_q)
    k1, b = 1.5, 0.75
    raw_bm25: list[float] = []
    for counts, dlen in zip(idx["bm25_docs"], idx["doc_lens"]):
        s = 0.0
        for tok in q_toks:
            tf = counts.get(tok, 0)
            if tf <= 0:
                continue
            idf_v = idx["idf"].get(tok, 0.0)
            denom = tf + k1 * (1.0 - b + b * (dlen / max(1.0, idx["avgdl"])))
            s += idf_v * ((tf * (k1 + 1.0)) / denom)
        raw_bm25.append(s)
    max_bm25 = max(raw_bm25) if raw_bm25 else 0.0

    scored: list[tuple[float, int]] = []
    for i, (hay, w_sim, c_sim, bm_val) in enumerate(zip(idx["combined_texts"], word_sims, char_sims, raw_bm25)):
        if not _passage_matches_crops(hay, requested_crops):
            continue
        bm_norm = (bm_val / max_bm25) if max_bm25 > 0.0 else 0.0
        combined = (0.45 * float(w_sim)) + (0.25 * float(c_sim)) + (0.30 * bm_norm)
        min_thresh = 0.12 if requested_crops else 0.16
        if combined < min_thresh:
            continue
        scored.append((combined, i))

    if not scored:
        return []
    scored.sort(key=lambda pair: pair[0], reverse=True)
    results: list[dict[str, Any]] = []
    for score, i in scored[: min(top_k, 3)]:
        meta_copy = dict(idx["metadatas"][i] or {})
        full_text = _collapse_whitespace(idx["documents"][i])
        meta_copy["_full_text"] = full_text
        results.append(
            {
                "id": idx["ids"][i],
                "score": round(float(score), 4),
                "text": full_text,
                "meta": meta_copy,
            }
        )
    return results


def _retrieve_cloud(
    cleaned_query: str,
    collection: Any,
    total: int,
    initial_k: int,
    top_k: int,
) -> str:
    """Retrieve verified ICAR chunks in cloud mode deterministically with zero external API failures."""
    hits = search_cloud_candidates(cleaned_query=cleaned_query, top_k=top_k)
    if not hits:
        return ""
    return _format_passages(hits)


def retrieve_and_rerank(
    query: str,
    initial_k: int = 16,
    top_k: int = 3,
    min_score: float = 0.5,
) -> str:
    """Query active ICAR knowledge base (`local` E5+FlashRank or `cloud` TF-IDF+BM25)."""
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        return ""

    if settings.is_cloud_rag():
        return _retrieve_cloud(
            cleaned_query=cleaned_query,
            collection=None,
            total=54,
            initial_k=initial_k,
            top_k=top_k,
        )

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
