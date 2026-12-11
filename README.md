<div align="center">

<img src="frontend/assets/icon-crop.webp" alt="AgriVeda AI" width="96" />

# AgriVeda AI — Organic Intelligence

**Offline-first, multilingual, geospatial GenAI agricultural advisory platform for Indian farmers**

*Grow Smarter. Farm Better. With AI — in **English**, **తెలుగు (Telugu)**, and **हिन्दी (Hindi)**.*

[![Python](https://img.shields.io/badge/Python-3.11.9-12372A?style=for-the-badge&logo=python&logoColor=D8EF65)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-10B981?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![RAG](https://img.shields.io/badge/ICAR_RAG-54_Verified_Chunks-367B52?style=for-the-badge)](backend/data/)
[![Languages](https://img.shields.io/badge/Languages-EN_%7C_%E0%B0%A4%E0%B1%86%E0%B0%B2%E0%B1%81%E0%B0%97%E0%B1%81_%7C_%E0%A4%B9%E0%A4%BF%E0%A4%A8%E0%A5%8D%E0%A4%A6%E0%A5%80-EAB308?style=for-the-badge)](#multilingual-experience)
[![Render Cloud](https://img.shields.io/badge/Render_Cloud-%3C_270_MB_RAM-081C14?style=for-the-badge&logo=render&logoColor=77D99A)](#split-cloud-deployment-render--vercel)

[Highlights](#-highlights) • [Architecture](#%EF%B8%8F-architecture) • [Modules](#-platform-modules) • [API Reference](#-api-reference) • [Local Setup](#-local-quickstart) • [Cloud Deploy](#-split-cloud-deployment-render--vercel)

</div>

---

## ✨ Highlights

- **54 Verified ICAR Knowledge Chunks Across 7 Crops & 3 Schemes:** Curated agronomy schedules, pest/disease treatments (`g/litre`, `kg/acre`), and farmer schemes for **Paddy, Wheat, Maize, Cotton, Chilli, Tomato, and Groundnut**, plus **PM-KISAN, PMFBY, and KCC** (`backend/data/*.md`).
- **Dual-Mode Hybrid RAG (`local` & `cloud`):**
  - **Local Mode (`RAG_MODE=local`):** CPU `intfloat/multilingual-e5-small` embeddings in ChromaDB (`agri_knowledge`) + ONNX FlashRank (`ms-marco-MultiBERT-L-12`) reranking + optional local **Ollama (`qwen2.5:3b`)** offline synthesis.
  - **Zero-PyTorch Cloud Mode (`RAG_MODE=cloud`):** Deterministic in-memory `scikit-learn` TF-IDF (`word (1,2)` + `char_wb (3,5)`) + BM25 + canonical EN/TE/HI crop-alias mismatch guard. Fits comfortably inside **Render Free (512 MB RAM)** (`~266 MB` measured Peak RSS) with zero dependency on external embedding endpoints.
- **Resilient AI Synthesis & Vision Waterfall:** Stage-1 intent routing (`openai/gpt-oss-20b`), strict structured `AgriResponse` synthesis across Gemini Vision/Text and Groq (`openai/gpt-oss-120b` & `qwen/qwen3.8-27b` Vision fallback), plus an honest photo-only safety guardrail (`Vision Unavailable`) that never fabricates diagnoses offline.
- **Multilingual Voice Pipeline:** Live recording & upload via Groq Whisper (`whisper-large-v3` -> `whisper-large-v3-turbo` fallback) with silence/hallucination filtering + keyless neural Indian speech synthesis (`edge-tts` MP3 TTS in EN/TE/HI, 15-min cache) and Web Speech API offline fallback.
- **Real-Time Geospatial & Deterministic Crop ML:** Live Open-Meteo weather with `api.met.no` meteorological fallback, 3-second bounded ISRIC SoilGrids lookup, SQLite `geo_cache`, and a pre-trained 22-crop RandomForest model (`backend/ml/crop_model.pkl`, `scikit-learn==1.8.0`).
- **Stateless Auth & Zero-Friction Guest Demo:** Pure Python stdlib HMAC-SHA256 bearer sessions (`backend/auth.py`), pre-seeded demo account (`farmer@agriveda.ai` / `9876543210` / `agriveda123` -> auto-launches Telugu), 1-click **Continue as Guest**, and `?guest=1` deep link support.
- **AgriVeda 2.0 Botanical UI:** Vanilla HTML/CSS/JS PWA (`<80 KB` client `<canvas>` leaf compression, interactive SVG Spray Window & Soil Horizons, synced numeric fertilizer sliders, Dark Botanical `#081C14` & Sunlight Ivory `#F7F6F0` themes).

---

## 🏗️ Architecture

```mermaid
flowchart LR
    UI["AgriVeda 2.0 UI (login.html + index.html + config.js)"] -->|"REST + Bearer HMAC"| API["FastAPI Backend (CORS + 500 JSON Guard)"]
    API -->|"/api/auth/*"| AUTH["Stateless HMAC Auth + Demo Store"]
    API -->|"/api/voice/*"| VOICE["Groq Whisper STT + edge-tts MP3"]
    API -->|"/api/land & /api/crops/recommend"| GEO["Open-Meteo -> met.no + SoilGrids 3s + crop_model.pkl"]
    API -->|"/api/chat & /api/chat/upload"| RTR["Stage 1 Intent Router (gpt-oss-20b / Offline Script)"]

    RTR -->|"use_rag"| RAG["Dual RAG: E5+FlashRank (local) OR TF-IDF+BM25 (cloud)"]
    RTR -->|"use_satellite"| GEO
    RTR -->|"use_web_search"| WEB["ddgs + 10m TTL Cache (Mandi & Schemes)"]

    RAG --> GEN["Structured Generator (AgriResponse JSON)"]
    GEO --> GEN
    WEB --> GEN

    GEN -->|"Cloud Online"| CLOUD["Gemini Flash / Groq gpt-oss-120b / qwen3.8-27b Vision"]
    GEN -->|"Offline / Local"| LOCAL["Ollama qwen2.5:3b / Verified ICAR Cards"]
```

---

## 🌾 Platform Modules

| Module | Route Hash | Capabilities |
| :--- | :--- | :--- |
| **Login & Guest Entry** | `login.html` | Sign In, Register (name, phone/email, preferred language), `Fill Demo Credentials`, password reveal, Sunlight/Dark toggle, and instant **Continue as Guest** (`?guest=1`) |
| **Farmer Dashboard** | `#dashboard` | Cinematic botanical hero, 6 category-accented toolkit cards, real-telemetry **Farmer Workspace** (plot weather/soil state, saved advisory count, offline readiness), and live Quick-Ask phone preview |
| **Voice Companion** | `#voice` | 7-state botanical orb (`idle`, `listening`, `processing`, `speaking`, `unavailable`, `denied`, `error`), WebAudio amplitude meter, Groq Whisper STT, EN/TE/HI starter prompts, structured cards, and `Listen Aloud` neural MP3 playback |
| **Crop Health Studio** | `#disease` | `<canvas>` leaf JPEG compression (`< 80 KB`), animated scan frame with Replace/Remove controls, Gemini + Groq Vision (`qwen/qwen3.8-27b`), sample cases, and symptom-description fallback |
| **Soil & Weather Center** | `#soil` | GPS detection, data provenance badge (`Live Weather`, `Cached`, `User-Adjusted`, `Preset`), illustrative soil horizon SVG cross-section, top-3 RandomForest crop suitability bars, and interactive `Today` / `3-Day` Spray Window chart |
| **Fertilizer & NPK Planner** | `#fert` | Stage-wise (`Basal`, `Vegetative`, `Flowering`) Urea, DAP, MOP dosages across Paddy/Wheat/Tomato, synced sliders + numeric inputs, budget utilization bar, cost donut, and segmented NPK levels |
| **Govt Schemes & Handbook** | `#schemes`, `#handbook` | PM-KISAN, PMFBY, KCC benefits/eligibility checklists with portal-verification disclosure + offline ICAR guides on sowing depth, spray rules, and drip mulching |
| **About & Architecture** | `#about` | 4-step pipeline story (`Ask -> Verify -> Check weather & soil -> Answer`), dynamic knowledge base count (`54 ICAR Docs`), expandable developer architecture details |

---

## 📡 API Reference

| Method & Path | Purpose | Key Payload / Response |
| :--- | :--- | :--- |
| `GET /api/health` | Runtime & knowledge readiness | `{status, chroma_ready, chroma_docs: 54, sqlite_ready, enable_ollama, groq_configured, gemini_configured}` |
| `POST /api/auth/register` | Register in-memory account + issue token | Body `{name, identifier, password, lang}` -> `{token, user}` |
| `POST /api/auth/login` | Authenticate demo or registered user | Body `{identifier, password}` -> `{token, user}` or `401` |
| `GET /api/auth/me` | Validate stateless Bearer token | Header `Authorization: Bearer <token>` -> `{user}` |
| `POST /api/chat` | 6-stage structured agricultural advisory | Body `{query, language, lat, lon, soil_type, ph, force_offline}` -> `AgriResponse` |
| `POST /api/chat/upload` | Leaf photo + optional query diagnosis | Multipart `image` + `query`, `lat`, `lon`, `language`, `force_offline` -> `AgriResponse` |
| `POST /api/diagnose` | Direct structured leaf disease schema | Multipart `image` + optional `crop`, `notes`, `language` -> `DiagnoseResponse` |
| `GET /api/land` | Geospatial weather, soil & top-3 crops | Query `?lat=&lon=&soil_type=&ph=&lang=` -> `LandResponse` |
| `POST /api/crops/recommend` | Deterministic 22-crop ML inference | Body `{temperature, humidity, rainfall, rain_chance, soil_type, ph}` -> top-3 `top_crops` |
| `POST /api/voice/transcribe` | Multilingual speech-to-text | Multipart `file` + `language` -> `{text, model_used, empty}` |
| `POST /api/voice/speak` | Indian neural MP3 speech synthesis | Body `{text, language}` -> `audio/mpeg` bytes |

---

## 💻 Local Quickstart

### 1. Clone & Configure Environment

```powershell
git clone https://github.com/siddharth-meka-16/AgriVeda_AI.git
cd AgriVeda_AI
Copy-Item backend\.env.example backend\.env
```

Edit `backend/.env` (never commit `.env` files):

```env
GROQ_API_KEY=your_groq_key
GEMINI_API_KEY=your_gemini_key
RAG_MODE=local
ENABLE_OLLAMA=true
OLLAMA_MODEL=qwen2.5:3b
```

### 2. Install Dependencies & Build Vector Store

```powershell
pip install -r backend\requirements.txt
python -m backend.ingest
```

### 3. Optional: Local Offline LLM (`Ollama`)

```powershell
ollama pull qwen2.5:3b
ollama serve
```

### 4. Start Server

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/** (redirects to `login.html`, or open **http://127.0.0.1:8000/?guest=1** for instant Guest demo access).

> **Demo Credentials:** `farmer@agriveda.ai` (or `9876543210`) / `agriveda123` (auto-loads Telugu `తెలుగు` experience).

---

## ☁️ Split Cloud Deployment (Render + Vercel)

AgriVeda runs cleanly across **Render Free (512 MB RAM)** for `backend/` and **Vercel Hobby (Static)** for `frontend/`:

### Backend on Render Web Service
- **Root Directory:** `.` (repository root)
- **Build Command:**
  ```bash
  pip install -r backend/requirements-render.txt && python -m backend.ingest
  ```
- **Start Command:**
  ```bash
  uvicorn backend.main:app --host 0.0.0.0 --port $PORT
  ```
- **Environment Variables:**
  - `PYTHON_VERSION=3.11.9`
  - `RAG_MODE=cloud` *(uses deterministic TF-IDF/BM25 retriever; skips PyTorch & FlashRank)*
  - `ENABLE_OLLAMA=false`
  - `GROQ_API_KEY=<your-key>`
  - `GEMINI_API_KEY=<your-key>` *(optional; automatically falls back to Groq if geo-restricted)*
  - `CORS_ORIGINS=https://your-vercel-app.vercel.app`
  - `AUTH_SECRET=<strong-random-string>` *(recommended in production)*

### Frontend on Vercel
- **Root Directory:** `frontend`
- Update `window.AGRIVEDA_API_BASE` in [frontend/config.js](frontend/config.js) to your Render service URL (local `localhost` / `127.0.0.1` automatically stays relative `""`), including cold-start wakeup toast handling (`"Waking up demo server (~45s on free tier)..."`).

---

## 🧪 Verification & Repository Structure

Run the automated release regression test suite:

```powershell
pytest backend/tests/test_qa_release.py -v
```

```text
AgriVeda_AI/
├── backend/
│   ├── main.py                  # FastAPI entrypoint, CORS + 500 JSON guard, static hosting
│   ├── auth.py                  # Stateless HMAC-SHA256 /api/auth/* endpoints & demo user
│   ├── router.py                # ChromaDB access, Vision fallback, ddgs search cache
│   ├── land_service.py          # Open-Meteo + met.no weather fallback + SoilGrids (3s)
│   ├── ingest.py                # Idempotent 54-chunk ICAR ingester (local & cloud modes)
│   ├── cache.py                 # SQLite Q&A and geospatial cache
│   ├── core/
│   │   ├── config.py            # Pydantic Settings (RAG_MODE, timeouts, CORS)
│   │   └── embeddings.py        # Gemini cloud embeddings + HashingVectorizer fallback
│   ├── services/
│   │   ├── router.py            # Groq Stage-1 intent router & Unicode script detector
│   │   ├── rag.py               # Dual RAG: E5+FlashRank (local) & TF-IDF+BM25 (cloud)
│   │   ├── generator.py         # Structured synthesis, Gemini->Groq fallback, photo guard
│   │   ├── geo_ml.py            # scikit-learn RandomForest 22-crop recommendation inference
│   │   └── voice.py             # Groq Whisper STT + edge-tts MP3 neural synthesis
│   ├── routes/voice.py          # /api/voice/transcribe & /api/voice/speak
│   ├── data/                    # 14 curated ICAR crop, pest, fertilizer & scheme guides
│   ├── ml/                      # Pre-trained crop_model.pkl & crop_scaler.pkl
│   ├── tests/                   # Phase 1–4 & QA release automated tests
│   ├── requirements.txt         # Full local development dependencies
│   └── requirements-render.txt  # Lean <512 MB cloud dependencies (scikit-learn==1.8.0)
├── frontend/
│   ├── login.html               # Standalone botanical Login / Register / Guest demo page
│   ├── index.html               # AgriVeda 2.0 workspace & early session guard
│   ├── style.css                # Dark Botanical & Sunlight Ivory responsive design system
│   ├── script.js                # State, Voice Orb, Leaf compression, charts & i18n (EN/TE/HI)
│   ├── config.js                # Environment-aware API base URL configuration
│   └── assets/                  # Hero landscape & 3D WebP toolkit illustrations
└── docs/                        # Architecture specs, API contracts & QA audit logs
```
