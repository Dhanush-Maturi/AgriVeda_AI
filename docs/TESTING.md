# TESTING.md — Verification Plan & Gates

Per `AGENTS.md` ("Test Before Ticking Progress"), every phase has concrete automated and manual checks that must pass before marking items `[x]` in `docs/PROGRESS.md`.

---

## Global Verification Commands
Run from repo root (`GenAI_AgriVeda/`):
- Backend test suite: `pytest backend/tests -v`
- Frontend build check: `cd frontend; npm run build`
- Landing protection check: `git status landing/` (must show zero modifications)

---

## Phase 1 Checks — Core Knowledge Base, SQLite & FastAPI Scaffold
1. **Protected Landing & App Mount (`pytest` + `curl`):**
   - `GET /` returns `200 OK` containing `"AgriVeda"` from `/landing/index.html`.
   - `GET /style.css` and `GET /assets/hero.jpg` return `200 OK`.
   - `GET /api/health` returns `200 OK` with `chroma_ready: true`, `chroma_documents > 0`, `sqlite_ready: true`.
2. **Cross-Lingual E5 Retrieval (`pytest`):**
   - Assert every document embedding uses `"passage: "` prefix and every query uses `"query: "`.
   - **Telugu → English check:** Query `"వరి ఆకుపై మచ్చలు ఏ మందు వాడాలి"` (paddy leaf spots medicine) retrieves a Paddy disease/blast passage in top-3 results with cosine distance `< 0.45`.
   - **Hindi → English check:** Query `"गेहूं में यूरिया और एनपीके खाद की मात्रा"` (wheat urea & NPK dose) retrieves a Wheat NPK passage in top-3 results.
   - **Scheme check:** Query `"PM-KISAN kist eligibility"` retrieves the PM-KISAN passage as rank #1.
3. **SQLite `0 KB` Repeat Cache (`pytest`):**
   - Insert/store a Q&A response for normalized query `"what is pm kisan"` (`lang="en"`).
   - Repeat query with extra whitespace/casing `"  What is PM Kisan?!  "` returns `cached: true`, `tier_used: "sqlite_cache"`, `data_bytes_external: 0` without invoking Groq/Ollama.

---

## Phase 2 Checks — Waterfall LLM, Vision Diagnosis & Dual-Env Fallback
1. **Online Groq RAG (`pytest` / `curl`):**
   - Mocked & live (when `GROQ_API_KEY` set) check for `POST /api/chat` verifying `tier_used: "groq"` and response language adherence (`en`, `te`, `hi`).
2. **Offline Dual-Environment Switch (`pytest`):**
   - With `force_offline=true` and `ENABLE_OLLAMA=true` (when local Ollama is running `qwen2.5:3b`): returns `tier_used: "ollama"`.
   - With `force_offline=true` and `ENABLE_OLLAMA=false` (or Ollama unreachable): returns `200 OK` with `tier_used: "chromadb_cards"` and non-empty `citations` (no `500` error, no fake LLM output).
   - Verify `chromadb_cards` responses are **NOT** written to `qa_cache`.
3. **Leaf Image Diagnosis (`pytest` + `curl`):**
   - `POST /api/diagnose` with a `< 80 KB` JPEG sets `under_80kb: true`, `image_size_kb < 80`.
   - Payload `> 512 KB` is rejected with `413`.
   - Offline (`force_offline=true`): returns `tier_used: "chromadb_cards"` or `"offline_notice"` without hallucinating a visual diagnosis.

---

## Phase 3 Checks — React PWA, Compressor, Voice & IndexedDB
1. **Vite Build & Base Path:**
   - `npm run build` succeeds cleanly into `/frontend/dist`.
   - Generated `frontend/dist/index.html` references `/app/assets/...`.
   - FastAPI serves `GET /app` and `GET /app/` with `200 OK`.
2. **Workbox Guardrail Inspection:**
   - Inspect generated Service Worker (`frontend/dist/sw.js` or `workbox-*.js`): confirm `/api/` is matched by `NetworkOnly` or excluded from precache/runtime cache, and `navigateFallbackDenylist` includes `/^\/api\//`.
3. **Client `<canvas>` Image Compressor Check:**
   - Upload a large sample photo (`> 1 MB` JPEG/PNG) in `/app`: verify UI displays compressed size `< 80 KB` and Network tab shows multipart upload `< 80 KB`.
4. **Voice & Speech Synthesis:**
   - Record short audio clip via `MediaRecorder` → `POST /api/voice` returns transcript.
   - Click "Listen" button → `window.speechSynthesis` speaks without console errors.
5. **Airplane Mode / DevTools Offline Verification:**
   - Load `/app` once while online (registering SW).
   - Switch browser DevTools Network to **Offline** (or OS Airplane Mode).
   - Reload `/app`: UI shell loads from Service Worker (`200`), Online/Offline badge flips to **Offline**, prior IndexedDB chat history remains visible, and sending a previously asked question returns cached answer (`0 KB`).

---

## Phase 4 Checks — Geospatial Profiler (`/api/land`) & P2 Autonomy
1. **Open-Meteo Primary + SoilGrids 3s Timeout (`pytest`):**
   - Valid `GET /api/land?lat=17.39&lon=78.49` returns `weather` fields + `advisories`.
   - Simulated SoilGrids delay (`> 3.5s` in `pytest` monkeypatch) resolves in `~3.0s` with `200 OK`, `soilgrids: null`, `soilgrids_status: "timeout"`, and intact `weather` payload.
   - Repeat call with same coordinates returns `cached: true` from SQLite `geo_cache`.
2. **DuckDuckGo Distance Gate (`pytest`):**
   - Query with ChromaDB cosine distance `< 0.40`: DuckDuckGo is **NOT** called (`web_search_used: false`).
   - Query with ChromaDB cosine distance `>= 0.40` while online: DuckDuckGo is called (`web_search_used: true` if results returned).
   - Query with cosine distance `>= 0.40` while offline: DuckDuckGo is skipped cleanly.
3. **Lazy-Loaded `faster-whisper` (`pytest`):**
   - Verify `faster-whisper` is NOT imported/loaded at FastAPI app startup.
   - `POST /api/voice` with `force_offline=true` lazy-loads `faster-whisper` (`base`, `int8`) and returns transcript + `tier_used: "faster_whisper"`.

---

## Phase 5 Checks — End-to-End Integration & Smoke Verification
1. Full `pytest backend/tests -v` green (zero failures).
2. `npm run build` green; `GET /` serves untouched `/landing/index.html`, `GET /app/` serves React PWA.
3. Live `curl` smoke tests against running Uvicorn (`127.0.0.1:8000`) for `/api/health`, `/api/chat`, `/api/land`, `/api/diagnose`, `/api/voice`.
4. Confirm `git diff landing/` is completely empty.
