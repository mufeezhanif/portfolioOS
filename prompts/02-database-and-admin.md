# Prompt 02 — Database Schema + Admin CRUD

> Attach `prompts/plan.md` as context. Prompt 01 must be complete.

## Context

Full data model for PortfolioOS plus the admin dashboard's content-management surface. The schema must support everything in the plan (RAG, agents, CRM, observability) even though those features come later — design it once, migrate rarely.

## Tasks

### 1. Schema + migrations (Alembic)

Enable `pgvector` extension. Create tables (SQLAlchemy 2 models + one migration):

- `projects` — id, name, slug (unique), github_url, summary, description_md, stack (text[]), status (active/maintained/archived), stars, forks, last_commit_at, is_featured, sort_order, demo_url, demo_healthy (bool, default true), created_at/updated_at.
- `case_studies` — project_id FK, markdown, structured_json (jsonb: problem, approach, hardest_bug, lessons, metrics), status (draft/review/published), version, published_at.
- `blog_posts` — case_study_id FK nullable, title, slug, markdown, excerpt, status, published_at, reading_minutes.
- `skills` — name, category (backend/data/ml/devops/etc), is_public, sort_order.
- `skill_evidence` — skill_id FK, evidence_type (project/commit/blog), ref_url, ref_label, project_id FK nullable.
- `experiences` — role, org, start/end dates, bullets (jsonb), kind (professional/leadership).
- `achievements` — title, event, date, description, link, kind (hackathon/award/cert).
- `faqs` — question, answer_md, sort_order.
- `services` — title, description_md, sort_order.
- `site_settings` — single-row jsonb: hero copy, live status banner text, social links, calendly URL, medium username, availability.
- `interview_sessions` — project_id FK, transcript (jsonb array of turns), extracted_facts (jsonb), status.
- `chunks` — content, embedding `vector(768)`, source_type (case_study/blog/faq/resume/project), source_id, project_id FK nullable, heading, token_count, metadata jsonb. **HNSW index** on embedding (cosine) + GIN full-text index on content.
- `chat_conversations` — scope (global/project), project_id nullable, persona, visitor_session, started_at.
- `chat_messages` — conversation_id FK, role, content, retrieved_chunk_ids (jsonb with scores), confidence, tokens_in/out, latency_ms.
- `leads` — email, name, message, company, company_meta (jsonb), persona, score, stage (new/replied/call_booked/proposal/won/lost), source, conversation_id nullable.
- `analytics_events` — session_hash, event_type, path, referrer, duration_ms, metadata jsonb, created_at. Index on (event_type, created_at).
- `llm_calls` — feature, provider, model, tokens_in, tokens_out, cost_usd, latency_ms, fallback_from, cache_hit, success, error, created_at.
- `prompts` — key, version, content, is_active, created_at. Unique (key, version).
- `resume_versions` — role_type, jd_text, generated_json, pdf_path, created_at.

Seed script (`python -m app.seed`): Mufeez's real baseline content — placeholder-but-editable hero, 3 sample projects, skills, FAQ, services — so the site renders immediately.

### 2. Admin CRUD API

- RESTful endpoints under `/api/admin/`* (all behind `require_admin`): full CRUD for projects, case studies, blog posts, skills (+evidence), experiences, achievements, faqs, services, site_settings, prompts registry.
- Pydantic schemas in/out; pagination, search, sort on list endpoints.
- Public read endpoints under `/api/public/`*: only published/`is_public` content, shaped for the public site (e.g., `GET /api/public/site` returns everything the homepage needs in one call).

### 3. Admin dashboard UI (`/admin`)

- Sidebar layout (shadcn): Dashboard, Projects, Case Studies, Blog, Skills, Experience, Achievements, FAQ, Services, Settings, Prompts.
- Each section: data table (TanStack Table) with search/sort + create/edit forms (react-hook-form + zod). Markdown fields get a split-pane editor with live preview (use `@uiw/react-md-editor` or similar lightweight editor).
- Dashboard home: counts (projects, published posts, draft case studies), placeholder cards for analytics (wired in prompt 06).
- Optimistic updates via TanStack Query mutations; toast feedback.

### 4. Type safety bridge

- Script `npm run gen:types` in frontend: pulls `/openapi.json` from the running backend, generates `src/api/types.ts` via `openapi-typescript`. Use generated types in the API client.

## Acceptance criteria

- [ ] `alembic upgrade head` creates all tables on Neon; pgvector extension + HNSW index exist.
- [ ] Seed script populates content; `GET /api/public/site` returns it.
- [ ] Every content type fully manageable from `/admin` UI (create → edit → publish → delete).
- [ ] Unauthenticated calls to `/api/admin/*` → 401. Draft content never appears in `/api/public/*`.
- [ ] `npm run gen:types` produces types and the frontend compiles using them.
- [ ] Pytest covers: CRUD happy paths, publish-state filtering, admin auth guard.