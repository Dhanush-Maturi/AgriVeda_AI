"""Phase 4 automated verification for the compiled React PWA & Workbox guardrails."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.core.config import FRONTEND_DIST_DIR
from backend.main import app


def test_dist_exists_with_base_app_path() -> None:
    """Compiled /frontend/dist exists and uses /app/ base path."""
    index_html = FRONTEND_DIST_DIR / "index.html"
    assert index_html.exists(), "frontend/dist/index.html missing; run npm run build."
    html = index_html.read_text(encoding="utf-8")
    assert "/app/assets/" in html
    assert "/app/manifest.webmanifest" in html


def test_workbox_excludes_api_routes() -> None:
    """Generated Service Worker excludes /api/* from caching and navigation fallback."""
    sw_path = FRONTEND_DIST_DIR / "sw.js"
    assert sw_path.exists(), "frontend/dist/sw.js missing."
    sw_text = sw_path.read_text(encoding="utf-8")
    assert "/app/index.html" in sw_text
    assert "/api" in sw_text
    assert "NetworkOnly" in sw_text
    assert "denylist" in sw_text


def test_fastapi_serves_app_and_landing() -> None:
    """GET /app/ returns 200 with React PWA HTML while GET / still serves landing/index.html."""
    with TestClient(app) as client:
        app_resp = client.get("/app/")
        assert app_resp.status_code == 200
        assert "AgriVeda" in app_resp.text
        assert "/app/assets/" in app_resp.text

        app_no_slash = client.get("/app")
        assert app_no_slash.status_code == 200
        assert "/app/assets/" in app_no_slash.text

        manifest = client.get("/app/manifest.webmanifest")
        assert manifest.status_code == 200
        assert manifest.json()["name"] == "AgriVeda"
        assert manifest.json()["theme_color"] == "#07140E"

        landing_resp = client.get("/")
        assert landing_resp.status_code == 200
        assert "Grow Smarter. Farm Better." in landing_resp.text
