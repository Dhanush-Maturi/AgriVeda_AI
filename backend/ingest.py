"""AgriVeda Phase 1 knowledge base ingestion script.

Reads curated agricultural documents from `backend/data/`, chunks them by
section, prefixes every passage with `"passage: "` for `intfloat/multilingual-e5-small`,
and upserts them idempotently into `backend/chroma_db` (`agri_knowledge`).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

# Force CPU-only execution on resource-constrained laptops
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import chromadb

from backend.core.config import settings

BACKEND_DIR = Path(__file__).resolve().parent
DATA_DIR = BACKEND_DIR / "data"
CHROMA_DIR = BACKEND_DIR / "chroma_db"
COLLECTION_NAME = "agri_knowledge"
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
MAX_CHUNK_CHARS = 900

# Explicit metadata mapping for each knowledge base document
DOCUMENT_CATALOG: dict[str, dict[str, str]] = {
    "paddy_cultivation_calendar.md": {
        "category": "crops",
        "source": "ICAR / PJTSAU",
        "title": "Paddy (Rice) Cultivation Calendar",
    },
    "cotton_cultivation_calendar.md": {
        "category": "crops",
        "source": "ICAR-CICR",
        "title": "Cotton Cultivation Calendar",
    },
    "paddy_pests_blast_bph.md": {
        "category": "pests",
        "source": "ICAR",
        "title": "Paddy Rice Blast, Brown Spot & BPH Management",
    },
    "cotton_bollworm_pests.md": {
        "category": "pests",
        "source": "ICAR-CICR",
        "title": "Cotton Bollworm & Sucking Pest Management",
    },
    "paddy_npk_urea_schedule.md": {
        "category": "fertilizers",
        "source": "ICAR",
        "title": "Paddy Stage-Wise NPK & Split Urea Schedule",
    },
    "cotton_chilli_npk_schedule.md": {
        "category": "fertilizers",
        "source": "ICAR / SAU",
        "title": "Cotton & Chilli NPK and Split Urea Schedule",
    },
    "wheat_cultivation_npk.md": {
        "category": "fertilizers",
        "source": "ICAR-IIWBR",
        "title": "Wheat Cultivation & 21-Day CRI Urea Schedule",
    },
    "maize_cultivation_npk_pests.md": {
        "category": "crops",
        "source": "ICAR-IIMR",
        "title": "Maize Cultivation, NPK Schedule & Pest Management",
    },
    "cotton_comprehensive_guide.md": {
        "category": "crops",
        "source": "ICAR-CICR",
        "title": "Cotton Comprehensive NPK, Pest & Irrigation Guide",
    },
    "chilli_cultivation_npk_pests.md": {
        "category": "crops",
        "source": "ICAR-IIHR",
        "title": "Chilli Cultivation, NPK Schedule & Pest Management",
    },
    "tomato_cultivation_npk_pests.md": {
        "category": "crops",
        "source": "ICAR-IIHR",
        "title": "Tomato Cultivation, NPK Schedule & Pest Management",
    },
    "groundnut_cultivation_npk_pests.md": {
        "category": "crops",
        "source": "ICAR-DGR",
        "title": "Groundnut Cultivation, NPK Schedule & Pest Management",
    },
    "pm_kisan_scheme.md": {
        "category": "schemes",
        "source": "Govt of India (MoA&FW)",
        "title": "PM-KISAN Samman Nidhi Scheme",
    },
    "pmfby_and_kcc_schemes.md": {
        "category": "schemes",
        "source": "Govt of India / RBI",
        "title": "PMFBY Crop Insurance & KCC Credit Card",
    },
}


def get_embedding_function() -> Any:
    """Create the CPU SentenceTransformer embedding function for local E5-small mode."""
    from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

    return SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL,
        device="cpu",
        normalize_embeddings=True,
    )


def chunk_markdown_document(text: str, doc_title: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split a markdown/text document into focused semantic chunks by `##` sections."""
    lines = text.strip().splitlines()
    doc_header = doc_title
    sections: list[tuple[str, list[str]]] = []
    current_heading = ""
    current_lines: list[str] = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("## "):
            doc_header = stripped.lstrip("# ").strip()
            continue
        if stripped.startswith("## "):
            if current_lines:
                sections.append((current_heading, current_lines))
            current_heading = stripped.lstrip("# ").strip()
            current_lines = []
        else:
            if stripped:
                current_lines.append(stripped)

    if current_lines:
        sections.append((current_heading, current_lines))

    if not sections:
        sections = [("", [line.strip() for line in lines if line.strip()])]

    chunks: list[str] = []
    for heading, body_lines in sections:
        prefix = f"{doc_header} — {heading}" if heading else doc_header
        buffer = prefix
        for body_line in body_lines:
            candidate = f"{buffer}\n{body_line}"
            if len(candidate) > max_chars and buffer != prefix:
                chunks.append(buffer.strip())
                buffer = f"{prefix}\n{body_line}"
            else:
                buffer = candidate
        if buffer.strip():
            chunks.append(buffer.strip())

    return chunks


def build_records(
    data_dir: Path = DATA_DIR,
    prefix_passage: bool = True,
) -> tuple[list[str], list[str], list[dict[str, Any]]]:
    """Load and chunk all documents in `data_dir` (with E5 `passage: ` prefix in local mode)."""
    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict[str, Any]] = []

    files = sorted(
        p for p in data_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".md", ".txt"}
    )

    for file_path in files:
        meta_info = DOCUMENT_CATALOG.get(file_path.name)
        if not meta_info:
            raise ValueError(f"Unregistered knowledge file in {data_dir}: {file_path.name}")

        raw_text = file_path.read_text(encoding="utf-8")
        raw_chunks = chunk_markdown_document(raw_text, doc_title=meta_info["title"])
        doc_slug = file_path.stem

        for idx, chunk_text in enumerate(raw_chunks):
            chunk_id = f"{doc_slug}__{idx:02d}"
            ids.append(chunk_id)
            documents.append(f"passage: {chunk_text}" if prefix_passage else chunk_text)
            metadatas.append(
                {
                    "category": meta_info["category"],
                    "source": meta_info["source"],
                    "title": meta_info["title"],
                    "filename": file_path.name,
                    "chunk_index": idx,
                    "lang": "en",
                }
            )

    return ids, documents, metadatas


def ingest(
    data_dir: Path = DATA_DIR,
    chroma_dir: Path | None = None,
    collection_name: str | None = None,
) -> int:
    """Idempotently ingest all knowledge base chunks into ChromaDB for active `RAG_MODE`."""
    cloud_mode = settings.is_cloud_rag()
    target_dir = chroma_dir or settings.resolved_chroma_dir()
    target_collection = collection_name or settings.active_chroma_collection()

    target_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(target_dir))

    if cloud_mode:
        from backend.core.embeddings import embed_cloud_texts, embed_hashing_fallback

        ids, documents, metadatas = build_records(data_dir=data_dir, prefix_passage=False)
        if not ids:
            raise RuntimeError(f"No documents found to ingest in {data_dir}")
        collection = client.get_or_create_collection(
            name=target_collection,
            embedding_function=None,
            metadata={"hnsw:space": "cosine"},
        )
        try:
            embeddings = embed_cloud_texts(documents, task_type="RETRIEVAL_DOCUMENT")
        except Exception as exc:
            print(
                f"Cloud Gemini embedding unavailable ({type(exc).__name__}); using deterministic local vectors for Chroma metadata."
            )
            embeddings = embed_hashing_fallback(documents)
        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return collection.count()

    embedding_fn = get_embedding_function()
    collection = client.get_or_create_collection(
        name=target_collection,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"},
    )

    ids, documents, metadatas = build_records(data_dir=data_dir, prefix_passage=True)
    if not ids:
        raise RuntimeError(f"No documents found to ingest in {data_dir}")

    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    return collection.count()


if __name__ == "__main__":
    active_col = settings.active_chroma_collection()
    mode = "cloud" if settings.is_cloud_rag() else "local"
    total = ingest()
    print(
        f"Ingested AgriVeda knowledge base [RAG_MODE={mode}] into '{active_col}' at {settings.resolved_chroma_dir()} ({total} chunks)."
    )
