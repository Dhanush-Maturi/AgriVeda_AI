"""FastAPI router for cloud voice transcription (`/api/voice/transcribe`) and neural TTS (`/api/voice/speak`)."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import Response

from backend.schemas import VoiceSpeakRequest, VoiceTranscribeResponse
from backend.services.voice import synthesize_speech, transcribe_audio

router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("/transcribe", response_model=VoiceTranscribeResponse)
async def voice_transcribe(
    file: UploadFile = File(...),
    language: str = Form(default="en"),
) -> VoiceTranscribeResponse:
    """Transcribe uploaded audio clip via Groq Whisper with silence & hallucination guard."""
    audio_bytes = await file.read()
    result = await transcribe_audio(
        audio_bytes=audio_bytes,
        filename=file.filename or "recording.webm",
        language=language,
    )
    return VoiceTranscribeResponse(**result)


@router.post("/speak")
async def voice_speak(request: VoiceSpeakRequest) -> Response:
    """Synthesize speech audio/mpeg via keyless Microsoft edge-tts neural Indian voices."""
    mp3_bytes = await synthesize_speech(text=request.text, language=request.language)
    return Response(
        content=mp3_bytes,
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store"},
    )
