"""Phase 1 automated verification for AgriVeda ChromaDB + multilingual-e5-small RAG.

Tests run directly against the real persisted `backend/chroma_db/` without mocking.
"""

from __future__ import annotations

from pathlib import Path

import chromadb
import pytest

from backend.ingest import (
    CHROMA_DIR,
    COLLECTION_NAME,
    get_embedding_function,
    ingest,
)


@pytest.fixture(scope="module")
def agri_collection():
    """Load the real persisted `agri_knowledge` collection on CPU."""
    assert CHROMA_DIR.exists(), f"ChromaDB directory missing at {CHROMA_DIR}. Run backend/ingest.py first."
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    embedding_fn = get_embedding_function()
    return client.get_collection(name=COLLECTION_NAME, embedding_function=embedding_fn)


def test_collection_populated_with_e5_passages(agri_collection) -> None:
    """Verify collection exists, has chunks across all 4 pillars, and uses `passage: ` prefix."""
    count = agri_collection.count()
    assert count > 0

    stored = agri_collection.get(include=["documents", "metadatas"])
    docs = stored["documents"]
    metas = stored["metadatas"]
    assert len(docs) == count
    assert all(doc.startswith("passage: ") for doc in docs), "Every stored chunk must start with 'passage: '"

    categories = {m["category"] for m in metas}
    assert categories == {"crops", "pests", "fertilizers", "schemes"}


def test_english_pm_kisan_retrieval(agri_collection) -> None:
    """English PM-KISAN query retrieves the PM-KISAN chunk with cosine distance < 0.40."""
    res = agri_collection.query(
        query_texts=["query: PM-KISAN installment amount"],
        n_results=3,
        include=["documents", "metadatas", "distances"],
    )
    top_doc = res["documents"][0][0]
    top_meta = res["metadatas"][0][0]
    top_dist = res["distances"][0][0]

    assert top_meta["category"] == "schemes"
    assert "6,000" in top_doc or "PM-KISAN" in top_doc
    assert top_dist < 0.40, f"Expected distance < 0.40, got {top_dist:.4f}"


def test_telugu_cross_lingual_paddy_disease_retrieval(agri_collection) -> None:
    """Telugu query for paddy leaf spot medicine retrieves English Paddy disease chunk (< 0.40)."""
    res = agri_collection.query(
        query_texts=["query: వరి పంటకు ఆకు మచ్చ తెగులు మందు"],
        n_results=3,
        include=["documents", "metadatas", "distances"],
    )
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    distances = res["distances"][0]

    assert any(
        m["category"] == "pests" and ("Paddy" in d or "Tricyclazole" in d or "Mancozeb" in d)
        for d, m in zip(docs, metas)
    ), f"Expected English paddy pest/disease chunk in top 3, got: {metas}"
    assert distances[0] < 0.40, f"Expected top cosine distance < 0.40, got {distances[0]:.4f}"


def test_hindi_cross_lingual_paddy_fertilizer_retrieval(agri_collection) -> None:
    """Hindi query for paddy urea dose retrieves English paddy fertilizer chunk (< 0.40)."""
    res = agri_collection.query(
        query_texts=["query: धान की फसल के लिए यूरिया खाद की मात्रा"],
        n_results=3,
        include=["documents", "metadatas", "distances"],
    )
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    distances = res["distances"][0]

    assert any(
        m["category"] == "fertilizers" and ("Paddy" in d or "Urea" in d)
        for d, m in zip(docs, metas)
    ), f"Expected English paddy fertilizer chunk in top 3, got: {metas}"
    assert distances[0] < 0.40, f"Expected top cosine distance < 0.40, got {distances[0]:.4f}"


def test_category_metadata_filter_schemes(agri_collection) -> None:
    """Category metadata filter `where={'category': 'schemes'}` returns only scheme documents."""
    res = agri_collection.query(
        query_texts=["query: crop loan and insurance subsidy"],
        n_results=5,
        where={"category": "schemes"},
        include=["metadatas", "documents"],
    )
    metas = res["metadatas"][0]
    assert len(metas) > 0
    assert all(m["category"] == "schemes" for m in metas)


def test_ingest_is_idempotent(agri_collection) -> None:
    """Re-running `ingest()` upserts cleanly without duplicating chunks."""
    before = agri_collection.count()
    after = ingest()
    assert after == before
