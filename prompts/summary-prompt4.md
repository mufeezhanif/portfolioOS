# Summary — Prompt 04: AI Core

**Thesis:** No LangChain. You built chunk → embed → hybrid retrieve → answer yourself, with provider fallback and full tracing — the skill gap most "AI engineers" lack.

## Built

### Provider adapter (`app/services/ai/`)
- **Groq** (llama-3.3-70b, Whisper STT), **Gemini** (flash/pro + text-embedding-004), **Anthropic** (haiku/sonnet), **Mock** (fixtures for tests/demo)
- `LLMRouter` — configurable fallback chain; records `fallback_from`
- Tracing → `llm_calls` table with cost estimates
- Embeddings pinned to Gemini (768 dims); no cross-provider fallback

### RAG pipeline (`app/services/rag/`)
- **Chunker:** markdown heading splits, 512-token max, 64-token overlap, content-hash idempotency
- **Ingest:** upsert chunks, skip unchanged hashes, delete stale
- **Retrieve:** pgvector cosine top-20 + Postgres FTS top-20 → **RRF (k=60)** → top-6
- Low-confidence threshold 0.45

### Chat
- `POST /api/public/chat` — SSE streaming, prompt registry (`chat.global`, `chat.project`)
- Injection hardening: `<context>` delimiters, message caps
- Persists `chat_conversations` + `chat_messages` with retrieval metadata

### Frontend
- `ChatWidget` — floating chat, streaming, **"How I answered this" transparency drawer**
- Admin: `POST /api/admin/rag/reindex`

### Tests/fixtures
- `backend/fixtures/completions.json` for mock provider
- Unit-testable chunker and RRF in `retrieve.py`

## Key files
- `backend/app/services/ai/router.py`
- `backend/app/services/rag/{chunker,ingest,retrieve}.py`
- `backend/app/api/public/chat.py`
- `frontend/src/features/public/ChatWidget.tsx`
