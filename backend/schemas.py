"""Pydantic v2 request and response schemas matching docs/API_CONTRACTS.md."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class HealthResponse(BaseModel):
    status: str = "ok"
    chroma_ready: bool
    chroma_docs: int
    chroma_documents: int
    sqlite_ready: bool
    enable_ollama: bool
    ollama_available: bool
    groq_configured: bool
    gemini_configured: bool


class CitationItem(BaseModel):
    id: str
    title: str
    source: str
    category: str
    distance: float
    snippet: str


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    language: str = Field(default="auto")
    lang: str | None = Field(default=None)
    category: str | None = Field(default=None)
    force_offline: bool = Field(default=False)
    lat: float | None = Field(default=None, ge=-90.0, le=90.0)
    lon: float | None = Field(default=None, ge=-180.0, le=180.0)
    soil_type: str | None = Field(default=None)
    ph: float | None = Field(default=None, ge=0.0, le=14.0)
    geo_context: dict[str, Any] | None = Field(default=None)

    @model_validator(mode="after")
    def _resolve_lang_alias(self) -> "ChatRequest":
        if self.language == "auto" and self.lang:
            self.language = self.lang
        return self


class ChatResponse(BaseModel):
    answer: str
    mode: Literal["cache", "online_groq", "offline_ollama", "offline_rag_cards"]
    tier_used: str
    data_kb: float
    cached: bool
    language: str
    lang: str
    category: str
    min_cosine_distance: float | None = None
    web_search_used: bool = False
    citations: list[CitationItem] = Field(default_factory=list)
    latency_ms: int


class WeatherMetrics(BaseModel):
    temperature_2m: float | None = None
    relative_humidity_2m: float | None = None
    precipitation: float | None = None
    wind_speed_10m: float | None = None
    precipitation_probability: float | None = None
    soil_moisture_0_to_1cm: float | None = None
    soil_temperature_0cm: float | None = None
    et0_mm: float | None = None


class SoilGridsMetrics(BaseModel):
    phh2o: float | None = None
    clay: float | None = None
    sand: float | None = None
    nitrogen: float | None = None


class LandAdvisory(BaseModel):
    type: str
    status: str
    message: str


class CropRecommendationItem(BaseModel):
    crop: str
    confidence_pct: int


class CropRecommendRequest(BaseModel):
    temperature: float | None = None
    humidity: float | None = None
    rainfall: float | None = None
    rain_chance: float | None = None
    ph: float | None = None
    soil_type: str | None = None
    lat: float | None = Field(default=None, ge=-90.0, le=90.0)
    lon: float | None = Field(default=None, ge=-180.0, le=180.0)


class CropRecommendResponse(BaseModel):
    top_crops: list[CropRecommendationItem]
    source: str = "crop_model.pkl"


class LandResponse(BaseModel):
    coord_key: str
    lat: float
    lon: float
    cached: bool
    weather: WeatherMetrics | None = None
    soilgrids: SoilGridsMetrics | None = None
    soilgrids_status: str
    advisories: list[LandAdvisory] = Field(default_factory=list)
    land_summary: str
    top_crops: list[CropRecommendationItem] = Field(default_factory=list)
    lang: str = "en"
    fetched_at: str
    latency_ms: int


class DiagnoseResponse(BaseModel):
    diagnosis: str
    disease_name: str
    confidence: str
    is_healthy: bool | None = None
    symptoms: list[str] = Field(default_factory=list)
    treatment_steps: list[str] = Field(default_factory=list)
    organic_options: list[str] = Field(default_factory=list)
    prevention: list[str] = Field(default_factory=list)
    summary_text: str
    language: str
    lang: str
    image_size_kb: float
    compressed: bool
    under_80kb: bool
    mode: Literal["online_gemini", "offline_rag_cards", "offline_notice"]
    tier_used: str
    citations: list[CitationItem] = Field(default_factory=list)
    latency_ms: int


class RouteDecision(BaseModel):
    """Stage 1 intent router contract for Groq strict JSON Schema / Gemini response_schema."""

    model_config = ConfigDict(extra="forbid")

    intent: Literal["crop_advice", "disease", "market_price", "weather_geo", "general", "out_of_scope"]
    language: str = Field(description="ISO 639-1 code, e.g., 'en', 'te', 'hi'.")
    english_query: str = Field(
        description="Concise English translation/keywords of the user query for vector and web search. If already English, return the cleaned query."
    )
    use_rag: bool
    use_satellite: bool
    use_web_search: bool


class AgriResponse(BaseModel):
    """Stage 3/4/5 structured advisory output contract."""

    model_config = ConfigDict(extra="forbid")

    direct_answer: str = Field(
        description="Max 2 concise sentences directly answering the query."
    )
    action_steps: list[str] = Field(
        description="Max 3 short, actionable steps under 15 words each."
    )
    key_metrics: dict[str, str] | None = Field(
        default=None,
        description="Exact numbers/units only, e.g., dosage, price, NDVI.",
    )
    warning: str | None = Field(
        default=None,
        description="Optional 1-sentence critical caution.",
    )
    source_used: str = Field(
        description="Pipeline sources used, e.g., 'Satellite + ML + Gemini' or 'Offline Ollama'."
    )


class VoiceTranscribeResponse(BaseModel):
    """Cloud STT response contract for POST /api/voice/transcribe."""

    text: str
    language: str
    model_used: str
    empty: bool = False


class VoiceSpeakRequest(BaseModel):
    """TTS synthesis request contract for POST /api/voice/speak."""

    text: str = Field(..., min_length=1, max_length=3000)
    language: str = Field(default="en")
