"""Multilingual cloud voice pipeline (`backend/services/voice.py`): Groq Whisper STT + keyless edge-tts TTS."""

from __future__ import annotations

import asyncio
import re
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any

import edge_tts
from fastapi import HTTPException
from groq import APIConnectionError, APIError, APITimeoutError, AsyncGroq, RateLimitError

from backend.core.config import settings

MIN_AUDIO_BYTES = 1024
MAX_AUDIO_BYTES = 10 * 1024 * 1024
ALLOWED_AUDIO_EXTENSIONS = {"webm", "mp4", "ogg", "wav", "m4a", "mp3"}
SUPPORTED_STT_LANGUAGES = {"en", "te", "hi"}

STT_PRIMARY_MODEL = "whisper-large-v3"
STT_FALLBACK_MODEL = "whisper-large-v3-turbo"
STT_DOMAIN_PROMPT = (
    "AgriVeda farming query: paddy, wheat, chilli, cotton, urea, DAP, MOP, brown spot, blight, mandi price."
)

PHANTOM_PHRASES = {
    "thank you",
    "thanks for watching",
    "thank you for watching",
    "thanks for listening",
    "you",
    "bye",
    "goodbye",
    "subscribe",
    "mbc",
    "amaraorg",
    "subtitles by the amaraorg community",
}
PROMPT_ECHO_TOKENS = set(re.sub(r"[^\w\s]", "", STT_DOMAIN_PROMPT.lower()).split())

VOICE_MAP = {
    "te": "te-IN-ShrutiNeural",
    "hi": "hi-IN-SwaraNeural",
    "en": "en-IN-NeerjaNeural",
}

TTS_CACHE_MAX_ENTRIES = 64
TTS_CACHE_TTL_SEC = 15 * 60
TTS_TIMEOUT_SEC = 10.0

_tts_cache: OrderedDict[tuple[str, str], tuple[float, bytes]] = OrderedDict()
_groq_client: AsyncGroq | None = None


def _get_groq_client() -> AsyncGroq:
    """Return shared AsyncGroq client configured from settings."""
    global _groq_client
    api_key = settings.GROQ_API_KEY.strip()
    if not api_key:
        raise HTTPException(status_code=503, detail="GROQ_API_KEY is not configured for cloud transcription.")
    if _groq_client is None:
        _groq_client = AsyncGroq(api_key=api_key, timeout=settings.LLM_TIMEOUT_SEC)
    return _groq_client


def _normalize_phrase(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", text.lower())).strip()


def _is_non_speech_segments(segments: Any) -> bool:
    """Return True when Whisper verbose_json segments unanimously indicate silence/noise."""
    if not isinstance(segments, list) or not segments:
        return False
    for seg in segments:
        if isinstance(seg, dict):
            avg_lp = seg.get("avg_logprob")
            no_sp = seg.get("no_speech_prob")
        else:
            avg_lp = getattr(seg, "avg_logprob", None)
            no_sp = getattr(seg, "no_speech_prob", None)
        is_low_conf = isinstance(avg_lp, (int, float)) and avg_lp < -1.0
        is_no_speech = isinstance(no_sp, (int, float)) and no_sp > 0.85
        if not (is_low_conf or is_no_speech):
            return False
    return True


def is_whisper_hallucination(text: str, segments: Any = None) -> bool:
    """Detect empty transcripts, low-confidence noise segments, phantom phrases, or domain prompt echoes."""
    cleaned = (text or "").strip()
    if not cleaned:
        return True
    if _is_non_speech_segments(segments):
        return True
    norm = _normalize_phrase(cleaned)
    if not norm or norm in PHANTOM_PHRASES:
        return True
    if norm in _normalize_phrase(STT_DOMAIN_PROMPT):
        return True
    tokens = norm.split()
    if len(tokens) >= 4:
        overlap = sum(1 for tok in tokens if tok in PROMPT_ECHO_TOKENS)
        if overlap / len(tokens) >= 0.75 and ("agriveda" in norm or "mandi price" in norm):
            return True
    return False


def validate_audio_upload(audio_bytes: bytes, filename: str | None) -> str:
    """Validate audio byte size (1 KB..10 MB) and allowed filename extension, returning clean filename."""
    clean_name = Path(filename or "recording.webm").name
    ext = Path(clean_name).suffix.lower().lstrip(".")
    if ext not in ALLOWED_AUDIO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported audio format '.{ext or 'unknown'}'. Allowed: {', '.join(sorted(ALLOWED_AUDIO_EXTENSIONS))}.",
        )
    size = len(audio_bytes)
    if size < MIN_AUDIO_BYTES or size > MAX_AUDIO_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"Audio upload size ({size} bytes) must be between {MIN_AUDIO_BYTES} bytes and {MAX_AUDIO_BYTES} bytes.",
        )
    return clean_name


async def transcribe_audio(audio_bytes: bytes, filename: str, language: str = "en") -> dict[str, Any]:
    """Transcribe farmer speech via Groq Whisper with automatic turbo fallback and silence guard."""
    safe_name = validate_audio_upload(audio_bytes, filename)
    lang_code = (language or "").strip().lower()
    lang_hint = lang_code if lang_code in SUPPORTED_STT_LANGUAGES else None
    client = _get_groq_client()

    models_to_try = [STT_PRIMARY_MODEL, STT_FALLBACK_MODEL]
    last_err: Exception | None = None
    response: Any = None
    model_used = STT_PRIMARY_MODEL

    for model_name in models_to_try:
        model_used = model_name
        kwargs: dict[str, Any] = {
            "file": (safe_name, audio_bytes),
            "model": model_name,
            "prompt": STT_DOMAIN_PROMPT,
            "response_format": "verbose_json",
            "temperature": 0.0,
        }
        if lang_hint:
            kwargs["language"] = lang_hint
        try:
            response = await client.audio.transcriptions.create(**kwargs)
            break
        except (RateLimitError, APITimeoutError, APIConnectionError, APIError) as exc:
            last_err = exc
            continue
    else:
        raise HTTPException(
            status_code=503,
            detail=f"Cloud speech transcription unavailable ({type(last_err).__name__ if last_err else 'error'}).",
        )

    raw_text = (getattr(response, "text", None) or "").strip()
    segments = getattr(response, "segments", None)
    if segments is None and hasattr(response, "model_extra") and isinstance(response.model_extra, dict):
        segments = response.model_extra.get("segments")
    detected_lang = (
        getattr(response, "language", None)
        or (response.model_extra.get("language") if isinstance(getattr(response, "model_extra", None), dict) else None)
        or lang_hint
        or "en"
    )

    if is_whisper_hallucination(raw_text, segments):
        return {
            "text": "",
            "language": str(detected_lang),
            "model_used": model_used,
            "empty": True,
        }

    return {
        "text": raw_text,
        "language": str(detected_lang),
        "model_used": model_used,
        "empty": False,
    }


def sanitize_speech_text(text: str, max_chars: int = 650) -> str:
    """Strip Markdown/URLs cleanly and truncate on a natural sentence boundary within max_chars."""
    s = text or ""
    s = re.sub(r"```[\s\S]*?```", " ", s)
    s = re.sub(r"\[([^\]]+)\]\((?:https?://|www\.)[^)]+\)", r"\1", s)
    s = re.sub(r"(?:https?://|www\.)\S+", "", s)
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"(\*\*|__|\*|_|~~)", "", s)
    s = re.sub(r"(?m)^\s*#{1,6}\s*", "", s)
    s = re.sub(r"(?m)^\s*[-*•]\s+", "", s)
    s = re.sub(r"(?m)^\s*\d+[.)]\s+", "", s)
    s = s.replace("|", ", ")
    s = re.sub(r"\s+", " ", s).strip()

    if len(s) <= max_chars:
        return s

    clipped = s[:max_chars].rstrip()
    # Prefer ending cleanly at the last sentence boundary past 40% length
    min_cut = int(max_chars * 0.4)
    best_cut = max(
        clipped.rfind(". "),
        clipped.rfind("! "),
        clipped.rfind("? "),
        clipped.rfind("। "),
        clipped.rfind("."),
        clipped.rfind("।"),
    )
    if best_cut >= min_cut:
        return clipped[: best_cut + 1].strip()
    word_cut = clipped.rfind(" ")
    if word_cut >= min_cut:
        return clipped[:word_cut].rstrip(",;:") + "."
    return clipped


def _prune_tts_cache(now: float) -> None:
    expired = [k for k, (exp, _data) in _tts_cache.items() if exp <= now]
    for k in expired:
        _tts_cache.pop(k, None)
    while len(_tts_cache) > TTS_CACHE_MAX_ENTRIES:
        _tts_cache.popitem(last=False)


async def _generate_edge_mp3(cleaned_text: str, voice: str) -> bytes:
    communicate = edge_tts.Communicate(cleaned_text, voice)
    audio_buf = bytearray()
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio":
            data = chunk.get("data")
            if data:
                audio_buf.extend(data)
    return bytes(audio_buf)


async def synthesize_speech(text: str, language: str = "en") -> bytes:
    """Synthesize cleaned advisory text to MP3 bytes using keyless edge-tts with 15-min TTL cache."""
    cleaned = sanitize_speech_text(text)
    if not cleaned:
        raise HTTPException(status_code=400, detail="No speakable text after sanitization.")

    lang_key = (language or "en").strip().lower()
    if lang_key not in VOICE_MAP:
        lang_key = "en"
    voice = VOICE_MAP[lang_key]
    cache_key = (lang_key, cleaned)

    now = time.monotonic()
    _prune_tts_cache(now)
    cached = _tts_cache.get(cache_key)
    if cached is not None and cached[0] > now:
        _tts_cache.move_to_end(cache_key)
        return cached[1]

    last_exc: Exception | None = None
    mp3_bytes = b""
    for _attempt in range(2):
        try:
            mp3_bytes = await asyncio.wait_for(
                _generate_edge_mp3(cleaned, voice),
                timeout=TTS_TIMEOUT_SEC,
            )
            if len(mp3_bytes) >= 256:
                break
        except asyncio.TimeoutError as exc:
            last_exc = exc
            continue
        except Exception as exc:
            last_exc = exc
            break

    if len(mp3_bytes) < 256:
        if isinstance(last_exc, asyncio.TimeoutError):
            raise HTTPException(status_code=503, detail="Neural TTS timed out.") from last_exc
        if last_exc is not None:
            raise HTTPException(status_code=503, detail=f"Neural TTS unavailable: {type(last_exc).__name__}") from last_exc
        raise HTTPException(status_code=503, detail="Neural TTS returned empty audio.")

    _tts_cache[cache_key] = (time.monotonic() + TTS_CACHE_TTL_SEC, mp3_bytes)
    _prune_tts_cache(time.monotonic())
    return mp3_bytes
