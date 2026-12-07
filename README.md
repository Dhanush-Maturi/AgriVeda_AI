# AgriVeda

**AgriVeda** is an offline-first, multilingual (English, Telugu, Hindi), geospatial GenAI agricultural advisory platform built for Indian farmers.

## Architecture Stack

| Stage / Feature | Model / Service / Artifact | Role |
|---|---|---|
| **Intent Router & Translation** | Groq `openai/gpt-oss-20b` (`backend/services/router.py`) | Strict `RouteDecision` JSON routing, multi-tool gating, typo correction, and English keyword extraction (0-call deterministic mode when `force_offline=True`). |
| **Vector DB & Embeddings** | ChromaDB + `intfloat/multilingual-e5-small` (CPU) | Semantic retrieval over curated ICAR crop, pest, fertilizer, and scheme guides (`backend/data/*.md`). |
| **Cross-Encoder Reranker** | FlashRank `ms-marco-MultiBERT-L-12` (CPU ONNX) | Fast local passage reranking (`initial_k=5 -> top_k=3`, 450-char scoring window). |
| **Live Geospatial & Weather** | Open-Meteo Forecast API + ISRIC SoilGrids (3s timeout) + SQLite `geo_cache` | Real-time temperature, humidity, rain probability, wind speed, soil moisture, and spray/irrigation advisories (`GET /api/land`). |
| **Crop Recommendation ML** | Scikit-learn RandomForest (`backend/ml/crop_model.pkl`, `crop_scaler.pkl`) | Deterministic 22-crop recommendation from `[N, P, K, temperature, humidity, ph, rainfall]` (`POST /api/crops/recommend`). |
| **Live Mandi Web Search** | `ddgs` (`region="in-en"`) + 10-min TTL cache (optional Gemini `google_search`) | Real-time Indian mandi commodity rates (`₹/quintal`) with AP regional fallback and noise filtering. |
| **Structured Synthesis & Vision** | Gemini (`gemini-3.1-flash-lite` / `gemini-3-flash-preview`) & Groq `openai/gpt-oss-120b` | Enforces strict `AgriResponse` cards across EN/TE/HI text and `<80 KB` leaf photo uploads (`POST /api/chat`, `POST /api/chat/upload`). |
| **Offline LLM Fallback** | Local Ollama (`qwen2.5:3b`) + verified ICAR cards | Automatic local synthesis when cloud APIs are offline (`ENABLE_OLLAMA=true`). |
| **Frontend** | Vanilla HTML/CSS/JS PWA (`frontend/`) | Multilingual Sunlight/Dark UI (`EN`, `తెలుగు`, `हिन्दी`) with `<canvas>` photo compression (`<80 KB`), calculators, and structured `AgriResponse` cards. |

## Setup

### 1. Environment Variables
Copy `backend/.env.example` to `backend/.env` and add your API keys (never commit `backend/.env`):

```powershell
Copy-Item backend\.env.example backend\.env
```

Required / optional keys in `backend/.env`:
- `GROQ_API_KEY` — Fast intent router & English structured generation
- `GEMINI_API_KEY` — Regional Telugu/Hindi synthesis & leaf photo vision diagnosis
- `ENABLE_OLLAMA=true` and `OLLAMA_MODEL=qwen2.5:3b` (set `ENABLE_OLLAMA=false` on cloud-only deployments)

### 2. Install Backend Dependencies & Build Knowledge Base

```powershell
pip install -r backend\requirements.txt
python -m backend.ingest
```

### 3. Run Locally

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/** in your browser.

### 4. Optional: Local Offline LLM (Ollama)

```powershell
ollama pull qwen2.5:3b
ollama serve
```
