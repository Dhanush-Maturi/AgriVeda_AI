"""Geospatial Land Profiler for AgriVeda (Open-Meteo primary + ISRIC SoilGrids 3s secondary)."""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from backend.cache import get_cached_geo, make_coord_key, save_cached_geo

logger = logging.getLogger("agriveda.land")

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
MET_NO_URL = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
SOILGRIDS_URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"
WEATHER_USER_AGENT = "AgriVeda/2.0 (https://github.com/siddharth-meka-16/AgriVeda_AI)"
OPEN_METEO_TIMEOUT_SEC = 7.0
MET_NO_TIMEOUT_SEC = 5.0
SOILGRIDS_TIMEOUT_SEC = 3.0


async def _fetch_met_no_fallback(lat: float, lon: float) -> dict[str, Any] | None:
    """Secondary real meteorological fallback (Norwegian Met Institute) if Open-Meteo is throttled."""
    try:
        async with httpx.AsyncClient(timeout=MET_NO_TIMEOUT_SEC) as client:
            resp = await client.get(
                MET_NO_URL,
                params={"lat": round(lat, 4), "lon": round(lon, 4)},
                headers={"User-Agent": WEATHER_USER_AGENT},
            )
            if resp.status_code != 200:
                logger.warning("met.no returned HTTP %s for (%s, %s)", resp.status_code, lat, lon)
                return None
            payload = resp.json()
    except Exception as exc:
        logger.warning("met.no fetch failed (%s): %s", type(exc).__name__, str(exc)[:160])
        return None

    series = (payload.get("properties") or {}).get("timeseries") or []
    if not series:
        return None
    cur_data = series[0].get("data") or {}
    instant = cur_data.get("instant", {}).get("details") or {}
    next_1h = (cur_data.get("next_1_hours") or {}).get("details") or {}
    next_6h = (cur_data.get("next_6_hours") or {}).get("details") or {}

    temp = instant.get("air_temperature")
    hum = instant.get("relative_humidity")
    wind_ms = instant.get("wind_speed")
    precip_1h = next_1h.get("precipitation_amount")
    if precip_1h is None:
        precip_1h = next_6h.get("precipitation_amount")

    pop = next_1h.get("probability_of_precipitation") or next_6h.get("probability_of_precipitation")
    if pop is None and precip_1h is not None:
        pop = min(100.0, round(float(precip_1h) * 25.0, 1))

    return {
        "temperature_2m": round(float(temp), 2) if temp is not None else None,
        "relative_humidity_2m": round(float(hum), 1) if hum is not None else None,
        "precipitation": round(float(precip_1h), 2) if precip_1h is not None else 0.0,
        "wind_speed_10m": round(float(wind_ms) * 3.6, 1) if wind_ms is not None else None,
        "precipitation_probability": round(float(pop), 1) if pop is not None else 0.0,
        "soil_moisture_0_to_1cm": None,
        "soil_temperature_0cm": None,
        "et0_mm": None,
    }


async def _fetch_open_meteo(lat: float, lon: float) -> dict[str, Any] | None:
    """Fetch primary live weather & topsoil telemetry from Open-Meteo (with met.no fallback)."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "hourly": "precipitation_probability,soil_moisture_0_to_1cm",
        "forecast_days": 3,
        "timezone": "auto",
    }
    payload: dict[str, Any] | None = None
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=OPEN_METEO_TIMEOUT_SEC) as client:
                resp = await client.get(
                    OPEN_METEO_URL,
                    params=params,
                    headers={"User-Agent": WEATHER_USER_AGENT},
                )
                if resp.status_code == 200:
                    payload = resp.json()
                    break
                logger.warning("Open-Meteo HTTP %s on attempt %d for (%s, %s)", resp.status_code, attempt + 1, lat, lon)
                if resp.status_code in (403, 429):
                    break
        except Exception as exc:
            logger.warning("Open-Meteo attempt %d failed (%s): %s", attempt + 1, type(exc).__name__, str(exc)[:160])

    if payload is None:
        return await _fetch_met_no_fallback(lat, lon)

    current = payload.get("current") or {}
    hourly = payload.get("hourly") or {}
    hourly_times = hourly.get("time") or []
    cur_time = str(current.get("time") or "")
    cur_hour_prefix = cur_time[:13]  # e.g. "2026-12-07T13"
    cur_idx = 0
    if cur_hour_prefix and hourly_times:
        for i, t in enumerate(hourly_times):
            if str(t).startswith(cur_hour_prefix):
                cur_idx = i
                break

    def _pick_hourly(series_key: str, window_max: bool = False) -> float | None:
        values = hourly.get(series_key) or []
        if not values:
            return None
        if window_max:
            window = [float(v) for v in values[cur_idx : cur_idx + 12] if v is not None]
            if window:
                return round(max(window), 1)
        for v in values[cur_idx:]:
            if v is not None:
                return round(float(v), 3)
        for v in values:
            if v is not None:
                return round(float(v), 3)
        return None

    return {
        "temperature_2m": (
            round(float(current["temperature_2m"]), 2)
            if current.get("temperature_2m") is not None
            else None
        ),
        "relative_humidity_2m": (
            round(float(current["relative_humidity_2m"]), 1)
            if current.get("relative_humidity_2m") is not None
            else None
        ),
        "precipitation": (
            round(float(current["precipitation"]), 2)
            if current.get("precipitation") is not None
            else None
        ),
        "wind_speed_10m": (
            round(float(current["wind_speed_10m"]), 1)
            if current.get("wind_speed_10m") is not None
            else None
        ),
        "precipitation_probability": _pick_hourly("precipitation_probability", window_max=True),
        "soil_moisture_0_to_1cm": _pick_hourly("soil_moisture_0_to_1cm", window_max=False),
        "soil_temperature_0cm": None,
        "et0_mm": None,
    }


async def _fetch_soilgrids(lat: float, lon: float) -> tuple[dict[str, Any] | None, str]:
    """Fetch ISRIC SoilGrids v2.0 (0-5cm) wrapped in strict 3.0s timeout & try/except."""
    params = [
        ("lon", str(lon)),
        ("lat", str(lat)),
        ("property", "phh2o"),
        ("property", "clay"),
        ("property", "sand"),
        ("property", "nitrogen"),
        ("depth", "0-5cm"),
        ("value", "mean"),
    ]
    try:
        async with httpx.AsyncClient(timeout=SOILGRIDS_TIMEOUT_SEC) as client:
            resp = await asyncio.wait_for(
                client.get(SOILGRIDS_URL, params=params),
                timeout=SOILGRIDS_TIMEOUT_SEC,
            )
            if resp.status_code != 200:
                return None, "unavailable"
            data = resp.json()
    except (asyncio.TimeoutError, httpx.TimeoutException):
        return None, "timeout"
    except Exception:
        return None, "unavailable"

    layers = (data.get("properties") or {}).get("layers") or []
    extracted: dict[str, float | None] = {
        "phh2o": None,
        "clay": None,
        "sand": None,
        "nitrogen": None,
    }
    for layer in layers:
        name = layer.get("name")
        if name not in extracted:
            continue
        depths = layer.get("depths") or []
        if not depths:
            continue
        mean_val = (depths[0].get("values") or {}).get("mean")
        if mean_val is None:
            continue
        raw = float(mean_val)
        if name == "phh2o":
            extracted["phh2o"] = round(raw / 10.0, 2)
        elif name in {"clay", "sand"}:
            extracted[name] = round(raw / 10.0, 1)
        elif name == "nitrogen":
            extracted["nitrogen"] = round(raw / 100.0, 2)

    if all(v is None for v in extracted.values()):
        return None, "unavailable"
    return extracted, "ok"


def _build_advisories(
    weather: dict[str, Any] | None,
    soilgrids: dict[str, Any] | None,
) -> list[dict[str, str]]:
    """Derive deterministic spray & irrigation advisories from real measurements."""
    advisories: list[dict[str, str]] = []
    if weather is None:
        advisories.append(
            {
                "type": "weather_status",
                "status": "unavailable",
                "message": "Live weather telemetry is currently unavailable; check local sky conditions before spraying.",
            }
        )
        return advisories

    precip = weather.get("precipitation")
    precip_prob = weather.get("precipitation_probability")
    humidity = weather.get("relative_humidity_2m")
    wind = weather.get("wind_speed_10m")
    moisture = weather.get("soil_moisture_0_to_1cm")

    if (precip is not None and precip > 1.0) or (precip_prob is not None and precip_prob >= 60.0):
        advisories.append(
            {
                "type": "spray_window",
                "status": "caution",
                "message": f"Rainfall/high rain chance ({precip or 0} mm, {precip_prob or 0}% next 12h) — delay foliar spraying.",
            }
        )
    elif wind is not None and wind > 15.0:
        advisories.append(
            {
                "type": "spray_window",
                "status": "caution",
                "message": f"High wind speed ({wind} km/h) causes spray drift — wait for calmer morning/evening winds (<15 km/h).",
            }
        )
    elif humidity is not None and humidity > 85.0:
        advisories.append(
            {
                "type": "spray_window",
                "status": "watch",
                "message": f"High relative humidity ({humidity}%) increases fungal blast/blight risk; inspect leaves closely.",
            }
        )
    else:
        wind_note = f", wind {wind} km/h" if wind is not None else ""
        advisories.append(
            {
                "type": "spray_window",
                "status": "favorable",
                "message": f"Low rainfall and calm conditions ({precip_prob if precip_prob is not None else 0}% rain chance{wind_note}) — favorable window for morning or evening spraying.",
            }
        )

    if moisture is not None:
        if moisture < 0.15:
            advisories.append(
                {
                    "type": "irrigation",
                    "status": "dry",
                    "message": f"Topsoil moisture is low ({moisture} m3/m3) — schedule light irrigation before fertilizer top-dressing.",
                }
            )
        elif moisture > 0.40:
            advisories.append(
                {
                    "type": "irrigation",
                    "status": "wet",
                    "message": f"Topsoil is saturated ({moisture} m3/m3) — pause irrigation and ensure drainage.",
                }
            )
        else:
            advisories.append(
                {
                    "type": "irrigation",
                    "status": "adequate",
                    "message": f"Topsoil moisture ({moisture} m3/m3) is adequate for vegetative growth and urea uptake.",
                }
            )

    if soilgrids and soilgrids.get("phh2o") is not None:
        ph = soilgrids["phh2o"]
        if ph < 5.5:
            advisories.append(
                {
                    "type": "soil_ph",
                    "status": "acidic",
                    "message": f"Acidic topsoil (pH {ph}) — consider agricultural lime before sowing.",
                }
            )
        elif ph > 8.2:
            advisories.append(
                {
                    "type": "soil_ph",
                    "status": "alkaline",
                    "message": f"Alkaline topsoil (pH {ph}) — consider gypsum and zinc/iron micronutrient support.",
                }
            )

    return advisories


def _build_land_summary(
    coord_key: str,
    weather: dict[str, Any] | None,
    soilgrids: dict[str, Any] | None,
    advisories: list[dict[str, str]],
) -> str:
    """Create a concise 1–2 sentence advisory summary without duplicating metric pills."""
    if advisories and weather:
        return " ".join(a["message"] for a in advisories[:2] if a.get("message"))
    if weather:
        return "Live field weather loaded; review spray and irrigation timing below."
    return f"Live weather telemetry unavailable for ({coord_key})."


async def get_land_profile(
    lat: float,
    lon: float,
    force_offline: bool = False,
    refresh: bool = False,
    lang: str = "en",
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Fetch or return cached geospatial profile (Open-Meteo + SoilGrids 3s)."""
    started = time.perf_counter()
    coord_key = make_coord_key(lat, lon)
    rounded_lat = round(lat, 2)
    rounded_lon = round(lon, 2)

    # 1. Check SQLite geo_cache first (or if force_offline=True)
    if not refresh:
        cached_row = get_cached_geo(
            lat=lat,
            lon=lon,
            allow_expired=force_offline,
            db_path=db_path,
        )
        if cached_row is not None and (
            force_offline
            or (
                isinstance(cached_row.get("weather"), dict)
                and cached_row["weather"].get("wind_speed_10m") is not None
            )
        ):
            return {
                "coord_key": cached_row["coord_key"],
                "lat": cached_row["lat"],
                "lon": cached_row["lon"],
                "cached": True,
                "weather": cached_row["weather"],
                "soilgrids": cached_row["soilgrids"],
                "soilgrids_status": "cached" if cached_row["soilgrids"] is not None else "unavailable",
                "advisories": cached_row["advisories"],
                "land_summary": cached_row["land_summary"],
                "lang": lang,
                "fetched_at": cached_row["fetched_at"],
                "latency_ms": int((time.perf_counter() - started) * 1000),
            }

    if force_offline:
        now_iso = datetime.now(timezone.utc).isoformat()
        advisories = _build_advisories(None, None)
        return {
            "coord_key": coord_key,
            "lat": rounded_lat,
            "lon": rounded_lon,
            "cached": False,
            "weather": None,
            "soilgrids": None,
            "soilgrids_status": "unavailable",
            "advisories": advisories,
            "land_summary": f"Offline mode active with no cached geospatial profile for ({coord_key}).",
            "lang": lang,
            "fetched_at": now_iso,
            "latency_ms": int((time.perf_counter() - started) * 1000),
        }

    # 2. Fetch Open-Meteo (primary, 4s) and ISRIC SoilGrids (secondary, strict 3s) concurrently
    weather_task = _fetch_open_meteo(rounded_lat, rounded_lon)
    soil_task = _fetch_soilgrids(rounded_lat, rounded_lon)
    weather, (soilgrids, soilgrids_status) = await asyncio.gather(weather_task, soil_task)

    # If Open-Meteo failed/timed out, fall back to expired geo_cache if available
    if weather is None:
        stale = get_cached_geo(lat=lat, lon=lon, allow_expired=True, db_path=db_path)
        if stale is not None:
            return {
                "coord_key": stale["coord_key"],
                "lat": stale["lat"],
                "lon": stale["lon"],
                "cached": True,
                "weather": stale["weather"],
                "soilgrids": stale["soilgrids"],
                "soilgrids_status": "cached",
                "advisories": stale["advisories"],
                "land_summary": stale["land_summary"],
                "lang": lang,
                "fetched_at": stale["fetched_at"],
                "latency_ms": int((time.perf_counter() - started) * 1000),
            }

    advisories = _build_advisories(weather, soilgrids)
    land_summary = _build_land_summary(coord_key, weather, soilgrids, advisories)
    fetched_iso = datetime.now(timezone.utc).isoformat()

    # Persist only when primary weather telemetry succeeded
    if weather is not None:
        save_cached_geo(
            lat=lat,
            lon=lon,
            weather=weather,
            soilgrids=soilgrids,
            advisories=advisories,
            land_summary=land_summary,
            soilgrids_status=soilgrids_status,
            db_path=db_path,
        )

    return {
        "coord_key": coord_key,
        "lat": rounded_lat,
        "lon": rounded_lon,
        "cached": False,
        "weather": weather,
        "soilgrids": soilgrids,
        "soilgrids_status": soilgrids_status,
        "advisories": advisories,
        "land_summary": land_summary,
        "lang": lang,
        "fetched_at": fetched_iso,
        "latency_ms": int((time.perf_counter() - started) * 1000),
    }
