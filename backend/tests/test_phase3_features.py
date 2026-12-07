"""Phase 3 automated verification: Geospatial Land Profiler & Safe DuckDuckGo Fallback."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend import cache, land_service, router
from backend.core.config import settings
from backend.main import app


@pytest.fixture()
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """TestClient backed by real ChromaDB and a fresh temporary SQLite database."""
    test_db = tmp_path / "test_phase3_cache.db"
    monkeypatch.setattr(settings, "SQLITE_DB_PATH", test_db)
    cache.init_db(test_db)
    with TestClient(app) as client:
        yield client


def test_land_endpoint_and_sqlite_geo_cache(isolated_client: TestClient) -> None:
    """GET /api/land returns 200 with weather/soil/land_summary and caches second call."""
    first = isolated_client.get("/api/land", params={"lat": 16.5062, "lon": 80.6480})
    assert first.status_code == 200
    body1 = first.json()
    assert body1["coord_key"] == "16.51,80.65"
    assert body1["cached"] is False
    assert body1["land_summary"].strip() != ""
    assert len(body1["advisories"]) > 0
    # Weather from live Open-Meteo (or explicit unavailable if offline environment)
    if body1["weather"] is not None:
        assert "temperature_2m" in body1["weather"]
        assert "soil_moisture_0_to_1cm" in body1["weather"]

        # Second identical request must hit SQLite geo_cache
        second = isolated_client.get("/api/land", params={"lat": 16.5062, "lon": 80.6480})
        assert second.status_code == 200
        body2 = second.json()
        assert body2["cached"] is True
        assert body2["coord_key"] == "16.51,80.65"
        assert body2["weather"] == body1["weather"]


def test_land_soilgrids_timeout_degrades_gracefully(
    isolated_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """If ISRIC SoilGrids times out, /api/land still returns 200 with Open-Meteo weather."""

    async def _fake_open_meteo(lat: float, lon: float):
        return {
            "temperature_2m": 30.2,
            "relative_humidity_2m": 62.0,
            "precipitation": 0.0,
            "soil_moisture_0_to_1cm": 0.23,
            "soil_temperature_0cm": 28.1,
            "et0_mm": 4.9,
        }

    async def _fake_soilgrids_timeout(lat: float, lon: float):
        return None, "timeout"

    monkeypatch.setattr(land_service, "_fetch_open_meteo", _fake_open_meteo)
    monkeypatch.setattr(land_service, "_fetch_soilgrids", _fake_soilgrids_timeout)

    resp = isolated_client.get("/api/land", params={"lat": 17.39, "lon": 78.49})
    assert resp.status_code == 200
    data = resp.json()
    assert data["soilgrids"] is None
    assert data["soilgrids_status"] == "timeout"
    assert data["weather"]["temperature_2m"] == 30.2
    assert "17.39,78.49" in data["land_summary"]


def test_chat_with_lat_lon_injects_land_summary(
    isolated_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """POST /api/chat with lat/lon injects land_summary into LLM system prompt."""
    captured_system_prompts: list[str] = []
    orig_build = router._build_rag_prompts

    def _spy_build_prompts(*args, **kwargs):
        sys_p, user_p = orig_build(*args, **kwargs)
        captured_system_prompts.append(sys_p)
        return sys_p, user_p

    monkeypatch.setattr(router, "_build_rag_prompts", _spy_build_prompts)

    resp = isolated_client.post(
        "/api/chat",
        json={
            "query": "Should I spray paddy fungicide today?",
            "category": "pests",
            "language": "en",
            "lat": 16.5062,
            "lon": 80.6480,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["answer"].strip() != ""
    assert len(captured_system_prompts) == 1
    assert "16.51,80.65" in captured_system_prompts[0]


def test_duckduckgo_low_similarity_and_ratelimit_resilience(
    isolated_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Low-similarity query handles DuckDuckGo safely (both live/fallback and simulated failure)."""
    # 1. Live / natural behavior on a low-similarity query never raises unhandled errors
    live_resp = isolated_client.post(
        "/api/chat",
        json={
            "query": "current tomato mandi price today in Guntur",
            "language": "en",
        },
    )
    assert live_resp.status_code == 200
    assert live_resp.json()["answer"].strip() != ""

    # 2. Simulated ddgs RatelimitException / exception is caught silently without failing /api/chat
    def _raise_ratelimit(*_args, **_kwargs):
        raise RuntimeError("Simulated DuckDuckGo RatelimitException")

    monkeypatch.setattr(router, "_ddgs_search_sync", _raise_ratelimit)
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")  # exercise clean fallback path too
    res_err = isolated_client.post(
        "/api/chat",
        json={
            "query": "current chilli mandi price today",
            "language": "en",
        },
    )
    assert res_err.status_code == 200
    assert res_err.json()["web_search_used"] is False


def test_duckduckgo_skipped_when_rag_distance_below_threshold(
    isolated_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When ChromaDB distance < 0.40, DuckDuckGo is never called."""
    ddgs_called = False

    async def _spy_ddgs(*_args, **_kwargs):
        nonlocal ddgs_called
        ddgs_called = True
        return [{"title": "Should not be called", "body": "", "href": ""}]

    monkeypatch.setattr(router, "_search_duckduckgo", _spy_ddgs)

    resp = isolated_client.post(
        "/api/chat",
        json={
            "query": "PM-KISAN installment amount",
            "category": "schemes",
            "language": "en",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["min_cosine_distance"] is not None
    assert data["min_cosine_distance"] < 0.40
    assert data["web_search_used"] is False
    assert ddgs_called is False
