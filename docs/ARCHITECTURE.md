# ARCHITECTURE.md — AgriVeda System Design

## 1. High-Level Deployment & Routing Topology

FastAPI (`backend/main.py`) serves as the single unified origin on Uvicorn:
- `GET /` and `/assets/*`, `/style.css`, `/script.js` → Static mount of protected **`/landing/`** (read-only).
- `GET /app` and `/app/*` → Compiled React PWA (**`/frontend/dist`**) with SPA index fallback to `/frontend/dist/index.html` and PWA assets scoped under `base: '/app/'`.
- `/api/*` → FastAPI JSON & multipart endpoints (`/api/chat`, `/api/diagnose`, `/api/voice`, `/api/land`, `/api/health`).

```
Browser / Mobile PWA
   ├── GET /          ──▶ StaticFiles(/landing) [PROTECTED / READ-ONLY]
   ├── GET /app/*     ──▶ StaticFiles(/frontend/dist) + SPA fallback
   └── /api/*         ──▶ FastAPI API Routers (excluded from Workbox SW cache)
```

---

## 2. The 4-Tier Waterfall Routing Architecture (`/api/chat`)

Every text/voice-transcribed query follows a deterministic 4-tier waterfall designed to minimize bandwidth (`0 KB` on repeats), guarantee factual agricultural grounding, and survive total connectivity loss.

```
User Query (text, lang ∈ {en, te, hi}, optional geo_context)
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TIER 1: Local SQLite Q&A Cache (0 KB network, <5 ms)                    │
│  - Normalize query (lowercase, strip whitespace/punctuation, + lang)    │
│  - Lookup `qa_cache` (where created_at / ttl not expired)               │
│  - HIT  ──▶ Return cached answer immediately (`tier_used="sqlite_cache"`)│
│  - MISS ──▶ Proceed to Tier 2                                           │
└─────────────────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TIER 2: Local ChromaDB Vector RAG (CPU, <100 ms)                        │
│  - Embed with `intfloat/multilingual-e5-small` prefixed `"query: "`     │
│  - Query `./chroma_db` collection `agri_knowledge` (top_k=4)            │
│  - Record best cosine distance `d_min`                                  │
│  - Optional Web Augmentation Gate (ONLY if online AND d_min >= 0.40):   │
│      └─▶ DuckDuckGo (`ddgs`) in try/except (<=5s) → extra web snippets  │
└─────────────────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TIER 3: Signal & Environment Switch                                     │
│                                                                         │
│  ┌─ Online Path (network reachable + GROQ_API_KEY present) ──────────┐  │
│  │  Groq API (`llama-3.3-70b-versatile`)                             │  │
│  │  Prompt = System agricultural rules + Tier 2 passages (+ ddgs)    │  │
│  │  + optional land/weather context + target output lang (en/te/hi)  │  │
│  │  Success ──▶ Store in SQLite `qa_cache` ─▶ `tier_used="groq"`     │  │
│  │  Failure/Offline ──▶ Fall through to Offline Path                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                    │                                    │
│                                    ▼                                    │
│  ┌─ Offline Path (`ENABLE_OLLAMA` Switch) ───────────────────────────┐  │
│  │  IF ENABLE_OLLAMA=true AND Ollama reachable:                      │  │
│  │     Ollama local (`qwen2.5:3b` quantized) + Tier 2 passages       │  │
│  │     Success ──▶ Store in SQLite `qa_cache` ─▶ `tier_used="ollama"`│  │
│  │     Failure ──▶ Fall through to Raw ChromaDB Cards                │  │
│  │  IF ENABLE_OLLAMA=false (Cloud/Low-RAM) OR Ollama unavailable:    │  │
│  │     Return verified Tier 2 ChromaDB passage cards directly        │  │
│  │     ──▶ `tier_used="chromadb_cards"` (do NOT poison cache as LLM) │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TIER 4: Client-Side Delivery & Offline Persistence                      │
│  - Structured response (answer, cards/citations, tier_used, latency)    │
│  - Browser stores conversation turn in IndexedDB                        │
│  - Browser speaks answer aloud via `window.speechSynthesis` (te/hi/en)  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Routing Behavior for Other Endpoints
1. **`/api/diagnose` (Leaf Disease Vision):**
   - Client compresses image on `<canvas>` to `< 80 KB` JPEG.
   - Online: Gemini API (`gemini-2.5-flash`) analyzes leaf + optional crop/language hint and returns structured diagnosis, confidence, symptoms, and safe treatment steps.
   - Offline / Gemini unavailable: Extracts any user text hint or falls back to ChromaDB disease reference cards (`tier_used="chromadb_cards"`) with an explicit offline-mode advisory notice (never fabricating a visual diagnosis).
2. **`/api/voice` (Speech-to-Text):**
   - Online: Groq Whisper (`whisper-large-v3-turbo`) transcribes audio (`webm`/`ogg`/`wav`/`m4a`) with language hint (`en`/`te`/`hi`).
   - Offline: Lazy-loaded `faster-whisper` (`base`, `int8` on CPU) transcribes locally without exceeding 8 GB RAM budget.
3. **`/api/land` (Geospatial Farm Profiler):**
   - Step 1: Round `(lat, lon)` to 2 decimal places (`~1.1 km` grid key) and check SQLite `geo_cache` (TTL: 3 hours for weather, 7 days for SoilGrids).
   - Step 2 (if cache miss / refresh):
     - Primary: **Open-Meteo Agriculture API** (soil moisture `0-7cm`/`7-28cm`, soil temp, precipitation, temperature, `ET0` evapotranspiration).
     - Secondary: **ISRIC SoilGrids REST API** (pH, clay/sand/silt, organic carbon, nitrogen) wrapped in a **strict 3.0-second `try/except` timeout**. Failure degrades cleanly to `soilgrids: null` while preserving Open-Meteo results.
   - Step 3: Compute deterministic spray/irrigation advisories + persist to `geo_cache`.

---

## 3. Dual-Environment (`ENABLE_OLLAMA`) Deployment Design

| Capability | Local / Edge Laptop (`ENABLE_OLLAMA=true`) | Cloud / Render / Railway (`ENABLE_OLLAMA=false`) |
|---|---|---|
| Vector Retrieval | ChromaDB + `multilingual-e5-small` (CPU) | ChromaDB + `multilingual-e5-small` (CPU) |
| Online Text LLM | Groq `llama-3.3-70b-versatile` | Groq `llama-3.3-70b-versatile` |
| Offline Text Fallback | Ollama `qwen2.5:3b` (quantized) | **Raw ChromaDB verified ICAR cards** (no Ollama call attempted) |
| Online Vision | Gemini `gemini-2.5-flash` | Gemini `gemini-2.5-flash` |
| Online Voice | Groq `whisper-large-v3-turbo` | Groq `whisper-large-v3-turbo` |
| Offline Voice | `faster-whisper` (`base`, `int8`, lazy-loaded) | Optional / disabled if `ENABLE_LOCAL_WHISPER=false` (defaults `true` locally) |
| RAM Footprint | ~2.5–4.5 GB peak (lazy Whisper + 3B Q4 Ollama) | <1.2 GB (FastAPI + E5-small CPU) |

---

## 4. ChromaDB Schema (`./chroma_db`)

- **Client:** `chromadb.PersistentClient(path=settings.CHROMA_DIR)` (default `./chroma_db`)
- **Collection Name:** `agri_knowledge`
- **Distance Metric:** Cosine (`metadata={"hnsw:space": "cosine"}`)
- **Embedding Model:** `intfloat/multilingual-e5-small` (384-dim, CPU, normalized embeddings)
  - Document insertion format: `"passage: " + passage_text`
  - Query format: `"query: " + query_text`
- **Document Record Structure:**
  - `id`: Deterministic slug, e.g. `"paddy_pests_blast_bph__00"`
  - `document`: Clean factual English/multilingual agricultural passage (stored with `"passage: "` prefix for embedding)
  - `metadata`:
    ```json
    {
      "category": "crops | pests | fertilizers | schemes",
      "source": "ICAR | ICAR-CICR | PJTSAU | Govt of India",
      "title": "Short human-readable card title",
      "filename": "paddy_pests_blast_bph.md",
      "chunk_index": 0,
      "lang": "en"
    }
    ```
- **Relevance Threshold:**
  - Cosine distance `< 0.40` → Strong in-corpus match.
  - Cosine distance `>= 0.40` (when online) → Triggers DuckDuckGo (`ddgs`) live search augmentation.

---

## 5. SQLite Schema (`./agriveda_cache.db`)

Managed via Python `sqlite3` (WAL mode enabled for safe concurrent reads/writes):

### Table 1: `qa_cache`
Stores normalized exact/repeat Q&A responses for `0 KB` instant retrieval.
```sql
CREATE TABLE IF NOT EXISTS qa_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_hash TEXT NOT NULL,
    normalized_query TEXT NOT NULL,
    raw_query TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'all',
    language TEXT NOT NULL CHECK (language IN ('en', 'te', 'hi', 'auto')),
    answer TEXT NOT NULL,
    citations_json TEXT NOT NULL DEFAULT '[]',
    source_mode TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    UNIQUE(query_hash, category, language)
);
CREATE INDEX IF NOT EXISTS idx_qa_cache_lookup ON qa_cache(query_hash, category, language);
```
*Note:* Raw fallback cards (`tier_used="chromadb_cards"`) are NOT cached into `qa_cache` so that once connectivity or Groq/Ollama returns, the next query receives a full synthesized response.

### Table 2: `geo_cache`
Caches Open-Meteo + SoilGrids profiles keyed by rounded coordinates (`lat_round`, `lon_round` at 2 decimals).
```sql
CREATE TABLE IF NOT EXISTS geo_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    coord_key TEXT NOT NULL UNIQUE, -- e.g. "17.39,78.49"
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    weather_json TEXT NOT NULL,
    soilgrids_json TEXT,            -- nullable if SoilGrids timed out
    advisory_json TEXT NOT NULL,
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_geo_cache_key ON geo_cache(coord_key);
```

---

## 6. Frontend PWA Architecture (`/frontend`)

- **Build & Routing:** Vite (`base: '/app/'`) outputting to `/frontend/dist`.
- **PWA (`vite-plugin-pwa`):**
  - `registerType: 'autoUpdate'`
  - Manifest `start_url: '/app/'`, `scope: '/app/'`, theme color `#183F2B`, background color `#F7F5EB`.
  - Workbox `navigateFallback: '/app/index.html'`, `navigateFallbackDenylist: [/^\/api\//]`.
  - Workbox `runtimeCaching`: **Strictly excludes `/api/*`** (`NetworkOnly` for `/api/.*`). Only static UI assets/fonts/icons are cached.
- **Offline History (IndexedDB):**
  - Store `chats` (query, response, category, lang, tier_used, timestamp, optional thumbnail blob/base64 `<80 KB`) and `land_profiles` (last GPS result) so farmers can review past guidance in Airplane Mode even before hitting the server.
- **Live Connectivity Detection:**
  - Combines `navigator.onLine` + periodic/on-demand lightweight `/api/health` probe + manual "Simulate Offline" toggle (matching the landing page demo UX) to display the live Online / Offline status badge.
