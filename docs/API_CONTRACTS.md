# API_CONTRACTS.md — AgriVeda HTTP & JSON Contracts

Base URL (same origin): `/api`
All `/api/*` endpoints MUST be excluded from Service Worker caching.
Standard error envelope on `4xx`/`5xx`:
```json
{
  "detail": "Human-readable error message",
  "error_code": "INVALID_INPUT | PAYLOAD_TOO_LARGE | SERVICE_UNAVAILABLE"
}
```

---

## 0. `GET /api/health`
Lightweight readiness & connectivity probe used by the PWA Online/Offline monitor and deployment checks.

**Response `200 OK`:**
```json
{
  "status": "ok",
  "chroma_ready": true,
  "chroma_docs": 30,
  "chroma_documents": 30,
  "sqlite_ready": true,
  "enable_ollama": true,
  "ollama_available": false,
  "groq_configured": true,
  "gemini_configured": true
}
```

---

## 1. `POST /api/chat`
4-tier waterfall agricultural Q&A endpoint (SQLite Cache → ChromaDB + optional DuckDuckGo → Groq / Ollama / Raw Cards).

### Request (`application/json`)
```json
{
  "query": "My paddy leaves have diamond shaped spots, what should I spray?",
  "lang": "en",
  "category": "leaf",
  "force_offline": false,
  "geo_context": {
    "lat": 17.39,
    "lon": 78.49,
    "soil_moisture_0_7cm": 0.28,
    "rain_mm": 4.2,
    "temp_c": 29.5,
    "soil_ph": 6.8
  }
}
```
| Field | Type | Required | Constraints / Notes |
|---|---|---|---|
| `query` | `string` | Yes | Min length 2, max length 1000. |
| `language` / `lang` | `string` | No | `"en"` (default), `"te"`, `"hi"` (or `"auto"`). Accepts either `language` or `lang`. |
| `category` | `string \| null` | No | Optional filter: `"crops"`, `"pests"`, `"fertilizers"`, `"schemes"` (aliases `"leaf"`, `"npk"`, `"scheme"` mapped automatically; `"general"`/`"all"`/`null` = unfiltered). |
| `force_offline` | `boolean` | No | Default `false`. Skips Tier 1 cache & online APIs to exercise offline tier cleanly. |
| `lat` | `float \| null` | No | Optional latitude (`-90` to `90`); when paired with `lon`, injects `land_summary` into LLM context. |
| `lon` | `float \| null` | No | Optional longitude (`-180` to `180`); paired with `lat`. |
| `geo_context` | `object \| null` | No | Optional pre-fetched summary from `/api/land` to contextualize spray/NPK advice. |

### Response `200 OK`
```json
{
  "answer": "Diamond-shaped grey-centered spots on paddy indicate Rice Blast (Magnaporthe oryzae). Avoid excess nitrogen...",
  "mode": "online_groq",
  "tier_used": "online_groq",
  "data_kb": 1.8,
  "cached": false,
  "language": "en",
  "lang": "en",
  "category": "pests",
  "min_cosine_distance": 0.21,
  "web_search_used": false,
  "citations": [
    {
      "id": "paddy_pests_blast_bph__00",
      "title": "Paddy Rice Blast, Brown Spot & BPH Management",
      "source": "ICAR",
      "category": "pests",
      "distance": 0.21,
      "snippet": "Apply Tricyclazole 75% WP @ 0.6 g/litre of water..."
    }
  ],
  "latency_ms": 642
}
```
- `mode` / `tier_used` enum: `"cache" | "online_groq" | "offline_ollama" | "offline_rag_cards"`
- When `mode == "cache"`, `cached` is `true` and `data_kb` is `0`.
- When `mode == "offline_rag_cards"`, `answer` is cleanly formatted from the top 2 verified ChromaDB passages (never fabricated LLM text), and `citations` contains the matched passage cards.

---

## 2. `POST /api/diagnose`
Leaf disease diagnosis using compressed (`< 80 KB`) JPEG uploads and Gemini `gemini-2.5-flash` (with offline ChromaDB card fallback).

### Request (`multipart/form-data`)
| Field | Type | Required | Constraints / Notes |
|---|---|---|---|
| `image` | `file` (UploadFile) | Yes | JPEG/PNG/WebP image. Missing, empty, or unreadable image bytes return `400`. Server verifies and Pillow-compresses images `> 100 KB` down to `<= 80 KB` JPEG before sending to Gemini. |
| `language` / `lang` | `string` | No | `"en"` (default), `"te"`, `"hi"`. |
| `query` / `notes` | `string` | No | Optional farmer symptom description or question (also used for ChromaDB fallback if offline). |
| `crop` | `string` | No | Optional crop hint (`"paddy"`, `"cotton"`, `"chilli"`, etc.). |
| `force_offline` | `boolean` | No | Default `false`. |

### Response `200 OK`
```json
{
  "diagnosis": "Rice Blast (Leaf Blast) — Spray Tricyclazole 75% WP @ 0.6 g/litre of water...",
  "disease_name": "Rice Blast (Leaf Blast)",
  "confidence": "high",
  "is_healthy": false,
  "symptoms": [
    "Spindle/diamond-shaped lesions with grey centers and brown margins"
  ],
  "treatment_steps": [
    "Drain excess standing water temporarily if feasible.",
    "Spray Tricyclazole 75% WP @ 0.6 g/litre of water during dry weather."
  ],
  "organic_options": [
    "Pseudomonas fluorescens foliar spray @ 10 g/litre"
  ],
  "prevention": [
    "Avoid excessive urea top-dressing; split nitrogen doses."
  ],
  "summary_text": "Rice Blast detected. Spray Tricyclazole 75% WP @ 0.6 g/L in dry weather and avoid excess urea.",
  "language": "en",
  "lang": "en",
  "image_size_kb": 46.8,
  "compressed": false,
  "under_80kb": true,
  "mode": "online_gemini",
  "tier_used": "online_gemini",
  "citations": [],
  "latency_ms": 1420
}
```
- `mode` / `tier_used` enum: `"online_gemini" | "offline_rag_cards" | "offline_notice"`
- Offline behavior: If offline / Gemini unavailable, `confidence` is `"unavailable"`, `disease_name` explains offline visual check limitation, and `citations` / `treatment_steps` surface matching ChromaDB disease management cards (if `crop` or `notes` matched) without fabricating a visual diagnosis.

---

## 3. `POST /api/voice`
Speech-to-text transcription using Groq `whisper-large-v3-turbo` online, falling back to lazy-loaded CPU `faster-whisper` (`base`, `int8`) offline.

### Request (`multipart/form-data`)
| Field | Type | Required | Constraints / Notes |
|---|---|---|---|
| `audio` | `file` (UploadFile) | Yes | Audio blob from `MediaRecorder` (`audio/webm`, `audio/ogg`, `audio/wav`, `audio/mp4`). Max size `5 MB`. |
| `lang` | `string` | No | `"en"`, `"te"`, `"hi"`, or `"auto"` (default `"auto"`). |
| `force_offline` | `boolean` | No | Default `false`. |

### Response `200 OK`
```json
{
  "transcript": "వరి ఆకులపై మచ్చలు ఉన్నాయి ఏ మందు వాడాలి",
  "detected_lang": "te",
  "tier_used": "groq_whisper",
  "latency_ms": 510
}
```
- `tier_used` enum: `"groq_whisper" | "faster_whisper"`
- If both Groq and `faster-whisper` are unavailable (e.g., offline + `ENABLE_LOCAL_WHISPER=false`), returns `503 SERVICE_UNAVAILABLE` with `"detail": "Offline speech recognition is unavailable on this deployment."`.

---

## 4. `GET /api/land`
Geospatial soil & weather profiler combining SQLite `geo_cache`, Open-Meteo Agriculture API (primary), and ISRIC SoilGrids (secondary, strict 3-second timeout).

### Query Parameters
| Param | Type | Required | Constraints / Notes |
|---|---|---|---|
| `lat` | `float` | Yes | `-90.0` to `90.0` (India typical: `6.0`–`38.0`). |
| `lon` | `float` | Yes | `-180.0` to `180.0` (India typical: `68.0`–`98.0`). |
| `lang` / `language` | `string` | No | `"en"` (default), `"te"`, `"hi"`. |
| `force_offline` | `boolean` | No | Default `false`. Returns cached SQLite `geo_cache` profile if available without hitting external APIs. |
| `refresh` | `boolean` | No | Default `false`. Bypasses `geo_cache` TTL when `true`. |

### Response `200 OK`
```json
{
  "coord_key": "16.51,80.65",
  "lat": 16.51,
  "lon": 80.65,
  "cached": false,
  "weather": {
    "temperature_2m": 29.4,
    "relative_humidity_2m": 64.0,
    "precipitation": 0.0,
    "soil_moisture_0_to_1cm": 0.24,
    "soil_temperature_0cm": 27.1,
    "et0_mm": 4.8
  },
  "soilgrids": {
    "phh2o": 6.7,
    "clay": 31.2,
    "sand": 42.5,
    "nitrogen": 0.9
  },
  "soilgrids_status": "ok",
  "advisories": [
    {
      "type": "spray_window",
      "status": "favorable",
      "message": "No rain detected and moderate humidity (64%) — favorable window for foliar spraying."
    }
  ],
  "land_summary": "Location (16.51, 80.65): Temp 29.4°C, Humidity 64%, Precipitation 0.0 mm, Topsoil Moisture 0.24 m³/m³, Soil Temp 27.1°C; Soil pH 6.7, Clay 31.2%, Sand 42.5%, Nitrogen 0.9 g/kg.",
  "lang": "en",
  "fetched_at": "2026-12-06T14:00:00Z",
  "latency_ms": 880
}
```
- `soilgrids_status` enum: `"ok" | "timeout" | "unavailable" | "cached"`
- If ISRIC SoilGrids exceeds **3.0 seconds** or errors, `soilgrids` is `null` and `soilgrids_status` is `"timeout"` (or `"unavailable"`), while `weather` and `advisories` still return `200 OK`.
- If offline and a cached `geo_cache` record exists (even if expired), return the cached record with `cached: true` and `soilgrids_status: "cached"` rather than failing.
