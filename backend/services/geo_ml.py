"""Stage 2 Deterministic ML Crop Predictor (`backend/services/geo_ml.py`).

Uses the pre-trained Kaggle Crop Recommendation RandomForest model and StandardScaler
stored in `backend/ml/` to distill satellite/weather/soil telemetry into a single line.
"""

from __future__ import annotations

import threading
import warnings
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from backend.core.config import BACKEND_DIR

ML_DIR = BACKEND_DIR / "ml"
MODEL_PATH = ML_DIR / "crop_model.pkl"
SCALER_PATH = ML_DIR / "crop_scaler.pkl"

FEATURE_ORDER = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

DEFAULT_SOIL = {
    "N": 50.0,
    "P": 40.0,
    "K": 40.0,
    "ph": 6.5,
}

SOIL_TYPE_DEFAULTS: dict[str, dict[str, float]] = {
    "alluvial": {"N": 85.0, "P": 45.0, "K": 45.0, "ph": 6.8},
    "black": {"N": 45.0, "P": 35.0, "K": 55.0, "ph": 7.6},
    "red sandy": {"N": 30.0, "P": 35.0, "K": 30.0, "ph": 6.0},
    "red": {"N": 30.0, "P": 35.0, "K": 30.0, "ph": 6.0},
}

DEFAULT_WEATHER = {
    "temperature": 26.0,
    "humidity": 75.0,
    "rainfall": 150.0,
}

_ml_lock = threading.Lock()
_crop_model: Any = None
_crop_scaler: Any = None


def get_crop_ml_artifacts() -> tuple[Any, Any]:
    """Lazily load and return the singleton `(model, scaler)` pair."""
    global _crop_model, _crop_scaler
    if _crop_model is not None and _crop_scaler is not None:
        return _crop_model, _crop_scaler

    with _ml_lock:
        if _crop_model is None or _crop_scaler is None:
            if not MODEL_PATH.exists() or not SCALER_PATH.exists():
                raise FileNotFoundError(
                    f"Missing ML artifacts in {ML_DIR}: expected crop_model.pkl and crop_scaler.pkl"
                )
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                _crop_scaler = joblib.load(SCALER_PATH)
                _crop_model = joblib.load(MODEL_PATH)
    return _crop_model, _crop_scaler


def _pick_float(source: dict[str, Any] | None, keys: tuple[str, ...], default: float | None) -> float | None:
    if not source:
        return default
    for key in keys:
        val = source.get(key)
        if val is not None:
            try:
                return float(val)
            except (TypeError, ValueError):
                continue
    return default


def _build_feature_row(
    satellite_data: dict[str, Any],
    soil_data: dict[str, Any] | None = None,
) -> tuple[pd.DataFrame, float, float, float, float, float | None, str | None]:
    temp = _pick_float(
        satellite_data,
        ("temperature", "temperature_2m", "temp_c", "temp"),
        DEFAULT_WEATHER["temperature"],
    )
    humidity = _pick_float(
        satellite_data,
        ("humidity", "relative_humidity_2m", "rh"),
        DEFAULT_WEATHER["humidity"],
    )
    raw_rain = _pick_float(satellite_data, ("rainfall", "precipitation", "rain_mm"), None)
    rain_chance = _pick_float(
        satellite_data,
        ("rain_chance", "precipitation_probability"),
        None,
    )
    if raw_rain is not None and raw_rain > 15.0:
        rainfall = float(raw_rain)
    elif rain_chance is not None:
        rainfall = max(25.0, min(280.0, 25.0 + float(rain_chance) * 2.3))
    elif raw_rain is not None:
        rainfall = max(45.0, float(raw_rain) * 20.0)
    else:
        rainfall = DEFAULT_WEATHER["rainfall"]

    ndvi = _pick_float(satellite_data, ("ndvi", "NDVI"), None)

    soil_type_raw = ""
    if soil_data:
        soil_type_raw = str(soil_data.get("soil_type") or soil_data.get("soil") or "").strip()
    soil_base = SOIL_TYPE_DEFAULTS.get(soil_type_raw.lower(), DEFAULT_SOIL)

    n_val = _pick_float(soil_data, ("N", "n", "nitrogen"), soil_base["N"])
    p_val = _pick_float(soil_data, ("P", "p", "phosphorus"), soil_base["P"])
    k_val = _pick_float(soil_data, ("K", "k", "potassium"), soil_base["K"])
    ph_val = _pick_float(soil_data, ("ph", "pH", "phh2o", "ph_h2o"), soil_base["ph"])

    features_df = pd.DataFrame(
        [[n_val, p_val, k_val, temp, humidity, ph_val, rainfall]],
        columns=FEATURE_ORDER,
    )
    return features_df, float(temp), float(humidity), float(rainfall), float(ph_val), ndvi, (soil_type_raw or None)


def predict_top_crops_from_telemetry(
    satellite_data: dict[str, Any],
    soil_data: dict[str, Any] | None = None,
    top_k: int = 3,
) -> list[dict[str, Any]]:
    """Return the top-k ML-predicted crops and confidences from `crop_model.pkl`."""
    model, scaler = get_crop_ml_artifacts()
    features_df, *_ = _build_feature_row(satellite_data, soil_data)
    scaled = scaler.transform(features_df)

    if hasattr(model, "predict_proba") and hasattr(model, "classes_"):
        probs = model.predict_proba(scaled)[0]
        ranked = sorted(
            zip(model.classes_, probs),
            key=lambda pair: float(pair[1]),
            reverse=True,
        )[:top_k]
        return [
            {
                "crop": str(crop).title(),
                "confidence_pct": int(round(float(prob) * 100)),
            }
            for crop, prob in ranked
        ]

    pred_crop = str(model.predict(scaled)[0]).title()
    return [{"crop": pred_crop, "confidence_pct": 100}]


def predict_crop_from_telemetry(
    satellite_data: dict[str, Any],
    soil_data: dict[str, Any] | None = None,
) -> str:
    """Predict top suitable crops from telemetry and return a compact 1-line summary string."""
    _features_df, temp, humidity, rainfall, ph_val, ndvi, soil_type = _build_feature_row(
        satellite_data, soil_data
    )
    top_crops = predict_top_crops_from_telemetry(satellite_data, soil_data, top_k=3)
    crops_str = ", ".join(f"{c['crop']} ({c['confidence_pct']}%)" for c in top_crops)
    wind = _pick_float(satellite_data, ("wind_speed_10m", "wind"), None)
    rain_prob = _pick_float(satellite_data, ("precipitation_probability", "rain_chance"), None)
    precip = _pick_float(satellite_data, ("precipitation", "rain_mm"), None)

    parts = [
        f"NDVI: {ndvi:.2f}" if ndvi is not None else "NDVI: N/A",
        f"Temp: {temp:.1f}°C",
        f"Humidity: {humidity:.0f}%",
    ]
    if precip is not None and rain_prob is not None:
        parts.append(f"Rain: {precip:.1f}mm ({rain_prob:.0f}% chance)")
    elif rain_prob is not None:
        parts.append(f"Rain Chance: {rain_prob:.0f}%")
    elif precip is not None:
        parts.append(f"Rain: {precip:.1f}mm")
    if wind is not None:
        parts.append(f"Wind: {wind:.1f} km/h")
    parts.append(f"Soil pH: {ph_val:.1f}" + (f" ({soil_type})" if soil_type else ""))
    parts.append(f"ML Top Crops: {crops_str}")
    return " | ".join(parts)
