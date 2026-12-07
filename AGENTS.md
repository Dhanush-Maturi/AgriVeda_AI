# AGENTS.md — AgriVeda Engineering Rules & Guardrails

This file is the global engineering contract for all AI agents and contributors working on **AgriVeda** (an offline-first, multilingual, geospatial GenAI agricultural advisory system for Indian farmers).

---

## 1. Protected Directory Rule (`/landing/`)
- **`/landing/` is strictly read-only.** It contains the completed, custom-built HTML/CSS/JS landing page (`index.html`, `style.css`, `script.js`, `assets/*`).
- **NEVER** edit, rename, move, format, minify, or overwrite any file inside `/landing/`.
- FastAPI must mount and serve `/landing` at `/` (with `index.html` at `GET /`) and must serve the compiled React PWA (`/frontend/dist`) at `/app` (with SPA fallback for `/app/*` routes).

---

## 2. Single Source of Truth
Before writing or modifying application code in Phases 1–5, consult:
- `docs/ARCHITECTURE.md` — 4-tier waterfall routing, ChromaDB/SQLite schemas, dual-environment (`ENABLE_OLLAMA`) design.
- `docs/FEATURES.md` — P0 / P1 / P2 scope boundaries.
- `docs/API_CONTRACTS.md` — Exact JSON/multipart schemas for `/api/chat`, `/api/diagnose`, `/api/voice`, `/api/land`.
- `docs/TESTING.md` — Required automated and manual verification gates.
- `docs/PROGRESS.md` — Phase 1–5 checklist.

If a contract or schema must change during implementation, update the corresponding `docs/*.md` file in the same change.

---

## 3. Hardware, Memory (8 GB RAM) & Timeout Guardrails
AgriVeda targets resource-constrained laptops (8 GB RAM, CPU-only) as well as cloud deployments:
1. **CPU Embedding Singleton:** Load `intfloat/multilingual-e5-small` once as a backend singleton on CPU (`device="cpu"`).
   - **Mandatory E5 prefixes:** Always prefix indexed documents with `"passage: "` and user queries with `"query: "`. Never embed raw unprefixed strings.
2. **Lazy-Load Heavy Offline Models:**
   - `faster-whisper` (`base` model, `compute_type="int8"`, CPU) MUST be **lazy-loaded** on first offline voice request (and guarded by a lock) — never loaded eagerly at FastAPI startup.
   - Respect `ENABLE_OLLAMA` (`true` / `false`): never attempt to load or ping Ollama when `ENABLE_OLLAMA=false`.
3. **Strict External Network Timeouts:**
   - **ISRIC SoilGrids:** Wrapped in a strict **3.0-second** timeout inside `try/except`. If SoilGrids times out, returns non-200, or errors, return `soilgrids: null` / degraded status and continue serving Open-Meteo data without failing `/api/land`.
   - **Open-Meteo Agriculture API:** Bounded timeout (e.g., `5.0s`), falling back to SQLite `geo_cache` or graceful offline error payload.
   - **Groq / Gemini APIs:** Bounded timeout (`<= 15.0s` for LLM/vision) inside `try/except`; on timeout, network failure, or missing API key, fall through cleanly to the next waterfall tier.
   - **DuckDuckGo (`ddgs`):** Wrapped in `try/except` with bounded timeout (`<= 5.0s`), triggered **ONLY** when online **AND** ChromaDB cosine distance `>= 0.40`.
4. **Payload Budget (<80 KB):**
   - Client-side `<canvas>` compression MUST shrink uploaded leaf photos to `< 80 KB` JPEG before sending to `/api/diagnose` (and backend validates image size/format).
   - SQLite exact/normalized Q&A cache hits return in `0 KB` external bandwidth.

---

## 4. "No Silent Mocking" Rule
- **Production code (`backend/`, `frontend/`):**
  - Never silently return fake/hardcoded advisory answers, fake weather numbers, or fake diagnoses pretending to come from an LLM, ChromaDB, Open-Meteo, or SoilGrids.
  - When a service is unavailable (e.g., offline + `ENABLE_OLLAMA=false`, missing API key, SoilGrids timeout), degrade explicitly using the documented fallback tier (e.g., raw ChromaDB verified ICAR cards, `tier_used: "chromadb_cards"`, `source: "offline_cards"`, `soilgrids_status: "unavailable"`) and surface honest metadata in the API response.
- **Tests (`tests/`):**
  - Unit tests may mock external HTTP clients (`Groq`, `Gemini`, `Open-Meteo`, `SoilGrids`, `ddgs`) **only** when explicitly isolated in `pytest` fixtures with clear test names (e.g., `test_chat_waterfall_fallback_when_groq_offline`).
  - Integration / smoke verification in `docs/TESTING.md` MUST verify real ChromaDB retrieval, real SQLite persistence, and real cross-lingual embeddings (`intfloat/multilingual-e5-small`) without mocking the vector store or embedder.

---

## 5. "Test Before Ticking Progress" Rule
- **NEVER** check off `[x]` in `docs/PROGRESS.md` based on reading code or assuming it works.
- Every task item in `docs/PROGRESS.md` may be marked `[x]` **only after** executing the corresponding `pytest`, `curl`, build, or manual Airplane Mode check defined in `docs/TESTING.md` and observing it pass cleanly.
- If a test is skipped or only partially verified (e.g., missing optional API key), record the exact status/note rather than marking full verification complete.

---

## 6. PWA & Workbox Caching Guardrail
- `frontend/vite.config.js` MUST set `base: '/app/'`.
- Workbox service worker configuration MUST cache static UI assets (`html`, `js`, `css`, `svg`, `png`, `woff2`, manifest) **ONLY**.
- **`/api/*` MUST be strictly excluded from Service Worker caching** (`NetworkOnly` or `navigateFallbackDenylist` + runtime exclusion) so live API requests, offline detection, and SQLite/IndexedDB state are never poisoned by stale SW HTTP responses.
- User chat history and cached farm profiles on the client live in **IndexedDB** (not Workbox HTTP cache).

---

## 7. Code Quality & Conventions
- **Backend (`/backend`):** Python 3.10+, FastAPI, Pydantic v2 schemas matching `docs/API_CONTRACTS.md`, clear separation between `routers/`, `services/`, `db/`, and `core/config.py`.
- **Frontend (`/frontend`):** React + Vite + Tailwind CSS, matching AgriVeda's Sunlight (`#F7F5EB` / `#183F2B` / `#047857`) & Dark Emerald (`#0E2217` / `#163323` / `#10B981`) aesthetic, supporting `EN`, `తెలుగు` (`te`), and `हिन्दी` (`hi`).
- **Environment Secrets:** Never hardcode or commit `.env` or API keys (`GROQ_API_KEY`, `GEMINI_API_KEY`). Provide `.env.example` only.
