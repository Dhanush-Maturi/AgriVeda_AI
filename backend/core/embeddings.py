"""Cloud embedding helper (`gemini-embedding-001` with offline deterministic fallback)."""

from __future__ import annotations

import logging
import math
from typing import Literal

from backend.core.config import settings

logger = logging.getLogger("agriveda.embeddings")

CLOUD_EMBED_MODEL = "gemini-embedding-001"
CLOUD_EMBED_DIM = 768


def _l2_normalize(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in vec))
    if norm <= 0.0:
        return vec
    return [x / norm for x in vec]


def embed_hashing_fallback(texts: list[str]) -> list[list[float]]:
    """Deterministic zero-API-call 768-dim fallback vectors via scikit-learn HashingVectorizer."""
    if not texts:
        return []
    from sklearn.feature_extraction.text import HashingVectorizer

    hv = HashingVectorizer(
        n_features=CLOUD_EMBED_DIM,
        alternate_sign=False,
        norm="l2",
        ngram_range=(1, 2),
    )
    mat = hv.transform(texts)
    return mat.toarray().tolist()


def embed_cloud_texts(
    texts: list[str],
    task_type: Literal["RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"] = "RETRIEVAL_QUERY",
    batch_size: int = 27,
) -> list[list[float]]:
    """Embed texts using Gemini `gemini-embedding-001` at 768 dimensions."""
    if not texts:
        return []
    api_key = settings.GEMINI_API_KEY.strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is required when RAG_MODE=cloud.")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    out: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        resp = client.models.embed_content(
            model=CLOUD_EMBED_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=CLOUD_EMBED_DIM,
            ),
        )
        embeddings = getattr(resp, "embeddings", None) or []
        for item in embeddings:
            vals = list(getattr(item, "values", None) or [])
            if len(vals) != CLOUD_EMBED_DIM:
                raise RuntimeError(
                    f"Unexpected cloud embedding dimension {len(vals)} (expected {CLOUD_EMBED_DIM})."
                )
            out.append(_l2_normalize(vals))

    if len(out) != len(texts):
        raise RuntimeError(f"Expected {len(texts)} cloud embeddings, received {len(out)}.")
    return out
