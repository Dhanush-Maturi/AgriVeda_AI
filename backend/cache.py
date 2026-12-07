"""Lightweight SQLite cache for AgriVeda (`backend/agriveda_cache.db`)."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from backend.core.config import settings

CATEGORY_ALIASES: dict[str, str] = {
    "crops": "crops",
    "crop": "crops",
    "pests": "pests",
    "pest": "pests",
    "leaf": "pests",
    "disease": "pests",
    "fertilizers": "fertilizers",
    "fertilizer": "fertilizers",
    "npk": "fertilizers",
    "schemes": "schemes",
    "scheme": "schemes",
    "general": "all",
    "all": "all",
    "weather": "all",
}

VALID_LANGUAGES = {"en", "te", "hi", "auto"}


def normalize_query(query: str) -> str:
    """Normalize query text for deterministic cache keys."""
    cleaned = query.strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned.strip(" ?!.,;:।")
    return cleaned


def normalize_category(category: str | None) -> str:
    """Normalize category/alias into canonical ChromaDB pillar or `'all'`."""
    if not category:
        return "all"
    return CATEGORY_ALIASES.get(category.strip().lower(), "all")


def normalize_language(language: str | None) -> str:
    """Normalize language code to one of `'en' | 'te' | 'hi' | 'auto'`."""
    if not language:
        return "auto"
    lang = language.strip().lower()
    if lang in VALID_LANGUAGES:
        return lang
    if lang.startswith("te"):
        return "te"
    if lang.startswith("hi"):
        return "hi"
    if lang.startswith("en"):
        return "en"
    return "auto"


def _query_hash(normalized_q: str, geo_key: str = "") -> str:
    material = f"{normalized_q}|geo:{geo_key}" if geo_key else normalized_q
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def make_coord_key(lat: float, lon: float) -> str:
    """Round coordinates to 2 decimal places (~1.1 km grid) for geo_cache."""
    return f"{round(lat, 2):.2f},{round(lon, 2):.2f}"


def _get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    target = Path(db_path) if db_path else settings.resolved_sqlite_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db(db_path: Path | None = None) -> None:
    """Create SQLite tables (`qa_cache` and `geo_cache`) if they do not exist."""
    with _get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS qa_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_hash TEXT NOT NULL,
                normalized_query TEXT NOT NULL,
                raw_query TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'all',
                language TEXT NOT NULL CHECK (language IN ('en', 'te', 'hi', 'auto')),
                answer TEXT NOT NULL,
                citations_json TEXT NOT NULL DEFAULT '[]',
                source_mode TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                UNIQUE(query_hash, category, language)
            );
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_qa_cache_lookup ON qa_cache(query_hash, category, language);"
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS geo_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                coord_key TEXT NOT NULL UNIQUE,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                weather_json TEXT NOT NULL,
                soilgrids_json TEXT,
                advisory_json TEXT NOT NULL,
                fetched_at TEXT NOT NULL,
                expires_at TEXT NOT NULL
            );
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_geo_cache_key ON geo_cache(coord_key);"
        )
        conn.commit()


def check_sqlite_ready(db_path: Path | None = None) -> bool:
    """Verify SQLite database is reachable and `qa_cache` table exists."""
    try:
        init_db(db_path)
        with _get_connection(db_path) as conn:
            row = conn.execute("SELECT 1 FROM qa_cache LIMIT 1;").fetchone()
            _ = row
        return True
    except sqlite3.Error:
        return False


def get_cached_answer(
    query: str,
    category: str | None = None,
    language: str | None = "auto",
    geo_key: str = "",
    db_path: Path | None = None,
) -> dict[str, Any] | None:
    """Look up a non-expired cached answer in `qa_cache`."""
    init_db(db_path)
    norm_q = normalize_query(query)
    if not norm_q:
        return None
    q_hash = _query_hash(norm_q, geo_key=geo_key)
    norm_cat = normalize_category(category)
    norm_lang = normalize_language(language)
    now_iso = datetime.now(timezone.utc).isoformat()

    with _get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT answer, source_mode, citations_json, created_at, expires_at
            FROM qa_cache
            WHERE query_hash = ? AND category = ? AND language = ?
            LIMIT 1;
            """,
            (q_hash, norm_cat, norm_lang),
        ).fetchone()

    if row is None:
        return None

    if row["expires_at"] < now_iso:
        return None

    try:
        citations = json.loads(row["citations_json"] or "[]")
    except json.JSONDecodeError:
        citations = []

    return {
        "answer": row["answer"],
        "source_mode": row["source_mode"],
        "citations": citations,
        "created_at": row["created_at"],
    }


def save_cached_answer(
    query: str,
    category: str | None,
    language: str | None,
    answer: str,
    source_mode: str,
    citations: list[dict[str, Any]] | None = None,
    ttl_seconds: int = 7 * 24 * 3600,
    geo_key: str = "",
    db_path: Path | None = None,
) -> None:
    """Upsert a Q&A response into `qa_cache`."""
    init_db(db_path)
    norm_q = normalize_query(query)
    if not norm_q or not answer.strip():
        return

    q_hash = _query_hash(norm_q, geo_key=geo_key)
    norm_cat = normalize_category(category)
    norm_lang = normalize_language(language)
    now = datetime.now(timezone.utc)
    created_iso = now.isoformat()
    expires_iso = (now + timedelta(seconds=ttl_seconds)).isoformat()
    citations_json = json.dumps(citations or [], ensure_ascii=False)

    with _get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO qa_cache (
                query_hash, normalized_query, raw_query, category, language,
                answer, citations_json, source_mode, created_at, expires_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(query_hash, category, language) DO UPDATE SET
                raw_query = excluded.raw_query,
                answer = excluded.answer,
                citations_json = excluded.citations_json,
                source_mode = excluded.source_mode,
                created_at = excluded.created_at,
                expires_at = excluded.expires_at;
            """,
            (
                q_hash,
                norm_q,
                query.strip(),
                norm_cat,
                norm_lang,
                answer,
                citations_json,
                source_mode,
                created_iso,
                expires_iso,
            ),
        )
        conn.commit()


def get_cached_geo(
    lat: float,
    lon: float,
    allow_expired: bool = False,
    db_path: Path | None = None,
) -> dict[str, Any] | None:
    """Look up a geospatial profile in SQLite `geo_cache` by rounded `(lat, lon)`."""
    init_db(db_path)
    coord_key = make_coord_key(lat, lon)
    now_iso = datetime.now(timezone.utc).isoformat()

    with _get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT coord_key, lat, lon, weather_json, soilgrids_json, advisory_json, fetched_at, expires_at
            FROM geo_cache
            WHERE coord_key = ?
            LIMIT 1;
            """,
            (coord_key,),
        ).fetchone()

    if row is None:
        return None
    if not allow_expired and row["expires_at"] < now_iso:
        return None

    weather = json.loads(row["weather_json"]) if row["weather_json"] else None
    soilgrids = json.loads(row["soilgrids_json"]) if row["soilgrids_json"] else None
    advisory_bundle = json.loads(row["advisory_json"] or "{}")

    return {
        "coord_key": row["coord_key"],
        "lat": row["lat"],
        "lon": row["lon"],
        "weather": weather,
        "soilgrids": soilgrids,
        "advisories": advisory_bundle.get("advisories", []),
        "land_summary": advisory_bundle.get("land_summary", ""),
        "soilgrids_status": advisory_bundle.get("soilgrids_status", "cached"),
        "fetched_at": row["fetched_at"],
    }


def save_cached_geo(
    lat: float,
    lon: float,
    weather: dict[str, Any] | None,
    soilgrids: dict[str, Any] | None,
    advisories: list[dict[str, Any]],
    land_summary: str,
    soilgrids_status: str,
    ttl_seconds: int = 3 * 3600,
    db_path: Path | None = None,
) -> None:
    """Upsert a geospatial profile into SQLite `geo_cache`."""
    init_db(db_path)
    coord_key = make_coord_key(lat, lon)
    now = datetime.now(timezone.utc)
    fetched_iso = now.isoformat()
    expires_iso = (now + timedelta(seconds=ttl_seconds)).isoformat()

    weather_json = json.dumps(weather, ensure_ascii=False)
    soilgrids_json = json.dumps(soilgrids, ensure_ascii=False) if soilgrids is not None else None
    advisory_json = json.dumps(
        {
            "advisories": advisories,
            "land_summary": land_summary,
            "soilgrids_status": soilgrids_status,
        },
        ensure_ascii=False,
    )

    with _get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO geo_cache (
                coord_key, lat, lon, weather_json, soilgrids_json, advisory_json, fetched_at, expires_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(coord_key) DO UPDATE SET
                lat = excluded.lat,
                lon = excluded.lon,
                weather_json = excluded.weather_json,
                soilgrids_json = excluded.soilgrids_json,
                advisory_json = excluded.advisory_json,
                fetched_at = excluded.fetched_at,
                expires_at = excluded.expires_at;
            """,
            (
                coord_key,
                round(lat, 2),
                round(lon, 2),
                weather_json,
                soilgrids_json,
                advisory_json,
                fetched_iso,
                expires_iso,
            ),
        )
        conn.commit()
