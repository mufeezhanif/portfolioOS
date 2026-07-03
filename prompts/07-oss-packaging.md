# Prompt 07 — OSS Packaging: Demo Mode, Config, Evals, Docs

> Attach `prompts/plan.md` as context. Prompts 01–06 complete.

## Context

Turn the deployed personal portfolio into **PortfolioOS** — a repo other developers star, fork, and self-host. Three levers: instant zero-key demo, clean identity/engine separation, and an eval harness no other portfolio template ships.

## Tasks

### 1. Identity / engine separation
- Audit the codebase: NOTHING personal hardcoded (name, links, domains, copy). Everything flows from DB content + `portfolio.config.yaml` (site name, domain, accent color, footer badge on/off, AI fallback chain, budget, feature flags: discord, voice, stats_page, system_page).
- Config loaded at backend boot, validated with Pydantic, exposed to frontend via `GET /api/public/config`.
- Footer "Powered by PortfolioOS" badge: on by default, disable via config (badge links to the repo — the virality loop).

### 2. Zero-key demo mode
- `DEMO_MODE=true`: seeds fictional developer "Ada Demo" (3 projects, published case studies, blog posts, skills with evidence, fake 30-day analytics, sample leads, sample chat history) AND switches LLMRouter to the **mock provider** (prompt 04's fixture playback — record real responses for ~15 demo chat questions + one interview agent session into `backend/fixtures/`).
- `docker compose --profile demo up` → full system tour, no API keys, demo banner on both public site and admin (admin password preset to `demo`).
- Everything works: chat streams fixture answers with real transparency drawers, admin shows seeded analytics, interview agent replays.

### 3. RAG eval harness
- `backend/evals/`: golden set format (YAML: question, expected_facts[], source_doc). Seed ~15 cases against demo content.
- `make eval` (or `uv run python -m evals`): runs retrieval + answer per case → scores **retrieval hit rate** (expected source doc in top-6) and **answer faithfulness** (LLM-as-judge with registry prompt `eval.judge`, checks expected_facts present, no hallucinated claims) → prints table + writes `evals/report.json`. Exits non-zero below thresholds (retrieval ≥ 0.8, faithfulness ≥ 0.85).
- CI job runs evals with the mock provider (deterministic). Optional pre-publish hook: re-ingest triggers eval subset, warn on regression.
- Generator command: `python -m evals.seed` interviews the owner's own content to draft golden cases (agent proposes Q/A pairs from published chunks; owner edits the YAML).

### 4. Setup experience
- `scripts/setup.py` interactive wizard: prompts for site name, domain, GitHub PAT, provider keys (validates each with a live test call), generates `portfolio.config.yaml` + `.env`, hashes admin password, runs migrations + seed, prints next-step checklist.
- `Makefile` / `justfile`: `dev`, `demo`, `eval`, `seed`, `deploy-backend`.
- Docs (`docs/`): `setup.md` (local + production: Vercel steps, DO droplet steps with compose + Caddy, Neon setup), `configuration.md` (every config key + env var), `architecture.md` (the system diagram + data-flow walkthrough, adapted from plan.md).

### 5. ADRs (`docs/adr/`)
Write real ones, cross-linked to code: `001-pgvector-over-dedicated-vector-db.md`, `002-chunk-by-heading-over-fixed-size.md`, `003-provider-fallback-chain-design.md`, `004-apscheduler-over-celery.md`, `005-no-langchain.md`, `006-cookieless-self-built-analytics.md`. Each: context, decision, consequences, link to governing code.

### 6. README (the landing page of the project)
- Hero: one-line pitch ("An open-source, AI-powered portfolio that interviews you about your code and writes your case studies"), GIF/screenshot of the chat transparency drawer + admin, badges (CI, license MIT, evals passing).
- "Try it in 2 minutes" → demo mode command. Feature list with screenshots. Architecture diagram linking to ADRs. "Run it free" section (Groq/Gemini free tiers + Vercel + Neon + DO mention). Self-host guide link. SHOWCASE.md link + how to add yourself (PR with screenshot + URL). CONTRIBUTING.md, LICENSE (MIT), issue templates, `good-first-issue` seed list.

### 7. Final hardening pass
- Dependency audit, remove unused packages. Error tracking hook points (Sentry optional via env). Backup note: Neon branching for DB snapshots documented. Security checklist in docs: rotate JWT secret, set strong admin password, CORS, rate limits — verify all enforced.

## Acceptance criteria
- [ ] Fresh clone + `docker compose --profile demo up` → working demo with Ada Demo content and zero keys, chat included.
- [ ] `grep -ri "mufeez"` in `frontend/src` and `backend/app` returns nothing (personal data only in seed/config).
- [ ] `make eval` prints scores and fails the build when a golden case is sabotaged.
- [ ] Setup wizard produces a working configured instance end-to-end.
- [ ] README renders with screenshots; all six ADRs written; CI green including eval job.
- [ ] Badge appears in footer and is disableable via `portfolio.config.yaml`.
