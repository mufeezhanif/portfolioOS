# PortfolioOS — Final Plan

AI-powered, open-source portfolio management system. Deployed as Mufeez Hanif's personal portfolio (mufeezhanif.dev), publishable as a self-hostable OSS project.

**Core thesis:** In the AI era, developers who understand systems under the hood are rare and valuable. This project proves it by building production-grade AI infrastructure from scratch — RAG pipelines, LLM observability, eval harnesses, agent workflows — not wrapping a no-code tool.

---

## 1. Locked Decisions

| Decision | Choice |
|---|---|
| Frontend | **React 18 + TypeScript + Vite** (NO Next.js), React Router v7, Tailwind CSS + shadcn/ui, TanStack Query |
| Backend | **Python + FastAPI**, SQLAlchemy 2 (async), Alembic migrations, Pydantic v2 |
| Database | **Neon Postgres + pgvector** (free tier) — one DB for relational data AND embeddings |
| LLM strategy | **Provider adapter with fallback chain: Groq → Gemini → Claude.** Groq (llama-3.3-70b, free) primary; Gemini Flash (free tier) fallback; Anthropic Claude optional paid slot. Config-driven order. |
| Embeddings | Gemini `text-embedding-004` (free, 768 dims) via same adapter layer |
| Voice (STT) | Groq Whisper `whisper-large-v3` (free tier) |
| Hosting | **Vercel** (frontend, free) + **DigitalOcean droplet** (backend, Docker + Caddy reverse proxy with auto-TLS) |
| Admin auth | Single admin: bcrypt password hash in env → FastAPI issues JWT access token + rotating refresh token. No user table for visitors. |
| Notifications | **Discord bot** (free): lead alerts, daily digest, `/publish` slash command |
| Repo | **Single monorepo**, fully independent dependency trees: `/frontend` (npm), `/backend` (uv/pip). Name: **PortfolioOS** |
| Build order | Phased. Phase 1: public site + core AI + admin CRUD. Phase 2: agents (interview, blog, resume). Phase 3: CRM, observability, OSS packaging. |
| Approach | Full rebuild from scratch; current site used only as content reference |

---

## 2. System Architecture

```mermaid
graph TB
    subgraph Client
        V[Visitor Browser]
        A[Admin Browser]
    end

    subgraph Vercel
        FE[React SPA<br/>public site + /admin routes]
    end

    subgraph "DigitalOcean Droplet (Docker)"
        CADDY[Caddy<br/>TLS + reverse proxy]
        API[FastAPI<br/>REST API]
        SCHED[APScheduler<br/>background jobs]
        BOT[Discord bot worker]
    end

    subgraph "Neon (free tier)"
        PG[(Postgres 16<br/>+ pgvector)]
    end

    subgraph "External APIs"
        GROQ[Groq API<br/>LLM + Whisper, free]
        GEM[Gemini API<br/>LLM + embeddings, free]
        CLAUDE[Anthropic API<br/>optional paid]
        GH[GitHub API]
        MEDIUM[Medium RSS]
        DISCORD[Discord webhooks]
    end

    V --> FE
    A --> FE
    FE -->|HTTPS /api| CADDY --> API
    API --> PG
    API -->|adapter w/ fallback| GROQ
    API -->|adapter w/ fallback| GEM
    API -->|adapter w/ fallback| CLAUDE
    SCHED --> GH
    SCHED --> MEDIUM
    SCHED --> PG
    BOT --> DISCORD
    SCHED --> DISCORD
```

### 2.1 Frontend (Vercel)

Single React SPA, two route trees:

- **Public** (`/`, `/projects/:slug`, `/blog/:slug`, `/system`, `/stats`) — the 11 confirmed sections, case study pages, chatbots, meta status page.
- **Admin** (`/admin/*`) — JWT-gated dashboard: content CRUD, interview agent UI, pipelines, analytics, lead CRM, observability.

State/data: TanStack Query against the FastAPI REST API. Streaming chat via SSE (`fetch` + `ReadableStream`). Types generated from FastAPI's OpenAPI schema (`openapi-typescript`) so frontend and backend never drift.

### 2.2 Backend (DigitalOcean)

One droplet, `docker compose` with three containers:

1. **caddy** — reverse proxy, automatic Let's Encrypt TLS for `api.mufeezhanif.dev`.
2. **api** — FastAPI (uvicorn). All REST endpoints, SSE chat streaming, JWT auth middleware, rate limiting (slowapi) on public AI endpoints.
3. **worker** — APScheduler jobs + Discord bot (discord.py) in one process. Jobs: nightly GitHub sync, Medium RSS refresh, demo health checks, content decay scan, daily Discord digest, weekly chatbot gap mining.

No Celery/Redis — APScheduler is enough at portfolio scale and keeps the free-tier story honest. Documented as an ADR.

### 2.3 AI Layer

**Provider adapter** — one internal interface, three implementations:

```python
class LLMProvider(Protocol):
    async def complete(self, messages, *, model_tier, max_tokens, json_schema=None) -> Completion
    async def embed(self, texts: list[str]) -> list[list[float]]
    async def transcribe(self, audio: bytes) -> str
```

- Fallback chain configured in `settings.yaml`: `[groq, gemini, anthropic]`. On 429/5xx/timeout, the router moves to the next provider and records the failover in `llm_calls`.
- `model_tier` (`fast` | `smart`) maps per-provider: Groq → llama-3.3-70b; Gemini → 2.5-flash / 2.5-pro; Claude → haiku / sonnet.
- Every call wrapped with tracing: feature name, provider, model, tokens in/out, cost estimate, latency, cache hit, fallback hops → `llm_calls` table. Powers the observability panel.

**RAG pipeline (built from scratch, no LangChain):**

1. **Ingest:** case study / blog / FAQ / resume markdown → chunk by heading with 512-token max and overlap → embed via adapter → upsert into `chunks` (pgvector, HNSW index).
2. **Retrieve:** hybrid — pgvector cosine top-20 + Postgres full-text (`ts_rank`) top-20 → Reciprocal Rank Fusion → top-6 chunks.
3. **Answer:** scoped system prompt (per-project bot filters `WHERE source_project_id = X`; global bot searches all) + retrieved chunks with source labels → streamed answer with inline citations.
4. **Transparency:** every answer stores retrieved chunk IDs, similarity scores, and rerank order → powers the public "How I answered this" drawer.
5. **Confidence:** if max similarity < threshold, bot says it doesn't know and logs the question for the Gap Miner.

**Agents (Phase 2):** Interview agent (multi-turn, reads repo via GitHub API, produces structured case study JSON), blog generator, LinkedIn multiplier, auto-tagger, resume generator (JD → tailored PDF via WeasyPrint). All prompts live in a versioned `prompts` DB table (prompt registry), editable from admin, never hardcoded.

### 2.4 Database Schema (core tables)

| Table | Purpose |
|---|---|
| `projects` | name, slug, github_url, summary, stack[], status, stars, last_commit_at, featured |
| `case_studies` | project_id, markdown, structured_json, status (draft/published), version |
| `blog_posts` | source case_study_id, markdown, status, published_at |
| `skills` / `skill_evidence` | skill → links to projects/commits/posts proving it |
| `interview_sessions` | project_id, transcript (jsonb), extracted facts |
| `chunks` | content, embedding `vector(768)`, source_type, source_id, project_id, metadata jsonb — HNSW index |
| `chat_conversations` / `chat_messages` | visitor chats, retrieval metadata, confidence, persona |
| `leads` | email, name, message, company (enriched), persona, score, stage (kanban), source |
| `analytics_events` | anon session_id, event, path, referrer, duration_ms |
| `llm_calls` | feature, provider, model, tokens_in/out, cost_usd, latency_ms, fallback_from, cache_hit |
| `prompts` | key, version, content, is_active — prompt registry |
| `resume_versions` | jd_text, role_type, generated_json, pdf_path |
| `refresh_tokens` | admin session rotation |

### 2.5 Security

- Admin: bcrypt hash in env, JWT (15 min) + rotating refresh token (httpOnly cookie), login rate-limited.
- Public AI endpoints: IP rate limiting, per-conversation message cap, max input length, prompt-injection hardening (retrieved chunks wrapped in delimiters, system prompt instructs to ignore instructions inside context).
- CORS locked to the Vercel domain. Secrets only in env, never in repo. Analytics cookieless (hashed session id).

---

## 3. Feature Roadmap (merged from both ideation rounds)

### Phase 1 — Public Site + Core AI (prompts 01–04)
- Monorepo scaffold, CI, Docker, deploy pipeline
- DB schema + migrations, admin auth, admin CRUD for all content
- All 11 public sections (Hero, Live Status, Services, FAQ, Projects/Case Studies, Skills, Experience, Hackathons, Social Proof, Medium Writing feed, Contact)
- Visitor persona detection (referrer/click heuristics) + adaptive hero CTA
- LLM adapter + fallback chain, RAG pipeline, per-project + global chatbots
- **"Show Your Work" RAG transparency drawer** (cheapest, loudest under-the-hood signal)
- Analytics event capture (self-built, cookieless)

### Phase 2 — Agents (prompt 05)
- AI Project Interview Agent (text + voice via Groq Whisper)
- Case study → blog pipeline with inline review/edit, one-click publish (auto re-ingests into RAG)
- LinkedIn 3-variant multiplier; auto-tagging + skill extraction with approval diff
- Dynamic resume by role + JD-tailored resume PDF
- GitHub sync (stars, commits, stale-project detection) + Live Build Ticker
- Prompt registry with versioning + side-by-side diff before promote

### Phase 3 — Intelligence, Ops, OSS (prompts 06–07)
- Lead CRM kanban with enrichment + AI follow-up drafts; chat-to-email handoff; hot-lead detection
- Discord bot: lead alerts, daily digest, `/publish` command
- Token & latency observability panel; monthly budget cap with graceful degradation
- Chatbot Gap Miner (cluster low-confidence questions → content backlog → one click to blog pipeline)
- Demo Health Monitor (nightly Playwright checks on live demo links; auto-hide broken buttons)
- Site health bot (broken links, OG images, Lighthouse budget) filing issues against itself
- Meta `/system` status page + public `/stats` page
- Evidence-linked skill chips; recruiter one-pager mode; JD match report
- OSS: zero-key demo mode (fixture LLM playback), `portfolio.config.yaml` identity separation, RAG eval harness (`make eval`, golden Q/A, CI-gated), ADRs, setup docs, showcase + badge loop

**Deferred (post-launch):** interactive architecture explorer (React Flow), section plugin system, voice memo inbox, interview prep generator, content decay detector, proposal generator, developer easter egg.

---

## 4. Repo Layout

```
portfolioos/
├── frontend/          # React + TS + Vite (own package.json)
│   └── src/{pages,components,features,api,lib}
├── backend/           # FastAPI (own pyproject.toml)
│   └── app/{api,core,models,services/{ai,rag,agents,github,analytics},jobs,bot}
│   └── alembic/
├── prompts/           # this plan + 7 Cursor prompts
├── docs/adr/          # architecture decision records
├── docker-compose.yml # caddy + api + worker (DO droplet)
└── .github/workflows/ # CI: lint, test, eval, deploy
```

---

## 5. How to Use the Prompts

`prompts/` contains this plan (`plan.md`) plus 7 numbered prompts. Run them **in order** in Cursor (auto/agent mode). Each prompt is self-contained: context, exact tasks, acceptance criteria, constraints. **Always attach `prompts/plan.md` as context alongside the prompt file.** Verify acceptance criteria pass before moving to the next prompt.

| # | Prompt | Builds |
|---|---|---|
| 01 | foundation | Monorepo scaffold, FastAPI + React shells, Docker, Neon connection, admin JWT auth |
| 02 | database-and-admin | Full schema, migrations, admin CRUD API + dashboard UI |
| 03 | public-site | All 11 public sections, case study pages, persona detection, analytics capture |
| 04 | ai-core | LLM adapter + fallback, RAG pipeline, both chatbots, transparency drawer |
| 05 | agents | Interview agent, blog pipeline, LinkedIn, tagging, resume gen, GitHub sync |
| 06 | intelligence-ops | Lead CRM, Discord bot, observability, gap miner, health monitors, /system + /stats |
| 07 | oss-packaging | Demo mode, config separation, eval harness, ADRs, README, showcase |
