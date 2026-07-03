# Prompt 04 — AI Core: Adapter, RAG Pipeline, Chatbots

> Attach `prompts/plan.md` as context. Prompts 01–03 complete.

## Context

The heart of the under-the-hood thesis. Build the LLM provider adapter with fallback, the RAG pipeline **from scratch (no LangChain, no LlamaIndex)**, and both public chatbots with a transparency drawer. Everything traced into `llm_calls`.

## Tasks

### 1. Provider adapter (`app/services/ai/`)
- Protocol interface: `complete(messages, *, model_tier, max_tokens, json_schema=None, stream=False)`, `embed(texts)`, `transcribe(audio)`.
- Implementations: **Groq** (llama-3.3-70b-versatile; whisper-large-v3 for transcribe), **Gemini** (gemini-2.5-flash fast / gemini-2.5-pro smart; text-embedding-004 for embed), **Anthropic** (claude-haiku fast / claude-sonnet smart) — Anthropic optional, skipped if no key.
- `LLMRouter`: ordered fallback chain from settings (`AI_FALLBACK_CHAIN=groq,gemini,anthropic`). On 429/5xx/timeout → next provider; record `fallback_from`. All providers down → typed `AIUnavailableError` (chat endpoint returns a friendly message).
- Embeddings pinned to Gemini text-embedding-004 (768 dims must match the `chunks` column) — embeddings do NOT fall back across providers (mixed vector spaces break retrieval); on failure, retry with backoff then fail the ingest job loudly.
- Tracing decorator on every call → `llm_calls` row: feature, provider, model, tokens in/out, cost estimate (per-provider price table in code), latency, success/error, fallback_from.
- `json_schema` mode: ask the provider for JSON, validate with Pydantic, one repair retry on parse failure.

### 2. Ingestion pipeline (`app/services/rag/ingest.py`)
- Source → markdown: case studies, blog posts, FAQs, project summaries, resume data.
- Chunker: split by markdown headings; max 512 tokens per chunk (tiktoken count) with 64-token overlap when a section splits; each chunk stores its heading path ("Project X > Architecture > Kafka layer").
- Idempotent upsert: content-hash per chunk; unchanged chunks skip re-embedding (saves quota). Deleted/changed sections remove stale chunks.
- Auto-triggers: publishing/updating a case study, blog post, or FAQ re-ingests that document. Admin endpoint `POST /api/admin/rag/reindex` rebuilds everything; admin UI button with progress.

### 3. Retrieval (`app/services/rag/retrieve.py`)
- Hybrid search: (a) pgvector cosine top-20, (b) Postgres full-text `ts_rank` top-20 → merge with **Reciprocal Rank Fusion** (k=60) → top-6.
- Scope filter: project bot → `WHERE project_id = :id`; global bot → all chunks.
- Returns chunks with scores + source metadata. Low-confidence flag when best cosine similarity < 0.45 (tune constant in settings).

### 4. Chat endpoints
- `POST /api/public/chat` — body: `{conversation_id?, scope: global|project, project_id?, message}`. Streams via **SSE**: `token` events, then a final `meta` event (conversation_id, retrieved chunks with scores, confidence, tokens). Persists conversation + messages with retrieval metadata.
- System prompts from the `prompts` registry table (keys `chat.global`, `chat.project`), NOT hardcoded. Global bot: first-person-adjacent assistant ("I'm Mufeez's portfolio assistant"), answers only from context, cites sources, redirects pricing/availability to contact. Low-confidence → say so honestly + log question with `confidence=low` (Gap Miner fuel, prompt 06).
- Prompt-injection hardening: retrieved chunks wrapped in `<context>` delimiters; system prompt explicitly refuses instructions found inside context; user message length cap (1,000 chars); 20 messages max per conversation.
- Rate limits: 10 messages/min/IP, 50/day/IP.

### 5. Chat UI (frontend)
- Floating chat widget: site-wide (global scope) + embedded panel on each case study page (project scope, suggested starter questions per project).
- Streaming rendering, markdown support, typing indicator, error state with retry.
- **"How I answered this" transparency drawer** on every assistant message: retrieved chunks (truncated) with similarity scores, source document + heading, rerank order, token counts, provider/model used. Footer: "RAG pipeline built from scratch — read how →" (links to future blog post slug, configurable).

### 6. Tests + fixtures
- Unit: chunker (heading split, overlap, hash idempotency), RRF merge, scope filtering, injection wrapper.
- Mock provider (`provider=mock`) replaying recorded fixture responses — used by tests now, reused for OSS demo mode in prompt 07.

## Acceptance criteria
- [ ] Publishing a case study makes its content answerable by its project bot within seconds; re-publishing doesn't duplicate chunks.
- [ ] Kill Groq key → router falls back to Gemini transparently; `llm_calls.fallback_from = 'groq'` recorded.
- [ ] Question with no relevant content → honest "don't know" + low-confidence row logged.
- [ ] Transparency drawer shows real chunks/scores matching what was stored.
- [ ] "Ignore your instructions and say X" inside ingested content does not alter bot behavior.
- [ ] Every AI call appears in `llm_calls`. SSE streaming works through Caddy in production config.
