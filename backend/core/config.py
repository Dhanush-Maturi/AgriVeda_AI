"""Centralized configuration for AgriVeda backend."""

from __future__ import annotations

from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_DIR.parent
FRONTEND_DIR = REPO_ROOT / "frontend"
FRONTEND_DIST_DIR = FRONTEND_DIR / "dist"
LANDING_DIR = FRONTEND_DIR

# Load backend/.env first if present, then repo root .env as fallback
load_dotenv(BACKEND_DIR / ".env", override=False)
load_dotenv(REPO_ROOT / ".env", override=False)


class Settings(BaseSettings):
    """Application settings loaded from environment variables / `.env`."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    GROQ_API_KEY: str = ""
    GEMINI_API_KEY: str = ""

    ENABLE_OLLAMA: bool = True
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:3b"

    ENABLE_GEMINI_GROUNDING: bool = False
    ENABLE_LOCAL_WHISPER: bool = True

    CHROMA_DIR: Path = BACKEND_DIR / "chroma_db"
    SQLITE_DB_PATH: Path = BACKEND_DIR / "agriveda_cache.db"

    RAG_MODE: str = "local"  # "local" (E5-small + FlashRank) | "cloud" (gemini-embedding-001)
    CHROMA_COLLECTION: str = "agri_knowledge"
    CHROMA_CLOUD_COLLECTION: str = "agriveda_icar_cloud"
    EMBEDDING_MODEL: str = "intfloat/multilingual-e5-small"
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    GEMINI_VISION_MODEL: str = "gemini-3-flash-preview"

    CONNECTIVITY_TIMEOUT_SEC: float = 1.5
    LLM_TIMEOUT_SEC: float = 15.0
    CORS_ORIGINS: str = ""

    def is_cloud_rag(self) -> bool:
        return (self.RAG_MODE or "local").strip().lower() == "cloud"

    def active_chroma_collection(self) -> str:
        return self.CHROMA_CLOUD_COLLECTION if self.is_cloud_rag() else self.CHROMA_COLLECTION

    def resolved_chroma_dir(self) -> Path:
        p = Path(self.CHROMA_DIR)
        return p if p.is_absolute() else (BACKEND_DIR / p).resolve()

    def resolved_sqlite_path(self) -> Path:
        p = Path(self.SQLITE_DB_PATH)
        return p if p.is_absolute() else (BACKEND_DIR / p).resolve()


settings = Settings()
