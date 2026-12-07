# FEATURES.md — Scoped Product Roadmap (P0 / P1 / P2)

All features must honor AgriVeda's core constraints: `< 80 KB` leaf uploads, `0 KB` repeat responses, multilingual support (`EN`, `తెలుగు`, `हिन्दी`), and protected `/landing/`.

---

## P0 — Core MVP (Backend Brain, Knowledge Base & Waterfall)
Must be rock-solid before UI integration begins.

1. **FastAPI Unified Server & Protected Landing Mount**
   - Serve `/landing/` at `/` untouched (read-only).
   - Provide `/api/health` reporting environment flags (`enable_ollama`, `groq_configured`, `gemini_configured`, `chroma_count`).
2. **Curated Multilingual-Ready Vector Knowledge Base (ChromaDB)**
   - Seed `agriveda_knowledge` collection in `./chroma_db` with verified Indian agricultural passages (ICAR crop guides for Paddy, Cotton, Wheat, Chilli, Tomato; NPK stage schedules; pest/disease spray safety; Government schemes: PM-KISAN, PMFBY, KCC, Soil Health Card).
   - Embed using `intfloat/multilingual-e5-small` on CPU with mandatory `"passage: "` and `"query: "` prefixes so Telugu (`తెలుగు`) and Hindi (`हिन्दी`) queries retrieve English ICAR passages cross-lingually.
3. **SQLite Local Q&A & Geo Cache (`./agriveda.db`)**
   - Deterministic query normalization + hashing (`(query_hash, lang)`).
   - `0 KB` cache hit return path on repeated queries.
4. **Tiered Text RAG (`/api/chat`)**
   - Online: Groq `llama-3.3-70b-versatile` grounded strictly in ChromaDB retrieved passages, answering in the user's selected language (`en`, `te`, `hi`).
   - Offline (`ENABLE_OLLAMA=true`): Local Ollama `qwen2.5:3b` quantized fallback using the same retrieved passages.
   - Cloud/Low-RAM Degraded Fallback (`ENABLE_OLLAMA=false` or Ollama down): Structured raw ChromaDB verified cards (`tier_used="chromadb_cards"`).
5. **Leaf Disease Vision Diagnosis (`/api/diagnose`)**
   - Accept compressed JPEG (`< 80 KB` target, hard server validation cap e.g. `<= 256 KB` with warning if `> 80 KB`).
   - Online: Gemini `gemini-2.5-flash` returning structured disease name, confidence, symptoms, organic & chemical treatment options, and preventive steps in the requested language.
   - Offline fallback: Honest offline notice + relevant ChromaDB disease cards if crop/symptom hint is supplied.

---

## P1 — React PWA, Voice UI & Primary Geospatial Intelligence
Turns the MVP backend into a field-ready farmer PWA.

1. **React + Vite + Tailwind PWA (`/app/`)**
   - Matches AgriVeda's Sunlight (`#F7F5EB` / `#183F2B` / `#047857`) and Dark Emerald (`#0E2217` / `#163323` / `#10B981`) themes with theme toggle.
   - Category pills: `Leaf`, `Weather`, `NPK`, `Scheme`.
   - Language switcher: `EN`, `తెలుగు`, `हिन्दी` (translating UI chrome, placeholders, and setting API `lang`).
   - Live Online / Offline status badge + tier/bandwidth indicator (`Cached · 0 KB`, `Groq Online`, `Offline Local AI`, `Offline Cards`).
   - Workbox PWA configuration (`base: '/app/'`) caching static assets only and **strictly excluding `/api/*`**.
2. **Client-Side `<canvas>` Leaf Image Compressor**
   - Resizes and iteratively lowers JPEG quality inside the browser until output is strictly `< 80 KB` before posting to `/api/diagnose`, displaying the compressed KB size badge.
3. **Voice Input (`MediaRecorder` / `/api/voice` / `whisper-large-v3-turbo`) — `[DEFERRED - DO NOT IMPLEMENT]`**
   - *(Excluded from Phase 3 & Phase 4)* Record farmer speech in browser and upload to `/api/voice` (`whisper-large-v3-turbo`).
   - **Voice Playback (`window.speechSynthesis` — Active in P1):** One-tap "Listen" button on every AI response using browser-native `window.speechSynthesis` with `en-IN` / `te-IN` / `hi-IN` voice selection.
4. **1-Tap GPS Farm Profiler (`/api/land` — Primary Open-Meteo)**
   - Browser `navigator.geolocation` (plus manual preset districts for desktop testing) sends `(lat, lon)` to `/api/land`.
   - Fetches Open-Meteo Agriculture API: soil moisture (`0–7 cm`, `7–28 cm`), soil temperature, ambient temp, rainfall/precipitation probability, and `ET0` evapotranspiration.
   - Generates actionable spray/irrigation advice (e.g., "High rain risk — delay foliar spray") and caches in SQLite `geo_cache` + browser IndexedDB.
5. **IndexedDB Offline Chat & Farm History**
   - Persists chat messages, leaf scan thumbnails, and last land profile locally in IndexedDB so opening `/app` with zero network immediately displays previous advice.

---

## P2 — Full Offline Autonomy & Web Freshness
Completes offline voice and dynamic online search gaps.

1. **Offline Voice Transcription (`faster-whisper`) — `[DEFERRED - DO NOT IMPLEMENT]`**
   - *(Excluded from Phase 3 & Phase 4)* Lazy-load `faster-whisper` (`base`, `int8`, CPU) when `/api/voice` is called offline.
2. **Live Web Search Augmentation (DuckDuckGo `ddgs`)**
   - Triggered **ONLY** when online **AND** best ChromaDB cosine distance `>= 0.40` (e.g., latest mandi updates, new state scheme circular, rare crop issue).
   - Wrapped in `try/except` so DuckDuckGo rate limits or network blips never fail `/api/chat`.
3. **Secondary Soil Profiling (ISRIC SoilGrids)**
   - Enrich `/api/land` with SoilGrids properties (soil pH, clay/sand/silt %, organic carbon, nitrogen) wrapped in a strict **3.0-second timeout** inside `try/except`.
   - Partial degradation: if SoilGrids times out, return Open-Meteo + `soilgrids: null` and `soilgrids_status: "timeout"` cleanly.
4. **Land Context Injection into Chat**
   - Allow `/app` to attach the user's cached GPS land profile summary into `/api/chat` (`geo_context`) so fertilizer/spray questions are tailored to local soil moisture & weather.
