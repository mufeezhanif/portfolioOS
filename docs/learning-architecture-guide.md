# PortfolioOS — Architecture & Learning Guide

> **Purpose:** A deep explanation of every architectural decision, technology, API, and feature flow in PortfolioOS — written for someone building this to *understand systems under the hood*, not to ship a template and forget how it works.

**Your thesis:** In the AI era, developers who understand systems under the hood are rare and valuable. This project proves you aren't outsourcing comprehension — by building production-grade AI infrastructure from scratch.

---

## Table of Contents

1. [What You're Actually Building](#1-what-youre-actually-building)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Technology Stack — Every Choice Explained](#3-technology-stack--every-choice-explained)
4. [External APIs & Services](#4-external-apis--services)
5. [The AI Layer (The Heart of the Thesis)](#5-the-ai-layer-the-heart-of-the-thesis)
6. [Database Design — Why These Tables Exist](#6-database-design--why-these-tables-exist)
7. [Security Model](#7-security-model)
8. [Feature Flows (End-to-End)](#8-feature-flows-end-to-end)
9. [Build Phases — Why This Order](#9-build-phases--why-this-order)
10. [Why This Architecture Is Right (And What It Sacrifices)](#10-why-this-architecture-is-right-and-what-it-sacrifices)
11. [What Recruiters & Senior Engineers Will Notice](#11-what-recruiters--senior-engineers-will-notice)
12. [Study Checklist — Know This Before You Ship](#12-study-checklist--know-this-before-you-ship)

---

## 1. What You're Actually Building

PortfolioOS is **not** a portfolio website with AI sprinkled on top. It is a **small but real production system** with:

| Layer | What it does | Why it matters for learning |
|-------|--------------|----------------------------|
| **Content platform** | Admin CRUD, public site, case studies, blog | Classic full-stack patterns |
| **AI infrastructure** | Provider adapter, fallback, tracing, budget caps | How real AI products are built |
| **RAG pipeline** | Ingest → chunk → embed → hybrid retrieve → answer | The #1 skill gap in "AI engineers" |
| **Agent workflows** | Interview → case study → blog → RAG re-ingest | Multi-step LLM orchestration |
| **Observability** | Token/cost/latency per feature, eval harness | What separates demos from production |
| **Ops loop** | Gap miner, health monitors, Discord alerts | Systems that improve themselves |

The portfolio (mufeezhanif.dev) is the **deployment target**. The OSS repo (PortfolioOS) is the **product**. Same codebase, identity separated via `portfolio.config.yaml` + DB content.

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           VISITOR / ADMIN BROWSER                        │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │ HTTPS
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  VERCEL — React SPA (static + client-side routing)                       │
│  • Public routes: /, /projects/:slug, /blog/:slug, /system, /stats      │
│  • Admin routes: /admin/* (JWT in memory + refresh cookie)              │
│  • TanStack Query → REST API | SSE for chat streaming                   │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │ api.mufeezhanif.dev
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  DIGITALOCEAN DROPLET — Docker Compose                                   │
│  ┌─────────┐   ┌──────────────┐   ┌─────────────────────────────────┐ │
│  │ Caddy   │──▶│ FastAPI API  │   │ Worker (APScheduler + Discord)  │ │
│  │ TLS     │   │ REST + SSE   │   │ GitHub sync, RSS, health, digest  │ │
│  └─────────┘   └──────┬───────┘   └─────────────────────────────────┘ │
└───────────────────────┼─────────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┬──────────────┬──────────────┐
        ▼               ▼               ▼              ▼              ▼
   Neon Postgres    Groq API       Gemini API    Anthropic API    GitHub API
   + pgvector       LLM + STT      LLM + embed   (optional)       Medium RSS
```

### The three-runtime split

1. **Frontend (Vercel)** — Serves HTML/JS/CSS globally on a CDN. No server-side rendering. All data comes from your API.
2. **API (FastAPI)** — Handles every request synchronously: auth, CRUD, chat streaming, lead capture.
3. **Worker (background process)** — Handles time-based and long-running tasks without blocking API requests.

**Why split frontend and backend hosts?**
- Vercel is unbeatable for static SPAs (free, fast CDN, zero ops).
- AI workloads need a long-running Python process, SSE streaming, background jobs — poorly suited to serverless cold starts and timeout limits.
- A $6/month DigitalOcean droplet runs API + worker + Caddy with predictable cost.

---

## 3. Technology Stack — Every Choice Explained

### Frontend

| Technology | Role | Why this, not alternatives |
|------------|------|---------------------------|
| **React 18** | UI library | Industry standard; you learn patterns that transfer everywhere |
| **TypeScript (strict)** | Type safety | Catches API contract bugs at compile time; pairs with OpenAPI codegen |
| **Vite** | Build tool | Fast dev server, simple config, outputs static SPA — no framework lock-in |
| **NO Next.js** | Deliberate exclusion | Next.js adds SSR/SSG/RSC complexity you don't need. Your content is API-driven; SEO is handled via `react-helmet-async` + sitemap. **Choosing Vite proves you understand when NOT to use a meta-framework** |
| **React Router v7** | Client routing | Standard SPA routing; public vs admin route trees |
| **Tailwind CSS** | Styling | Utility-first, fast iteration, consistent design tokens |
| **shadcn/ui** | Component library | Copy-paste components (you own the code), accessible, works with Tailwind — not a black-box npm package |
| **TanStack Query** | Server state | Caching, refetching, optimistic updates for admin CRUD — eliminates 80% of `useEffect` boilerplate |
| **TanStack Table** | Admin data grids | Sortable, filterable tables for content management |
| **react-hook-form + zod** | Forms | Validated forms with minimal re-renders |
| **framer-motion** | Animation | Subtle motion; respects `prefers-reduced-motion` |
| **openapi-typescript** | Type bridge | Generates TS types from FastAPI's `/openapi.json` — **single source of truth** |

**Key pattern:** Frontend is a *thin client*. Business logic lives in Python. The SPA fetches, displays, streams — it does not embed AI logic.

---

### Backend

| Technology | Role | Why this, not alternatives |
|------------|------|---------------------------|
| **Python 3.12+** | Language | Best AI/ML ecosystem; FastAPI is the modern standard for APIs |
| **FastAPI** | Web framework | Async-native, automatic OpenAPI docs, Pydantic integration, SSE support |
| **Pydantic v2** | Validation | Request/response schemas, settings from env — runtime + compile-time safety |
| **SQLAlchemy 2 (async)** | ORM | Type-safe queries, async for concurrent DB + API calls |
| **Alembic** | Migrations | Version-controlled schema changes — essential for production |
| **asyncpg** | Postgres driver | Fast async driver for Neon |
| **uv** | Package manager | Modern, fast Python dependency management (replaces pip/poetry pain) |
| **slowapi** | Rate limiting | IP-based limits on auth and public AI endpoints |
| **APScheduler** | Background jobs | Cron-like scheduling without Redis/Celery overhead |
| **discord.py** | Discord bot | Slash commands + embeds for ops notifications |
| **WeasyPrint** | PDF generation | HTML/CSS → PDF for resumes (deterministic layout) |
| **tiktoken** | Token counting | Accurate chunk sizing for RAG (matches model tokenization) |
| **feedparser** | RSS parsing | Medium writing feed ingestion |

**Key pattern:** Backend is the *brain*. All AI calls, RAG logic, auth, rate limits, tracing — here, testable with pytest.

---

### Database & Infrastructure

| Technology | Role | Why this, not alternatives |
|------------|------|---------------------------|
| **Neon Postgres** | Primary database | Free tier, serverless Postgres, branching for snapshots, `pgvector` extension |
| **pgvector** | Vector storage | Embeddings live *in the same DB* as your content — no separate Pinecone/Weaviate to ops |
| **HNSW index** | Approximate nearest neighbor | Fast cosine similarity search on 768-dim vectors |
| **Postgres full-text search** | Keyword retrieval | `ts_rank` for hybrid RAG — catches exact terms vectors miss |
| **Caddy** | Reverse proxy | Auto Let's Encrypt TLS, simple config, handles SSE proxying |
| **Docker Compose** | Container orchestration | Reproducible deploys; api + worker + caddy as services |
| **GitHub Actions** | CI/CD | Lint, test, eval harness on every PR |

---

### Deliberate exclusions (and why they're ADRs)

| Excluded | Why |
|----------|-----|
| **LangChain / LlamaIndex** | You'd learn the framework, not RAG. Building chunk → embed → retrieve → answer yourself forces understanding of every step |
| **Celery + Redis** | Overkill for portfolio scale; adds infra cost and complexity. APScheduler in the worker process is enough |
| **Pinecone / Qdrant / Weaviate** | Separate vector DB = another service to pay for, monitor, sync. pgvector in Postgres is one connection, one backup, hybrid search in SQL |
| **Next.js** | SSR complexity without benefit for API-driven content |
| **Supabase Auth / Clerk** | Single admin user — bcrypt + JWT is 50 lines and zero vendor lock-in |

---

## 4. External APIs & Services

### LLM Providers (via adapter pattern)

```
Request → LLMRouter → [Groq] → fail? → [Gemini] → fail? → [Anthropic] → fail? → AIUnavailableError
                              ↓ each attempt logged to llm_calls
```

| Provider | Models Used | Purpose | Why in the chain |
|----------|-------------|---------|------------------|
| **Groq** | `llama-3.3-70b-versatile` | Primary LLM (fast + smart tier) | Free tier, extremely fast inference (custom LPU hardware) |
| **Groq** | `whisper-large-v3` | Speech-to-text (interview agent) | Free STT, same API key |
| **Google Gemini** | `gemini-2.5-flash` / `gemini-2.5-pro` | Fallback LLM | Free tier, reliable, different infrastructure than Groq |
| **Google Gemini** | `text-embedding-004` (768 dims) | **All embeddings** | Free, good quality; pinned — embeddings do NOT fallback (mixed vector spaces break retrieval) |
| **Anthropic** | `claude-haiku-4-5` / `claude-sonnet-4-5` | Optional paid fallback | Highest quality when free tiers fail; optional key |

**The adapter pattern (`LLMProvider` Protocol):**
```python
class LLMProvider(Protocol):
    async def complete(self, messages, *, model_tier, max_tokens, json_schema=None, stream=False) -> Completion
    async def embed(self, texts: list[str]) -> list[list[float]]
    async def transcribe(self, audio: bytes) -> str
```

Three implementations (Groq, Gemini, Anthropic) + one Mock (tests/demo). The router doesn't care which provider answers — it cares about reliability, cost, and traceability.

**Why fallback chain matters:** Free tiers rate-limit aggressively (429 errors). Production AI systems *must* degrade gracefully. Logging `fallback_from` in `llm_calls` lets you see provider health over time.

---

### Other external APIs

| API | Used for | Auth | Why |
|-----|----------|------|-----|
| **GitHub REST API** | Stars, commits, repo file tree for interview agent | PAT in env | Powers live project stats + code-aware interview questions |
| **Medium RSS** | Writing section on homepage | Public RSS URL | No Medium API needed; hourly fetch + DB cache |
| **Discord API** | Lead alerts, daily digest, `/publish` command | Bot token | Free, instant mobile notifications for a solo operator |
| **SMTP (Brevo/Resend)** | Chat-to-email handoff, lead summaries | API key | Free tier email; abstracted behind small interface |
| **Let's Encrypt (via Caddy)** | TLS certificates | Automatic | Zero-config HTTPS |

---

## 5. The AI Layer (The Heart of the Thesis)

This is what separates PortfolioOS from "I added ChatGPT to my website."

### 5.1 RAG Pipeline (built from scratch)

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   INGEST     │───▶│    CHUNK     │───▶│    EMBED     │───▶│    STORE     │
│ markdown     │    │ by heading   │    │ Gemini 004   │    │ pgvector     │
│ case studies │    │ 512 tokens   │    │ 768 dims     │    │ HNSW index   │
│ blogs, FAQs  │    │ 64 overlap   │    │              │    │ + full-text  │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
       ▲                                                            │
       │         publish/update triggers auto re-ingest              │
       └────────────────────────────────────────────────────────────┘

┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   QUERY      │───▶│   RETRIEVE   │───▶│   GENERATE   │───▶│   TRANSPARENT│
│ user message │    │ hybrid top-6 │    │ stream SSE   │    │ store chunks │
│              │    │ vector + FTS │    │ + citations  │    │ + scores     │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
```

#### Step 1: Ingest
- **Input:** Published case studies, blog posts, FAQs, project summaries, resume data
- **Chunking:** Split by markdown headings (preserves semantic boundaries). Max 512 tokens per chunk with 64-token overlap when a section is too long
- **Why heading-based, not fixed-size?** A fixed 500-token window can split mid-sentence or mid-code-block. Heading boundaries keep "Architecture > Kafka layer" intact as one retrievable unit
- **Idempotency:** Content-hash per chunk. Unchanged chunks skip re-embedding (saves API quota)
- **Storage:** `chunks` table with `vector(768)`, `source_type`, `source_id`, `project_id`, heading path in metadata

#### Step 2: Retrieve (hybrid search)
1. **Vector search:** pgvector cosine similarity → top 20 chunks
2. **Full-text search:** Postgres `ts_rank` on chunk content → top 20 chunks
3. **Reciprocal Rank Fusion (RRF):** Merge both lists with formula `score = Σ 1/(k + rank)` where k=60 → top 6 chunks

**Why hybrid?** Vectors catch semantic similarity ("how did you handle failures?" matches "resilience patterns"). Full-text catches exact terms ("Kafka", "pgvector", error codes). Either alone misses cases the other catches.

**Scope filter:**
- Project chatbot: `WHERE project_id = :id` — only that project's chunks
- Global chatbot: all chunks — site-wide knowledge

#### Step 3: Answer
- System prompt from `prompts` registry (versioned, editable in admin)
- Retrieved chunks wrapped in `<context>` delimiters (prompt-injection hardening)
- Stream tokens via SSE (`token` events → final `meta` event with retrieval metadata)
- Store: conversation, messages, retrieved chunk IDs + scores, confidence level

#### Step 4: Confidence gate
- If best cosine similarity < 0.45 → bot says "I don't know" honestly
- Question logged with `confidence=low` → feeds **Gap Miner** (Phase 3 self-improvement loop)

#### Step 5: Transparency drawer ("Show Your Work")
Every assistant message exposes:
- Which chunks were retrieved (truncated preview)
- Similarity scores and rerank order
- Source document + heading path
- Provider, model, token counts

**This is your loudest signal.** Most portfolios hide AI behind a chat bubble. You show the retrieval pipeline to visitors.

---

### 5.2 Prompt Registry

All AI prompts live in the `prompts` DB table — **never hardcoded in source**.

| Key | Used by |
|-----|---------|
| `chat.global` | Site-wide chatbot system prompt |
| `chat.project` | Per-project chatbot system prompt |
| `blog.generate` | Blog pipeline agent |
| `linkedin.hook` / `linkedin.deep` / `linkedin.story` | LinkedIn multiplier |
| `crm.followup` | Lead follow-up draft generator |
| `eval.judge` | RAG eval harness faithfulness scoring |
| `interview.*` | Interview agent question/structure prompts |

**Versioning:** Edit creates new version; activate/rollback per key; test run against fixture before promote.

**Why?** Prompts are code that non-engineers (future you, collaborators) need to iterate without redeploying. Version history + diff is how production AI teams work.

---

### 5.3 Observability (`llm_calls` table)

Every LLM call records:
- `feature` — which product feature triggered it (`chat.public`, `agent.interview`, `blog.generate`, etc.)
- `provider`, `model` — who answered
- `tokens_in`, `tokens_out`, `cost_usd` — money
- `latency_ms` — speed
- `fallback_from` — did we fail over?
- `cache_hit` — did we skip the call?
- `success`, `error` — did it work?

**Powers:** Admin observability panel, monthly budget cap, graceful degradation at 100% budget, `/stats` public transparency page.

**Why this matters:** "We spent $4.20 on chat this month, p95 latency 1.2s, 3 fallbacks from Groq to Gemini" is a sentence most "AI engineers" cannot say about their projects.

---

### 5.4 Eval Harness (Prompt 07)

```
Golden YAML cases → run retrieval → score hit rate (source in top-6?)
                 → run answer     → LLM-as-judge faithfulness (facts present? hallucinations?)
                 → exit non-zero if below thresholds (retrieval ≥ 0.8, faithfulness ≥ 0.85)
```

**Why?** RAG quality regresses silently when you change chunking, embeddings, or prompts. CI-gated evals are how you know you didn't break retrieval before deploy.

---

## 6. Database Design — Why These Tables Exist

Think of tables in **domains**:

### Content domain
| Table | Why it exists |
|-------|---------------|
| `projects` | Core entity — everything links here |
| `case_studies` | Long-form technical narrative per project |
| `blog_posts` | Derived content from case studies |
| `skills` + `skill_evidence` | **Evidence-linked skills** — a skill chip only renders if proof exists |
| `experiences`, `achievements` | Resume/timeline data |
| `faqs`, `services` | Homepage sections |
| `site_settings` | Single-row config: hero copy, social links, Calendly, etc. |

### AI / RAG domain
| Table | Why it exists |
|-------|---------------|
| `chunks` | The retrieval index — content + embedding + source metadata |
| `chat_conversations` + `chat_messages` | Visitor chat history + retrieval metadata per message |
| `prompts` | Versioned prompt registry |
| `llm_calls` | Observability / cost tracking |
| `interview_sessions` | Multi-turn agent state + extracted facts |

### Business / ops domain
| Table | Why it exists |
|-------|---------------|
| `leads` | CRM pipeline (kanban stages) |
| `analytics_events` | Cookieless visitor behavior |
| `resume_versions` | JD-tailored resume history |
| `refresh_tokens` | Admin session security (rotation + family revocation) |

**Design principle:** Schema designed once in Prompt 02 for all three phases. You migrate rarely; features wire into existing tables.

---

## 7. Security Model

### Admin auth flow
```
POST /api/auth/login {password}
  → verify bcrypt hash from env (not DB — no user table attack surface)
  → return JWT access token (15 min, in response body)
  → set refresh token (httpOnly, Secure, SameSite=Strict cookie)
  → store refresh token family in DB

POST /api/auth/refresh
  → rotate refresh token (old invalidated)
  → reuse of rotated token → revoke ENTIRE family (detects token theft)

Protected routes: require_admin dependency checks JWT
```

**Why rotating refresh tokens?** If a refresh token is stolen, rotation limits the window. Family revocation catches reuse attacks.

### Public AI hardening
| Threat | Mitigation |
|--------|------------|
| Prompt injection via ingested content | Chunks in `<context>` delimiters; system prompt refuses instructions inside context |
| Prompt injection via user message | 1,000 char cap, 20 messages/conversation cap |
| Abuse / cost explosion | 10 msg/min/IP, 50/day/IP; monthly budget cap with graceful degradation |
| Brute force login | 5 attempts/min/IP on login |
| CORS abuse | Locked to Vercel domain only |
| Analytics privacy | Cookieless; session ID hashed server-side with salt |

---

## 8. Feature Flows (End-to-End)

### Flow 1: Visitor asks the project chatbot

```
1. Visitor on /projects/sensor-pipeline opens chat widget
2. Frontend: POST /api/public/chat {scope: "project", project_id: X, message: "..."}
3. Backend:
   a. Rate limit check (IP)
   b. Load system prompt from prompts WHERE key='chat.project' AND is_active
   c. Embed user message (Gemini text-embedding-004)
   d. Hybrid retrieve: vector top-20 + FTS top-20 → RRF → top-6 WHERE project_id=X
   e. Confidence check: max similarity < 0.45? → honest "don't know" + log low-confidence
   f. Build messages: system + <context>chunks</context> + user message
   g. LLMRouter.complete(stream=True) → Groq → (fallback if needed)
   h. Stream SSE tokens to client
   i. Final meta event: chunk IDs, scores, provider, tokens
   j. Persist conversation + message + retrieval metadata
   k. Log llm_calls row
4. Frontend: render streamed markdown; "How I answered this" drawer shows chunks/scores
```

---

### Flow 2: Content factory (interview → publish → chatbot knows)

```
1. Admin picks project in /admin → "Start Interview"
2. GitHub sync has cached repo bundle (README, tree, key files, commits)
3. Interview agent (smart tier LLM):
   - Reads repo context
   - Asks targeted question referencing actual code ("I see Kafka in pipeline/consumer.py...")
   - Mufeez answers via text OR voice (MediaRecorder → Groq Whisper → transcript)
   - Repeats 6-10 turns
   - Produces structured_json + case study markdown draft
4. Admin reviews draft → publishes case study
5. Auto-trigger: ingest pipeline chunks + embeds → chunks table
6. Admin: "Generate blog" → blog agent → review/edit → publish
7. Auto-trigger: blog re-ingested into RAG
8. Public: project chatbot now answers questions about the new content
9. LinkedIn variants generated; skill diff proposed → admin approves → public skill chips update
```

**This loop is the product story:** Your code → conversation → content → knowledge base → visitor answers. No manual copy-paste between systems.

---

### Flow 3: Lead capture → CRM → Discord

```
1. Visitor submits contact form OR chat handoff (3+ messages / pricing keywords)
2. POST /api/public/leads → rate limit + honeypot check
3. Backend enriches: email domain → company scrape + agent summary
4. Lead created: stage=New, persona from session, linked conversation
5. Worker/Discord: embed alert with AI-drafted follow-up
6. Admin: kanban board, drag stages, copy AI follow-up
7. Hot lead detection: resume click + Calendly click → flagged → instant Discord alert
8. Daily digest: visitors, leads by stage, stale leads, LLM spend
```

---

### Flow 4: Self-improvement (Gap Miner)

```
1. Chatbot logs low-confidence questions (similarity < threshold)
2. Weekly job: embed questions → greedy cosine clustering
3. Admin "Content Gaps" view: "12 visitors asked about Kafka rebalancing"
4. Actions:
   a. Draft FAQ → approve → auto-ingest → chatbot can now answer
   b. Send to blog pipeline → publish → RAG updated
5. Resolved clusters tracked — closed loop
```

**Why this is best:** The system learns from its own failures without you guessing what content to write.

---

### Flow 5: Ops & degradation

```
Monthly budget at 80% → Discord warning
Monthly budget at 100% → public chat returns cached answers or "budget reached"
                                                      admin agents need override flag
Demo URL fails nightly check → demo_healthy=false → "Live Demo" button hidden on site
Site health crawl → broken links / missing OG → daily digest
/system page → live chunk count, p95 latency, uptime, deploy SHA
/stats page → public transparency (visitors, LLM cost, no PII)
```

---

## 9. Build Phases — Why This Order

The 7 prompts are sequenced so each layer has a foundation before the next builds on it.

| Prompt | Phase | Builds | Why this order |
|--------|-------|--------|----------------|
| **01** | Foundation | Monorepo, shells, Docker, auth | Nothing works without project skeleton + secure admin |
| **02** | Data | Full schema, admin CRUD | Schema once; all later features need tables |
| **03** | Public face | 11 sections, analytics, persona | Site is usable before AI — proves content layer |
| **04** | AI core | Adapter, RAG, chatbots, transparency | **The thesis** — requires content (02) + public UI (03) |
| **05** | Agents | Interview, blog, resume, GitHub | Agents produce content that feeds RAG (04) |
| **06** | Ops | CRM, Discord, observability, gap miner | Needs leads (03), chat logs (04), content (05) |
| **07** | OSS | Demo mode, evals, ADRs, docs | Package what you built; evals need full RAG |

**Rule:** Never skip acceptance criteria. Each prompt's checklist is your proof the layer works before you stack more complexity.

---

## 10. Why This Architecture Is Right (And What It Sacrifices)

### Why it's right for your goals

| Goal | How architecture serves it |
|------|---------------------------|
| **Learn systems under the hood** | No LangChain, no managed vector DB, no auth SaaS — you implement every layer |
| **Prove production thinking** | Fallback chains, tracing, budget caps, eval harness, refresh token rotation |
| **Ship on free tier** | Groq + Gemini + Neon + Vercel + DO $6 + Discord free |
| **Stand out to recruiters** | Transparency drawer, `/system` page, evidence-linked skills, eval CI badge |
| **Publish as OSS** | Config separation, demo mode, setup wizard, ADRs |
| **Actually use as your portfolio** | Full CRM, lead alerts, content factory — not a static site |

### Honest tradeoffs (what you're NOT optimizing for)

| Sacrifice | Acceptable because |
|-----------|-------------------|
| No horizontal scaling | Portfolio traffic is low; one droplet handles thousands of visitors/day |
| No real-time collaboration | Single admin user |
| No multi-tenant SaaS | OSS users self-host their own instance |
| Embedding provider pinned to Gemini | Mixed vector spaces break retrieval; one provider is correct |
| APScheduler not distributed | One worker process; job duplication only matters if you run multiple workers (you won't) |
| Client-side SEO only | Sufficient for personal portfolio; prerender can be added later if needed |
| Heuristic persona detection | Good enough for CTA adaptation; not ML-based classification |

---

## 11. What Recruiters & Senior Engineers Will Notice

When someone technical visits your site, these elements signal depth:

1. **"How I answered this" drawer** — Shows you understand RAG isn't magic; retrieval is inspectable
2. **`/system` meta page** — "This site is a system" with live metrics
3. **`/stats` transparency** — Public infra + LLM cost disclosure
4. **Evidence-linked skill chips** — Skills backed by commits/projects, not buzzwords
5. **Eval harness in CI** — README badge "evals passing"
6. **ADRs in repo** — `docs/adr/001-pgvector-over-dedicated-vector-db.md` etc.
7. **No LangChain** — Code in `app/services/rag/` you can walk through in an interview
8. **Prompt registry** — Versioned prompts in DB, not string literals in code
9. **Graceful degradation** — Budget cap behavior documented and testable
10. **OSS demo mode** — `docker compose --profile demo up` with zero API keys

---

## 12. Study Checklist — Know This Before You Ship

Use this as a self-interview. If you can explain each item without looking at code, you've earned the thesis.

### Architecture
- [ ] Why is the frontend on Vercel and the backend on DigitalOcean?
- [ ] What are the three Docker containers and what does each do?
- [ ] Why APScheduler instead of Celery?
- [ ] Why pgvector instead of Pinecone?

### Auth & Security
- [ ] Walk through login → access token → refresh → rotation → family revocation
- [ ] Why bcrypt hash in env instead of a users table?
- [ ] How does prompt-injection hardening work for RAG?

### RAG
- [ ] Draw the ingest → chunk → embed → store pipeline from memory
- [ ] Why chunk by heading instead of fixed token windows?
- [ ] Explain hybrid search and why RRF merges vector + full-text results
- [ ] Why don't embeddings fallback across providers?
- [ ] What happens when confidence is below threshold?

### AI Infrastructure
- [ ] What is the `LLMProvider` Protocol and why use it?
- [ ] When does fallback trigger? What gets logged?
- [ ] What does every `llm_calls` row capture and why?
- [ ] How does monthly budget degradation work?

### Feature flows
- [ ] Trace a visitor question from browser click to SSE stream to DB persistence
- [ ] Trace interview → case study → blog → RAG re-ingest → chatbot answer
- [ ] Trace contact form → enrichment → Discord alert → kanban
- [ ] Trace low-confidence question → Gap Miner cluster → FAQ → chatbot fix

### OSS
- [ ] What is demo mode and how does mock provider work?
- [ ] What does the eval harness measure? What are the thresholds?
- [ ] What belongs in `portfolio.config.yaml` vs the database?

---

## Quick Reference: Prompt → Capability Map

```
01 Foundation     ████░░░░░░  Auth, Docker, CI, API shell
02 Database       ██████░░░░  Schema, admin CRUD, type codegen
03 Public Site    ████████░░  11 sections, analytics, persona
04 AI Core        ██████████  RAG, chatbots, transparency ← THESIS
05 Agents         ██████████  Content factory, GitHub, resume
06 Intelligence   ██████████  CRM, Discord, observability, gap miner
07 OSS            ██████████  Demo, evals, ADRs, docs
```

---

*This guide complements `final_plan.md` and the numbered prompts in `prompts/`. Read the plan for *what* to build; read this guide for *why* every piece exists.*
