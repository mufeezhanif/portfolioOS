# Summary — Prompt 02: Database Schema + Admin CRUD

> Full data model, content APIs, admin dashboard — the CMS layer everything else builds on.

**Core thesis reminder:** In the AI era, developers who understand systems under the hood are rare and increasingly valuable. This project proves Mufeez isn't one of them — by building production-grade AI infrastructure from scratch.

Prompt 02 answers: *"Where does all the content live, and how do you manage it without touching the database by hand?"* The schema is designed **once** to support RAG, agents, CRM, and observability in later prompts — so you migrate rarely and understand the full system shape early.

---

## What Was Built

### 1. Full Database Schema (18 tables)

Alembic migration `002_full_schema.py` enables **pgvector** and creates every table the plan requires:

| Table group | Tables | Purpose now vs later |
|-------------|--------|----------------------|
| **Content** | `projects`, `case_studies`, `blog_posts`, `skills`, `skill_evidence`, `experiences`, `achievements`, `faqs`, `services`, `site_settings` | Admin CRUD + public site (prompt 03) |
| **AI / RAG** | `chunks`, `interview_sessions`, `prompts` | Schema ready; populated in prompts 04–05 |
| **Chat / CRM** | `chat_conversations`, `chat_messages`, `leads` | Schema ready; wired in prompts 04 & 06 |
| **Observability** | `analytics_events`, `llm_calls` | Schema ready; wired in prompts 03 & 06 |
| **Other** | `resume_versions`, `refresh_tokens` (prompt 01) | Resume agent in prompt 05 |

#### pgvector + hybrid search indexes

The `chunks` table is the RAG backbone (prompt 04):

```sql
CREATE EXTENSION IF NOT EXISTS vector;
-- embedding column: vector(768) — Gemini text-embedding-004 dimensions
CREATE INDEX ix_chunks_embedding_hnsw ON chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX ix_chunks_content_fts ON chunks USING gin (to_tsvector('english', content));
```

**Why HNSW?** Approximate nearest-neighbor search at scale — cosine similarity on 768-dim vectors without brute-force scanning.

**Why GIN full-text?** Hybrid RAG combines vector search (semantic) with `ts_rank` keyword search (exact terms). Schema supports both from day one.

**Why design empty AI tables now?** Changing schema after you have production embeddings is painful. One migration now = fewer breaking changes when RAG goes live.

---

### 2. SQLAlchemy 2 Models

Models live in `backend/app/models/` — one file per domain, shared mixins in `base.py`:

- `TimestampMixin` — `created_at` / `updated_at` on all content
- `UUIDPrimaryKeyMixin` — UUID primary keys (Neon-friendly, no sequential ID leaks)
- Enums in `enums.py` — `ContentStatus`, `ProjectStatus`, `LeadStage`, etc.

**Portable JSON columns:** `stack`, `structured_json`, `settings` use SQLAlchemy `JSON` (not Postgres-only `JSONB` in the ORM) so **pytest can run on SQLite** while production uses Postgres.

**Chunk table excluded from SQLite tests:** pgvector `Vector(768)` doesn't exist in SQLite — tests create all tables except `chunks`.

---

### 3. Admin CRUD API (`/api/admin/*`)

All routes behind `require_admin` (JWT from prompt 01).

#### Generic CRUD factory (`app/api/crud.py`)

Instead of copy-pasting 10 nearly identical routers, a `make_crud_router()` factory generates:

- `GET /` — paginated list with `search`, `sort_by`, `sort_dir`
- `GET /{id}` — single item
- `POST /` — create
- `PATCH /{id}` — partial update
- `DELETE /{id}` — delete

**Why a factory?** DRY without magic frameworks. You still see exactly what each endpoint does — the factory is ~100 lines you can read. Teaches the pattern used in real codebases (Rails scaffolding, Django admin, Strapi) without hiding logic.

#### Resources with full CRUD

- `/api/admin/projects`
- `/api/admin/case-studies`
- `/api/admin/blog-posts`
- `/api/admin/skills`
- `/api/admin/skill-evidence`
- `/api/admin/experiences`
- `/api/admin/achievements`
- `/api/admin/faqs`
- `/api/admin/services`
- `/api/admin/prompts`

#### Special endpoints

- `GET/PATCH /api/admin/site-settings` — single-row JSON document (hero, social, calendly)
- `GET /api/admin/dashboard/stats` — counts for dashboard cards

#### Consistent contracts

- Pydantic v2 schemas for every in/out shape
- Paginated responses: `{items, total, page, page_size, pages}`
- Same `{error: {code, message}}` shape from prompt 01

---

### 4. Public Read API (`/api/public/*`)

`GET /api/public/site` — **one call returns everything the homepage needs:**

- `settings` (hero, social, live status)
- All `projects` (public listing)
- Only **published** `case_studies` and `blog_posts`
- Only **public** `skills`
- `experiences`, `achievements`, `faqs`, `services` (ordered)

**Publish-state filtering is enforced server-side:**

```python
CaseStudy.status == ContentStatus.PUBLISHED
BlogPost.status == ContentStatus.PUBLISHED
Skill.is_public.is_(True)
```

Draft content **never** appears in public responses — tested in pytest.

**Why a single aggregate endpoint?** The public SPA (prompt 03) loads fast with one round-trip. You control the shape; no GraphQL overhead.

---

### 5. Seed Script (`python -m app.seed`)

Populates editable baseline content:

- Site settings (hero copy, social links, availability)
- 3 sample projects (PortfolioOS, RAG Pipeline Lab, Agent Orchestrator)
- 1 published case study with `structured_json` (problem/approach/lessons)
- 6 skills, 3 FAQs, 3 services, 1 experience, 1 achievement

Idempotent — skips if projects already exist.

---

### 6. Admin Dashboard UI (`/admin`)

#### Layout

- **Sidebar** navigation (shadcn-style) — Dashboard, Projects, Case Studies, Blog, Skills, Experience, Achievements, FAQ, Services, Settings, Prompts
- **Toaster** (sonner) for mutation feedback

#### Reusable `ResourceListPage`

One generic component powers all CRUD sections:

- TanStack Table for list view with search
- Inline create/edit form with field config (text, textarea, markdown, select, checkbox, number)
- `@uiw/react-md-editor` for markdown fields with live preview
- TanStack Query mutations with cache invalidation + toast on success/error

**Why config-driven UI?** 10 admin pages share 95% of behavior. Config describes fields; one component handles table + form. Adding a new content type later = add API route + 20 lines of config.

#### Dashboard home

- Live counts from `/api/admin/dashboard/stats`
- Placeholder card for analytics (prompt 06)

---

### 7. Type Safety Bridge

```bash
npm run gen:types
# Pulls /openapi.json → src/api/types.ts via openapi-typescript
```

FastAPI auto-generates OpenAPI from Pydantic schemas. Frontend imports:

```typescript
import type { components } from '@/api/types'
export type ProjectOut = components['schemas']['ProjectOut']
```

**Single source of truth:** Change a Pydantic schema → regenerate types → TypeScript catches drift at compile time.

---

## Tests Added (12 total, all passing)

| Test | Proves |
|------|--------|
| `test_admin_requires_auth` | `/api/admin/*` returns 401 without JWT |
| `test_project_crud` | Full create → read → update → delete cycle |
| `test_draft_not_in_public_site` | Draft case studies & blog posts excluded from `/api/public/site` |
| `test_site_settings_update` | Settings persist and appear in public response |
| `test_dashboard_stats` | Stats endpoint returns counts |

Plus 7 auth tests from prompt 01.

---

## Architectural Decisions Worth Understanding

### Schema-first for AI features

Empty `chunks`, `llm_calls`, `chat_messages` tables look like YAGNI — they're not. They document the **data model for AI observability and RAG** before you write retrieval code. Recruiters and senior engineers will ask "where do embeddings live?" — you point at `chunks` with HNSW, not "we'll add Pinecone later."

### `site_settings` as single-row JSONB

Hero copy, social links, and banner text change often. A JSON document avoids 15 nullable columns. Admin UI edits raw JSON for now; prompt 03 can add structured forms.

### Content status workflow

`draft → review → published` on case studies and blog posts mirrors real editorial flow. Agents in prompt 05 will create drafts; you approve before public/RAG ingest.

### Skill evidence table

`skill_evidence` links skills to projects/commits/blogs — the "evidence-linked skill chips" feature from the plan. Schema exists; UI for evidence CRUD is via `/admin/skill-evidence` (skill_id + ref).

---

## What This Proves (Thesis Alignment)

| Signal | How prompt 02 demonstrates it |
|--------|--------------------------------|
| **Systems thinking** | 18-table schema designed for the full roadmap, not just the homepage |
| **Production DB patterns** | pgvector, HNSW, GIN FTS, Alembic migrations, UUID PKs |
| **API design** | RESTful CRUD, pagination, publish filtering, aggregate public endpoint |
| **No ORM magic** | Generic CRUD factory you can read; Pydantic schemas as contracts |
| **Full-stack ownership** | Admin UI with real tables, forms, markdown editor — not Postman-only |
| **Type safety** | OpenAPI → TypeScript codegen pipeline |

---

## How to Run

```bash
# Migrate (Neon)
cd backend && uv run alembic upgrade head

# Seed
uv run python -m app.seed

# Verify public API
curl http://localhost:8000/api/public/site | jq '.projects | length'

# Admin (after login)
# http://localhost:5173/admin/projects

# Regenerate frontend types
cd frontend && npm run gen:types
```

---

## Acceptance Criteria Status

- [x] `alembic upgrade head` creates all tables; pgvector + HNSW index in migration
- [x] Seed script populates content; `GET /api/public/site` returns it
- [x] Every content type manageable from `/admin` UI
- [x] Unauthenticated `/api/admin/*` → 401; drafts excluded from `/api/public/*`
- [x] `npm run gen:types` produces `src/api/types.ts`; frontend compiles with imports
- [x] Pytest: CRUD, publish filtering, admin auth guard

---

## What's Next (Prompt 03)

All 11 public homepage sections, case study pages, persona detection, analytics capture — consuming `GET /api/public/site` and per-slug routes. The content you manage in `/admin` becomes what visitors see.
