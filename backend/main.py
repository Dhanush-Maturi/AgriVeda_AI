"""AgriVeda FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.auth import router as auth_router
from backend.cache import check_sqlite_ready, init_db
from backend.core.config import FRONTEND_DIR, FRONTEND_DIST_DIR, settings
from backend.land_service import get_land_profile
from backend.routes.voice import router as voice_router
from backend.router import (
    _validate_and_prepare_image,
    check_ollama_available,
    diagnose_leaf,
    get_chroma_doc_count,
)
from backend.schemas import (
    AgriResponse,
    ChatRequest,
    CropRecommendRequest,
    CropRecommendResponse,
    DiagnoseResponse,
    HealthResponse,
    LandResponse,
)
from backend.services.generator import generate_agri_response
from backend.services.geo_ml import predict_top_crops_from_telemetry


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite cache tables on startup (no heavy models eager-loaded)."""
    init_db()
    yield


logger = logging.getLogger("agriveda.main")

app = FastAPI(
    title="AgriVeda API",
    description="Offline-first, multilingual, geospatial agricultural advisory backend.",
    version="0.2.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def cors_safe_exception_middleware(request: Request, call_next):
    """Catch unhandled backend errors inside CORSMiddleware so 500s keep CORS headers."""
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Unhandled backend exception during %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error. Please try again."},
        )


ALLOWED_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    *[o.strip().rstrip("/") for o in settings.CORS_ORIGINS.split(",") if o.strip()],
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_CORS_ORIGINS,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Return service readiness, ChromaDB doc count, SQLite status, and Ollama availability."""
    chroma_docs = get_chroma_doc_count()
    sqlite_ok = check_sqlite_ready()
    ollama_ok = await check_ollama_available()
    return HealthResponse(
        status="ok",
        chroma_ready=chroma_docs > 0,
        chroma_docs=chroma_docs,
        chroma_documents=chroma_docs,
        sqlite_ready=sqlite_ok,
        enable_ollama=settings.ENABLE_OLLAMA,
        ollama_available=ollama_ok,
        groq_configured=bool(settings.GROQ_API_KEY.strip()),
        gemini_configured=bool(settings.GEMINI_API_KEY.strip()),
    )


@app.post("/api/chat", response_model=AgriResponse)
async def chat(request: ChatRequest) -> AgriResponse:
    """6-stage AgriVeda structured advisory endpoint returning strict `AgriResponse`."""
    location = (
        {"lat": request.lat, "lon": request.lon}
        if (request.lat is not None and request.lon is not None)
        else request.geo_context
    )
    merged_soil: dict[str, object] = dict(request.geo_context or {})
    if request.soil_type:
        merged_soil["soil_type"] = request.soil_type
    if request.ph is not None:
        merged_soil["ph"] = request.ph
    return await generate_agri_response(
        query=request.query,
        location=location,
        soil_data=merged_soil or None,
        force_offline=request.force_offline,
        preferred_language=request.language,
    )


@app.post("/api/chat/upload", response_model=AgriResponse)
async def chat_upload(
    image: UploadFile | None = File(default=None),
    query: str = Form(default="Analyze this crop leaf image for disease, symptoms, and safe treatment dosage."),
    lat: float | None = Form(default=None),
    lon: float | None = Form(default=None),
    language: str = Form(default="auto"),
    force_offline: bool = Form(default=False),
) -> AgriResponse:
    """Multipart leaf/crop image + optional query endpoint returning strict `AgriResponse`."""
    if image is None or not image.filename:
        raise HTTPException(status_code=400, detail="Missing leaf image file.")
    raw_bytes = await image.read()
    img_bytes, _mime, _size_kb, _compressed = _validate_and_prepare_image(raw_bytes)
    location = {"lat": lat, "lon": lon} if (lat is not None and lon is not None) else None
    return await generate_agri_response(
        query=query.strip() or "Analyze this crop leaf image for disease, symptoms, and treatment dosage.",
        image_bytes=img_bytes,
        location=location,
        force_offline=force_offline,
        preferred_language=language,
    )


@app.post("/api/diagnose", response_model=DiagnoseResponse)
async def diagnose(
    image: UploadFile | None = File(default=None),
    query: str | None = Form(default=None),
    notes: str | None = Form(default=None),
    crop: str | None = Form(default=None),
    language: str | None = Form(default=None),
    lang: str | None = Form(default=None),
    force_offline: bool = Form(default=False),
) -> DiagnoseResponse:
    """Leaf disease diagnosis endpoint with Pillow validation/compression and Gemini Vision."""
    merged_query = query if query is not None else notes
    merged_lang = language or lang or "en"
    return await diagnose_leaf(
        image=image,
        query=merged_query,
        crop=crop,
        language=merged_lang,
        force_offline=force_offline,
    )


@app.get("/api/land", response_model=LandResponse)
async def land_profile(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lon: float = Query(..., ge=-180.0, le=180.0),
    lang: str = Query(default="en"),
    language: str | None = Query(default=None),
    soil_type: str | None = Query(default=None),
    ph: float | None = Query(default=None, ge=0.0, le=14.0),
    force_offline: bool = Query(default=False),
    refresh: bool = Query(default=False),
) -> LandResponse:
    """Geospatial farm profiler combining SQLite geo_cache, Open-Meteo, SoilGrids, and ML top crops."""
    data = await get_land_profile(
        lat=lat,
        lon=lon,
        force_offline=force_offline,
        refresh=refresh,
        lang=language or lang,
    )
    weather = data.get("weather") or {}
    soilgrids = data.get("soilgrids") or {}
    soil_payload: dict[str, object] = {}
    if soilgrids:
        soil_payload.update(soilgrids)
    if soil_type:
        soil_payload["soil_type"] = soil_type
    if ph is not None:
        soil_payload["ph"] = ph
    data["top_crops"] = predict_top_crops_from_telemetry(weather, soil_payload or None, top_k=3)
    return LandResponse(**data)


@app.post("/api/crops/recommend", response_model=CropRecommendResponse)
async def recommend_crops(request: CropRecommendRequest) -> CropRecommendResponse:
    """Return top-3 ML crop predictions from crop_model.pkl for live weather & soil inputs."""
    sat_data: dict[str, object] = {}
    if request.temperature is not None:
        sat_data["temperature"] = request.temperature
    if request.humidity is not None:
        sat_data["humidity"] = request.humidity
    if request.rainfall is not None:
        sat_data["rainfall"] = request.rainfall
    if request.rain_chance is not None:
        sat_data["rain_chance"] = request.rain_chance

    soil_data: dict[str, object] = {}
    if request.soil_type:
        soil_data["soil_type"] = request.soil_type
    if request.ph is not None:
        soil_data["ph"] = request.ph

    if (not sat_data or "humidity" not in sat_data) and request.lat is not None and request.lon is not None:
        try:
            profile = await get_land_profile(lat=request.lat, lon=request.lon)
            w = profile.get("weather") or {}
            sat_data.setdefault("temperature", w.get("temperature_2m"))
            sat_data.setdefault("humidity", w.get("relative_humidity_2m"))
            sat_data.setdefault("precipitation", w.get("precipitation"))
            sat_data.setdefault("rain_chance", w.get("precipitation_probability"))
        except Exception:
            pass

    top = predict_top_crops_from_telemetry(sat_data, soil_data or None, top_k=3)
    return CropRecommendResponse(top_crops=top, source="crop_model.pkl")


app.include_router(voice_router)
app.include_router(auth_router)


# Serve custom `frontend/` (or compiled `frontend/dist/` if present) at `/` AFTER all `/api/*` routes
_root_static_dir = FRONTEND_DIST_DIR if FRONTEND_DIST_DIR.exists() else FRONTEND_DIR
if _root_static_dir.exists():
    app.mount(
        "/",
        StaticFiles(directory=str(_root_static_dir), html=True),
        name="agriveda_frontend",
    )
