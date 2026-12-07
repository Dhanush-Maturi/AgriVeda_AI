# AgriVeda 6-Stage Pipeline Specification & Strict Contracts

This specification defines the upgraded AgriVeda multi-stage pipeline and strict structured-output contracts (`RouteDecision` and `AgriResponse`) shared across Groq, Gemini, local Ollama, and the React PWA.

---

## End-to-End 6-Stage Pipeline

```
Stage 0: Input & Cache Gate (Query / Image / GPS + SQLite qa_cache 0 KB lookup)
   │  (cache miss)
   ▼
Stage 1: Groq Intent Router ──▶ RouteDecision (strict JSON)
   │  Gatekeeps tools so ONLY required retrievers/APIs execute
   ▼
Stage 2: Filtered Context Gathering (conditional on RouteDecision flags)
   ├── use_rag=true        ──▶ ChromaDB (top 8) ──▶ FlashRank ms-marco-MultiBERT-L-12 (top 3)
   ├── use_satellite=true  ──▶ Satellite/Geo API ──▶ lightweight ML (crop_model.pkl 1-line summary)
   └── use_web_search=true ──▶ DuckDuckGo (ddgs, top 3 snippets, bounded timeout)
   │
   ▼
Stage 3: Final Generator ──▶ AgriResponse (strict JSON)
   ├── Images or regional languages (te/hi) ──▶ Gemini API (response_schema=AgriResponse)
   └── Fast English text                    ──▶ Groq API (strict: true JSON Schema)
   │  (on timeout / 429 / network error)
   ▼
Stage 4: Offline Fallback ──▶ AgriResponse (same strict schema)
   └── Local Ollama via try/except (or verified offline ICAR cards if disabled/down)
   │
   ▼
Stage 5: React (Vite PWA)
   └── Renders AgriResponse as structured UI cards (direct_answer, action_steps, key_metrics, warning, source_used)
```

---

## Stage Specifications

### Stage 0 — Input Normalization & Cache Gate
- Accepts user query, optional compressed `< 80 KB` leaf JPEG, optional GPS `(lat, lon)`, and language preference.
- Checks local SQLite `qa_cache` first; cache hits return immediately at `0 KB` external bandwidth.

### Stage 1 — Groq Intent Router (`RouteDecision`)
- Lightweight, deterministic classification call constrained to the `RouteDecision` schema (`extra="forbid"`).
- Outputs:
  - `intent`: `"crop_advice" | "disease" | "market_price" | "weather_geo" | "general"`
  - `language`: ISO 639-1 code (e.g., `"en"`, `"te"`, `"hi"`)
  - `english_query`: Concise English translation/keywords of the user query for vector RAG and web search
  - `use_rag`: `bool` — enable ChromaDB + FlashRank retrieval
  - `use_satellite`: `bool` — enable Satellite/Geo API + `crop_model.pkl` inference
  - `use_web_search`: `bool` — enable DuckDuckGo live web search
- **Gatekeeping rule:** Downstream tools in Stage 2 execute **only** when their corresponding `RouteDecision` boolean flag is `true`.

### Stage 2 — Filtered Context
- **Vector RAG + Multilingual Reranking (`use_rag=true`):**
  - Retrieve top `8` passages from ChromaDB (`agri_knowledge`, CPU `intfloat/multilingual-e5-small` with `"query: "` prefix) using `RouteDecision.english_query`.
  - Rerank candidates with multilingual FlashRank (`ms-marco-MultiBERT-L-12`) against `RouteDecision.english_query` from **top 8 → top 3** highest-relevance passages.
- **Satellite + Lightweight ML (`use_satellite=true`):**
  - Fetch compact satellite/agro-telemetry summary for the farm coordinates and pass features through lightweight ML (`crop_model.pkl`) to produce a **1-line summary** (no raw GeoJSON or verbose arrays injected into prompts).
- **Live Web Search (`use_web_search=true`):**
  - Run DuckDuckGo (`ddgs`) search inside `try/except` with bounded timeout only when flagged by `RouteDecision` (e.g., `market_price` or out-of-corpus queries).

### Stage 3 — Final Generator (`AgriResponse`)
- Synthesizes filtered Stage 2 context into the strict `AgriResponse` schema (`extra="forbid"`):
  - **Gemini API (`response_schema=AgriResponse`):** Used for leaf image diagnosis and regional language generation (`te`, `hi`, etc.).
  - **Groq API (`strict: true` JSON Schema):** Used for low-latency text generation.
- Response fields:
  - `direct_answer`: Max 2 concise sentences directly answering the query.
  - `action_steps`: Max 3 short, actionable steps under 15 words each.
  - `key_metrics`: Optional `dict[str, str]` containing exact numbers/units only (e.g., dosage, price, NDVI).
  - `warning`: Optional 1-sentence critical caution.
  - `source_used`: Pipeline sources used (e.g., `"Satellite + ML + Gemini"` or `"Offline Ollama"`).

### Stage 4 — Offline Fallback
- Triggered inside `try/except` whenever Stage 3 encounters a timeout, HTTP `429` rate limit, missing API key, or network failure.
- Invokes local Ollama (`qwen2.5:3b`) when enabled and reachable, returning the **exact same `AgriResponse` schema** (with `source_used="Offline Ollama"`).
- When `ENABLE_OLLAMA=false` or Ollama is unreachable, maps verified Stage 2 ChromaDB cards honestly into `AgriResponse` without fabricating LLM prose.

### Stage 5 — React (Vite PWA) Card Renderer
- Consumes `AgriResponse` and renders structured mobile-first UI cards:
  - Headline summary (`direct_answer`)
  - Numbered checklist (`action_steps`)
  - Highlighted metric chips (`key_metrics`)
  - Amber/clay caution banner (`warning`, when present)
  - Provenance badge (`source_used`) and browser `window.speechSynthesis` "Listen" playback.

---

## Non-Goals
- **No LLM fine-tuning:** All domain accuracy comes from curated ICAR/Govt RAG, FlashRank reranking, `crop_model.pkl` ML summaries, and strict schemas.
- **No raw GeoJSON in prompts:** Geospatial/satellite responses must be distilled into a 1-line ML/telemetry summary before entering LLM context.
- **No unrequested tool calls:** Stage 2 tools must never fire unless explicitly enabled by Stage 1 `RouteDecision` flags (or explicit user endpoint invocation such as `/api/land` / `/api/diagnose`).
