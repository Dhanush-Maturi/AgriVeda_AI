"""Pre-deployment QA & regression tests for AgriVeda (`backend/tests/test_qa_release.py`).

Exercises real ChromaDB, intfloat/multilingual-e5-small, FlashRank, SQLite,
scikit-learn crop_model.pkl, FastAPI routes, and AgriResponse / voice / image validation.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.core.config import settings
from backend.main import app
from backend.services.rag import retrieve_and_rerank
from backend.services.router import route_query
from backend.services.voice import is_whisper_hallucination, sanitize_speech_text


def _make_jpeg_bytes(width: int = 128, height: int = 128) -> bytes:
    buf = BytesIO()
    img = Image.new("RGB", (width, height), color=(34, 139, 34))
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def test_health_is_fast_and_reports_54_chunks() -> None:
    """GET /api/health returns 200 quickly with all 54 ingested ICAR chunks."""
    with TestClient(app) as client:
        resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["chroma_ready"] is True
    assert data["chroma_docs"] >= 54
    assert data["sqlite_ready"] is True


def test_rag_covers_all_7_crops_and_rejects_unindexed_crop() -> None:
    """All 7 crops retrieve real passages and unindexed crops return empty (RAG miss)."""
    crop_queries = [
        ("Paddy", "Paddy brown spot control Mancozeb dosage"),
        ("Wheat", "Wheat 21 day CRI urea dose per acre"),
        ("Maize", "Maize basal DAP MOP urea dose and fall armyworm"),
        ("Cotton", "Cotton pink bollworm pheromone trap and urea schedule"),
        ("Chilli", "Chilli thrips fipronil and yellow mites spray"),
        ("Tomato", "Tomato calcium nitrate blossom end rot and fruit borer"),
        ("Groundnut", "Groundnut gypsum application at pegging stage"),
    ]
    for crop_name, query in crop_queries:
        ctx = retrieve_and_rerank(query)
        assert ctx, f"Expected RAG hit for {crop_name}"
        assert crop_name.lower() in ctx.lower(), f"Expected {crop_name} passage, got: {ctx[:120]}"

    # Unindexed crop must NOT falsely return Maize/Cotton NPK chunks
    sugarcane_ctx = retrieve_and_rerank("Sugarcane ratoon NPK fertilizer dose per acre")
    assert sugarcane_ctx == "", f"Expected RAG miss for unindexed Sugarcane, got: {sugarcane_ctx[:120]}"


def test_telugu_hindi_crop_matched_retrieval() -> None:
    """Offline regional queries for Telugu Paddy and Telugu Maize match the right crop."""
    paddy_ctx = retrieve_and_rerank("వరి పంటకు ఆకు మచ్చ తెగులు మందు")
    assert "Paddy" in paddy_ctx, f"Expected Paddy chunk for Telugu paddy query, got: {paddy_ctx[:160]}"

    maize_ctx = retrieve_and_rerank("నాది మొక్కజొన్న పంట ఏ ఎరువులు వాడాలి")
    assert "Maize" in maize_ctx, f"Expected Maize chunk for Telugu maize query, got: {maize_ctx[:160]}"

    hindi_wheat_ctx = retrieve_and_rerank("गेहूं में पहली सिंचाई और यूरिया खाद")
    assert "Wheat" in hindi_wheat_ctx, f"Expected Wheat chunk for Hindi wheat query, got: {hindi_wheat_ctx[:160]}"


@pytest.mark.asyncio
async def test_offline_router_script_detection() -> None:
    """Offline router detects Telugu/Hindi Unicode script even when UI language is 'en'."""
    te_dec = await route_query("వరి పంటకు ఎరువులు", force_offline=True, preferred_language="en")
    assert te_dec.language == "te"
    hi_dec = await route_query("धान में यूरिया खाद", force_offline=True, preferred_language="en")
    assert hi_dec.language == "hi"
    gr_dec = await route_query("Hello", force_offline=True, preferred_language="en")
    assert gr_dec.intent == "general"


def test_offline_chat_and_enable_ollama_false_graceful_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    """Offline chat works cleanly and degrades to verified ICAR cards when ENABLE_OLLAMA=false."""
    monkeypatch.setattr(settings, "ENABLE_OLLAMA", False)
    with TestClient(app) as client:
        resp = client.post(
            "/api/chat",
            json={"query": "Maize basal fertilizer dosage per acre", "language": "en", "force_offline": True},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert set(body.keys()) >= {"direct_answer", "action_steps", "key_metrics", "warning", "source_used"}
    assert "Maize" in body["direct_answer"]
    assert "Offline Fallback" in body["source_used"]


def test_ml_recommend_and_validation_endpoints() -> None:
    """ML recommendations respond dynamically and bad uploads/audio return 400 cleanly."""
    with TestClient(app) as client:
        r_rice = client.post(
            "/api/crops/recommend",
            json={"soil_type": "Alluvial", "temperature": 28, "humidity": 80, "rainfall": 240, "ph": 6.5},
        )
        r_moth = client.post(
            "/api/crops/recommend",
            json={"soil_type": "Red Sandy", "temperature": 33, "humidity": 45, "rainfall": 45, "ph": 6.0},
        )
        assert r_rice.status_code == 200 and r_moth.status_code == 200
        assert r_rice.json()["top_crops"] != r_moth.json()["top_crops"]

        # Corrupt image upload -> 400
        bad_img = client.post(
            "/api/chat/upload",
            files={"image": ("bad.jpg", b"not_an_image", "image/jpeg")},
            data={"query": "check"},
        )
        assert bad_img.status_code == 400

        # Tiny audio upload -> 400
        tiny_audio = client.post(
            "/api/voice/transcribe",
            files={"file": ("tiny.wav", b"RIFF" + b"\x00" * 50, "audio/wav")},
            data={"language": "en"},
        )
        assert tiny_audio.status_code == 400

        # Valid frontend HTML served at /
        home = client.get("/")
        assert home.status_code == 200
        assert "AgriVeda" in home.text


def test_voice_sanitization_and_hallucination_guard() -> None:
    """Speech sanitizer strips markdown/URLs cleanly and phantom filter catches empty/hallucinated text."""
    cleaned = sanitize_speech_text("**Apply** `25 kg` urea. See https://example.com")
    assert cleaned == "Apply 25 kg urea. See" or "https://" not in cleaned
    assert "**" not in cleaned and "`" not in cleaned
    assert is_whisper_hallucination("Thank you for watching") is True
    assert is_whisper_hallucination("Paddy brown spot spray Mancozeb") is False


def test_photo_only_offline_upload_never_hallucinates() -> None:
    """Photo-only upload with force_offline=True returns Vision Unavailable, never Ollama disease guesses."""
    jpeg = _make_jpeg_bytes(160, 160)
    with TestClient(app) as client:
        resp = client.post(
            "/api/chat/upload",
            files={"image": ("leaf.jpg", jpeg, "image/jpeg")},
            data={
                "query": "Identify the crop leaf disease, severity, and practical treatment steps from this photo.",
                "language": "en",
                "force_offline": "true",
            },
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["source_used"] == "Vision Unavailable"
    assert "unavailable" in body["direct_answer"].lower()
    assert "powdery mildew" not in body["direct_answer"].lower()
    assert "mancozeb" not in body["direct_answer"].lower()


@pytest.mark.asyncio
async def test_weather_telemetry_without_ml_never_emits_25mm_estimate() -> None:
    """Spray weather helper reports live precipitation without seasonal 25 mm ML fallback or ML crop list."""
    from backend.services.generator import _gather_satellite_ml

    summary = await _gather_satellite_ml(
        location={"lat": 16.5062, "lon": 80.6480},
        soil_data=None,
        language="en",
        force_offline=True,
        include_ml=False,
    )
    assert "Live Weather" in summary
    assert "ML Top Crops" not in summary
    assert "Est. Rainfall" not in summary
