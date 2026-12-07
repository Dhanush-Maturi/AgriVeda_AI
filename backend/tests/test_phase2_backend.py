"""Phase 2 automated verification using FastAPI TestClient against real ChromaDB & SQLite.

No mocking of ChromaDB or SQLite is used anywhere in this test suite.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend import cache
from backend.core.config import settings
from backend.main import app


@pytest.fixture()
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Provide a TestClient backed by real ChromaDB and a fresh temporary SQLite DB."""
    test_db = tmp_path / "test_agriveda_cache.db"
    monkeypatch.setattr(settings, "SQLITE_DB_PATH", test_db)
    cache.init_db(test_db)
    with TestClient(app) as client:
        yield client


def _make_jpeg_bytes(width: int = 128, height: int = 128, color: tuple[int, int, int] = (34, 139, 34)) -> bytes:
    buf = BytesIO()
    img = Image.new("RGB", (width, height), color=color)
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def _make_large_png_bytes(width: int = 1200, height: int = 1200) -> bytes:
    """Create a realistic >100 KB PNG image that compresses cleanly <= 80 KB as JPEG."""
    from PIL import ImageDraw

    img = Image.new("RGB", (width, height), color=(38, 120, 48))
    draw = ImageDraw.Draw(img)
    for y in range(0, height, 6):
        shade = (30 + (y % 40), 110 + (y % 55), 40 + (y % 30))
        draw.line([(0, y), (width, y)], fill=shade, width=3)
    for x in range(0, width, 40):
        draw.ellipse([x, x // 2, x + 90, x // 2 + 60], fill=(139, 90, 43))
    buf = BytesIO()
    img.save(buf, format="PNG", compress_level=0)
    return buf.getvalue()


def test_health_endpoint(isolated_client: TestClient) -> None:
    """GET /api/health returns 200 and confirms real ChromaDB docs > 0 and SQLite ready."""
    resp = isolated_client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["chroma_ready"] is True
    assert data["chroma_docs"] > 0
    assert data["sqlite_ready"] is True


def test_landing_page_served_at_root(isolated_client: TestClient) -> None:
    """GET / serves untouched landing/index.html with 200."""
    resp = isolated_client.get("/")
    assert resp.status_code == 200
    assert "AgriVeda" in resp.text


def test_chat_returns_valid_schema_and_second_call_hits_cache(isolated_client: TestClient) -> None:
    """First POST /api/chat returns valid schema; second identical query hits SQLite cache (0 KB)."""
    payload = {
        "query": "What is the PM-KISAN annual installment amount?",
        "category": "schemes",
        "language": "en",
    }

    first = isolated_client.post("/api/chat", json=payload)
    assert first.status_code == 200
    body1 = first.json()
    assert body1["answer"].strip() != ""
    assert body1["mode"] in {"online_groq", "offline_ollama", "offline_rag_cards"}
    assert body1["cached"] is False
    assert body1["category"] == "schemes"
    assert len(body1["citations"]) > 0

    # Second call with extra whitespace/casing should normalize & hit SQLite cache
    payload_repeat = {
        "query": "  what is the pm-kisan annual installment amount?! ",
        "category": "schemes",
        "language": "en",
    }
    second = isolated_client.post("/api/chat", json=payload_repeat)
    assert second.status_code == 200
    body2 = second.json()
    assert body2["mode"] == "cache"
    assert body2["cached"] is True
    assert body2["data_kb"] == 0
    assert body2["answer"] == body1["answer"]


def test_chat_forced_offline_and_enable_ollama_switch(
    isolated_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Forced offline mode cleanly returns offline_ollama or offline_rag_cards without crashing."""
    # Case 1: force_offline=True with ENABLE_OLLAMA=False -> guaranteed offline_rag_cards
    monkeypatch.setattr(settings, "ENABLE_OLLAMA", False)
    resp_cards = isolated_client.post(
        "/api/chat",
        json={
            "query": "Paddy blast fungicide dosage",
            "category": "pests",
            "language": "en",
            "force_offline": True,
        },
    )
    assert resp_cards.status_code == 200
    data_cards = resp_cards.json()
    assert data_cards["mode"] == "offline_rag_cards"
    assert data_cards["data_kb"] == 0
    assert "Tricyclazole" in data_cards["answer"] or len(data_cards["citations"]) > 0

    # Case 2: force_offline=True with ENABLE_OLLAMA=True (falls back cleanly if Ollama not running)
    monkeypatch.setattr(settings, "ENABLE_OLLAMA", True)
    resp_ollama_or_cards = isolated_client.post(
        "/api/chat",
        json={
            "query": "వరి పంటకు ఆకు మచ్చ తెగులు మందు",
            "category": "pests",
            "lang": "te",
            "force_offline": True,
        },
    )
    assert resp_ollama_or_cards.status_code == 200
    data_te = resp_ollama_or_cards.json()
    assert data_te["mode"] in {"offline_ollama", "offline_rag_cards"}
    assert data_te["language"] == "te"
    assert data_te["answer"].strip() != ""


def test_diagnose_validation_and_compression(isolated_client: TestClient) -> None:
    """POST /api/diagnose rejects missing/invalid files with 400 and compresses >100 KB images."""
    # Missing file -> 400
    missing_resp = isolated_client.post("/api/diagnose", data={"language": "en"})
    assert missing_resp.status_code == 400

    # Invalid non-image bytes -> 400
    bad_resp = isolated_client.post(
        "/api/diagnose",
        files={"image": ("not_an_image.jpg", b"not-valid-jpeg-bytes", "image/jpeg")},
        data={"language": "en"},
    )
    assert bad_resp.status_code == 400

    # Valid small JPEG with force_offline=true -> 200 offline fallback
    small_jpg = _make_jpeg_bytes()
    ok_resp = isolated_client.post(
        "/api/diagnose",
        files={"image": ("leaf.jpg", small_jpg, "image/jpeg")},
        data={"language": "en", "crop": "paddy", "query": "blast spots", "force_offline": "true"},
    )
    assert ok_resp.status_code == 200
    ok_data = ok_resp.json()
    assert ok_data["under_80kb"] is True
    assert ok_data["mode"] in {"offline_rag_cards", "offline_notice"}
    assert len(ok_data["citations"]) > 0

    # Large >100 KB PNG -> server Pillow compresses <= 80 KB
    large_png = _make_large_png_bytes()
    assert len(large_png) > 100 * 1024
    comp_resp = isolated_client.post(
        "/api/diagnose",
        files={"image": ("large_leaf.png", large_png, "image/png")},
        data={"language": "en", "force_offline": "true"},
    )
    assert comp_resp.status_code == 200
    comp_data = comp_resp.json()
    assert comp_data["compressed"] is True
    assert comp_data["image_size_kb"] <= 80.0
    assert comp_data["under_80kb"] is True
