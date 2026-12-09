"""Lightweight stateless HMAC auth router (`/api/auth`) for AgriVeda."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import threading
import time
from typing import Literal

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/auth", tags=["auth"])

TOKEN_TTL_SECONDS = 7 * 24 * 3600
_PBKDF2_ITERATIONS = 100_000
_SUPPORTED_LANGS = {"en", "te", "hi"}

_users_lock = threading.Lock()
_registered_users: dict[str, dict[str, str]] = {}


def _get_signing_key() -> bytes:
    secret = (os.environ.get("AUTH_SECRET") or "").strip()
    if not secret:
        # Constant fallback keeps demo/session tokens valid across free-tier container restarts
        secret = "agriveda-stateless-hmac-key-v1"
    return secret.encode("utf-8")


def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64u_decode(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


def _hash_password(password: str, salt: bytes | None = None) -> str:
    actual_salt = salt if salt is not None else os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), actual_salt, _PBKDF2_ITERATIONS)
    return f"{actual_salt.hex()}:{dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, dk_hex = stored_hash.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(dk_hex)
    except Exception:
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return hmac.compare_digest(actual, expected)


def _normalize_identifier(identifier: str) -> str:
    return (identifier or "").strip().lower()


def _normalize_lang(lang: str | None) -> Literal["en", "te", "hi"]:
    code = (lang or "en").strip().lower().split("-")[0]
    return code if code in _SUPPORTED_LANGS else "en"  # type: ignore[return-value]


_DEMO_ALIASES = {"farmer@agriveda.ai", "9876543210"}
_DEMO_RECORD = {
    "name": "Demo Farmer",
    "identifier": "farmer@agriveda.ai",
    "lang": "te",
    "password_hash": _hash_password("agriveda123", salt=b"agriveda-demo-01"),
}


def _create_token(name: str, identifier: str, lang: str) -> str:
    now = int(time.time())
    payload = {
        "sub": identifier,
        "name": name,
        "lang": _normalize_lang(lang),
        "iat": now,
        "exp": now + TOKEN_TTL_SECONDS,
    }
    payload_b64 = _b64u_encode(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    sig = hmac.new(_get_signing_key(), payload_b64.encode("ascii"), hashlib.sha256).digest()
    return f"v1.{payload_b64}.{_b64u_encode(sig)}"


def _verify_token(token: str) -> dict[str, str]:
    try:
        version, payload_b64, sig_b64 = token.split(".", 2)
        if version != "v1":
            raise ValueError("Unsupported token version")
        expected_sig = hmac.new(_get_signing_key(), payload_b64.encode("ascii"), hashlib.sha256).digest()
        provided_sig = _b64u_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, provided_sig):
            raise ValueError("Signature mismatch")
        payload = json.loads(_b64u_decode(payload_b64).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            raise ValueError("Token expired")
        sub = str(payload.get("sub") or "").strip()
        name = str(payload.get("name") or "").strip()
        if not sub or not name:
            raise ValueError("Missing claims")
        return {
            "name": name,
            "identifier": sub,
            "lang": _normalize_lang(str(payload.get("lang") or "en")),
        }
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired session token.") from exc


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    identifier: str = Field(..., min_length=3, max_length=120)
    password: str = Field(..., min_length=4, max_length=128)
    lang: str = Field(default="en")


class LoginRequest(BaseModel):
    identifier: str = Field(..., min_length=1, max_length=120)
    password: str = Field(..., min_length=1, max_length=128)


class UserProfile(BaseModel):
    name: str
    identifier: str
    lang: Literal["en", "te", "hi"]


class AuthResponse(BaseModel):
    token: str
    user: UserProfile


class AuthMeResponse(BaseModel):
    user: UserProfile


@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest) -> AuthResponse:
    """Register a new user in the uptime store and return a signed stateless token."""
    clean_name = payload.name.strip()
    norm_id = _normalize_identifier(payload.identifier)
    norm_lang = _normalize_lang(payload.lang)
    if not clean_name:
        raise HTTPException(status_code=400, detail="Full name is required.")
    if not norm_id or len(norm_id) < 3:
        raise HTTPException(status_code=400, detail="Enter a valid phone number or email.")
    if len(payload.password) < 4:
        raise HTTPException(status_code=400, detail="Password must be at least 4 characters.")

    with _users_lock:
        if norm_id in _DEMO_ALIASES or norm_id in _registered_users:
            raise HTTPException(status_code=409, detail="An account with this phone or email already exists.")
        _registered_users[norm_id] = {
            "name": clean_name,
            "identifier": norm_id,
            "lang": norm_lang,
            "password_hash": _hash_password(payload.password),
        }

    token = _create_token(name=clean_name, identifier=norm_id, lang=norm_lang)
    return AuthResponse(
        token=token,
        user=UserProfile(name=clean_name, identifier=norm_id, lang=norm_lang),
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest) -> AuthResponse:
    """Authenticate against the permanent demo user or newly registered accounts."""
    norm_id = _normalize_identifier(payload.identifier)
    if norm_id in _DEMO_ALIASES:
        record = _DEMO_RECORD
    else:
        with _users_lock:
            record = _registered_users.get(norm_id)

    if not record or not _verify_password(payload.password, record["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid phone/email or password.")

    norm_lang = _normalize_lang(record["lang"])
    token = _create_token(name=record["name"], identifier=record["identifier"], lang=norm_lang)
    return AuthResponse(
        token=token,
        user=UserProfile(name=record["name"], identifier=record["identifier"], lang=norm_lang),
    )


@router.get("/me", response_model=AuthMeResponse)
def auth_me(authorization: str | None = Header(default=None)) -> AuthMeResponse:
    """Verify Bearer token and return the authenticated user profile."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing Authorization Bearer token.")
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Missing Authorization Bearer token.")
    profile = _verify_token(token)
    return AuthMeResponse(user=UserProfile(**profile))
