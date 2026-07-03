# Summary — Prompt 01: Foundation

> What was built, why it matters, and what it proves about systems thinking.

**Core thesis reminder:** In the AI era, developers who understand systems under the hood are rare and increasingly valuable. Most students outsource comprehension to AI. This project proves Mufeez isn't one of them — by building production-grade AI infrastructure from scratch.

Prompt 01 lays the **skeleton** everything else builds on. No AI features yet — but every choice here is deliberate infrastructure, not tutorial boilerplate.

---

## What Was Built

### 1. Monorepo Scaffold

```
portfolio-site-management/
├── frontend/          # React 18 + Vite (own package.json)
├── backend/           # FastAPI (own pyproject.toml, uv)
├── docs/adr/          # Architecture decision records (empty, ready for prompt 07)
├── docker-compose.yml # Caddy + API for DigitalOcean
├── Caddyfile
├── .github/workflows/ci.yml
├── .gitignore
└── README.md
```

**Why independent dependency trees?** Frontend (npm) and backend (uv) have completely different ecosystems. No root `package.json`, no workspaces — each runtime is self-contained. This mirrors how production deploys actually work: Vercel builds only `frontend/`, Docker builds only `backend/`. Understanding this split prevents the common mistake of coupling build pipelines.

**Why no Next.js?** The plan explicitly rejects Next.js. PortfolioOS is an API-driven SPA — all content comes from FastAPI, SEO is handled later via `react-helmet-async` + sitemap. Choosing Vite proves a deliberate decision: use the simplest tool that fits the architecture, not the most popular meta-framework.

---

### 2. Backend Shell (FastAPI)


| Component    | File(s)                | What it does                                                             |
| ------------ | ---------------------- | ------------------------------------------------------------------------ |
| App entry    | `app/main.py`          | FastAPI app, CORS, global exception handlers, slowapi middleware         |
| Config       | `app/core/config.py`   | Pydantic Settings from env — single source of truth for secrets and URLs |
| Database     | `app/core/database.py` | Async SQLAlchemy 2 engine (asyncpg + SSL for Neon), session dependency   |
| Security     | `app/core/security.py` | bcrypt password verify, JWT create/decode (HS256, 15 min)                |
| Auth service | `app/services/auth.py` | Login, refresh rotation, family revocation, logout                       |
| Auth routes  | `app/api/auth.py`      | `POST /api/auth/login`, `/refresh`, `/logout`, `GET /me`                 |
| Health       | `app/api/health.py`    | `GET /api/health` — actually pings the database                          |
| Migrations   | `alembic/`             | Baseline migration creating `refresh_tokens` table                       |


**Key systems concepts demonstrated:**

- **Pydantic Settings** — env vars are validated at startup, not discovered at runtime. Wrong `DATABASE_URL` fails fast.
- **Async SQLAlchemy 2** — non-blocking DB I/O so the API can handle concurrent requests while waiting on Neon.
- **Alembic** — schema changes are version-controlled SQL, not manual `CREATE TABLE` in production.
- **Consistent error shape** — every failure returns `{error: {code, message}}`. Frontend and tests can rely on this contract.

---

### 3. Admin Auth — The Security Model

This is the most important subsystem in prompt 01. It's not "login with a password" — it's a **production JWT + rotating refresh token** flow.

#### Login flow

1. Admin POSTs `{password}` to `/api/auth/login`
2. Backend verifies against `ADMIN_PASSWORD_HASH` (bcrypt, stored in env — never plaintext)
3. Returns **access JWT** (15 min, in response body) + **refresh token** (7 days, httpOnly cookie)
4. Rate limited: 5 attempts/minute/IP via slowapi

#### Refresh token rotation (the part most tutorials skip)

```
Login  → refresh_token_v1 (family_id: abc)
Refresh → v1 revoked, refresh_token_v2 issued (same family)
Refresh → v2 revoked, refresh_token_v3 issued
Reuse v1 → ENTIRE FAMILY REVOKED (theft detection)
```

**Why rotation?** If a refresh token is stolen (XSS, network sniffing), the attacker gets one use. When the legitimate user refreshes, the old token is invalidated. If the attacker tries the old token, the system detects **reuse** and revokes the entire token family — logging everyone out.

**Why store in DB?** Refresh tokens aren't stateless JWTs. Each one is hashed (SHA-256) and stored in `refresh_tokens` with a `family_id`. Revocation is a DB update, not a blacklist service.

**Why access token in memory only?** JWT in `localStorage` is XSS-vulnerable. Access token lives in JS memory (lost on tab close). Refresh token is httpOnly + Secure + SameSite=Strict — JavaScript cannot read it.

**Bug caught during implementation:** Family revocation on token reuse was rolled back because FastAPI's session dependency only commits on success. Fix: explicit `await db.commit()` before raising the reuse error. This is exactly the kind of subtle transaction bug that appears in production auth systems.

#### CLI helper

```bash
uv run python -m app.core.hash_password yourpassword
```

Generates the bcrypt hash for `.env`. Password never touches the repo.

---

### 4. Frontend Shell (React + Vite)


| Component            | Purpose                                                                                             |
| -------------------- | --------------------------------------------------------------------------------------------------- |
| `src/api/client.ts`  | Typed fetch wrapper — JWT in memory, auto-refresh on 401, queues concurrent requests during refresh |
| `src/features/auth/` | AuthContext + ProtectedRoute                                                                        |
| `src/layouts/`       | PublicLayout (`/`) and AdminLayout (`/admin/*`)                                                     |
| `src/pages/`         | HomePage placeholder, LoginPage, DashboardPage placeholder                                          |
| `src/components/ui/` | shadcn/ui primitives (Button, Input, Card) — you own the code                                       |


#### API client — the concurrent refresh queue

When multiple API calls get 401 simultaneously, only **one** refresh request fires. Others wait in a queue. This prevents a thundering herd of refresh calls that could invalidate tokens or hit rate limits.

```typescript
// Simplified mental model
if (401 && !skipAuth) {
  if (!refreshPromise) {
    refreshPromise = refreshAccessToken()
  } else {
    await waitInQueue()
  }
  retry original request with new token
}
```

**Why TanStack Query?** Server state caching arrives in prompt 02 for CRUD. Wired now so the provider is ready.

**Why React Router v7?** Two route trees: public (`/`) and admin (`/admin/`*). `ProtectedRoute` redirects unauthenticated users to `/admin/login` with return URL preserved.

---

### 5. Docker + Deploy Config


| File                   | Role                                                                              |
| ---------------------- | --------------------------------------------------------------------------------- |
| `backend/Dockerfile`   | Multi-stage build, Python 3.12 slim, non-root `appuser`, uv for deps              |
| `docker-compose.yml`   | `caddy` (TLS reverse proxy) + `api` (FastAPI). Worker commented out for prompt 06 |
| `Caddyfile`            | Auto Let's Encrypt for `api.DOMAIN` → proxies to `api:8000`                       |
| `frontend/vercel.json` | SPA rewrite — all routes → `index.html` (client-side routing)                     |


**Why Caddy over nginx?** Automatic TLS with zero certbot cron jobs. One line config. Handles SSE proxying (needed for chat streaming in prompt 04).

**Why three-runtime split?** Vercel serves static SPA globally (free CDN). DigitalOcean runs long-lived Python (SSE, background jobs, no cold starts). Neon is serverless Postgres. Each service does one thing well.

---

### 6. CI (GitHub Actions)

```yaml
frontend: npm ci → lint → type-check → build
backend:  uv sync → ruff check → pytest
```

**7 auth tests written:**


| Test                               | Proves                                 |
| ---------------------------------- | -------------------------------------- |
| Wrong password → 401               | bcrypt verification works              |
| Correct password → tokens          | Login issues access + refresh          |
| Refresh rotates token              | Old cookie invalidated, new one issued |
| Reuse old refresh → family revoked | Theft detection works                  |
| Logout revokes session             | Clean session termination              |
| 6th login attempt → 429            | Rate limiting works                    |
| `/me` without token → 401          | `require_admin` dependency works       |


Tests use SQLite in-memory (aiosqlite) — fast, no external DB needed in CI.

---

## Architectural Decisions Worth Understanding

### Why bcrypt for one admin user?

Even with a single admin, password storage matters. bcrypt is slow by design (cost factor 12) — brute force takes years. The hash lives in env, not the DB. No user table needed for visitors.

### Why HS256 JWT, not RS256?

Single backend signs and verifies. No key distribution problem. RS256 is for microservices where multiple services verify tokens signed by an auth service. At portfolio scale, HS256 is correct.

### Why `ENVIRONMENT` controls cookie `Secure` flag?

`Secure` cookies aren't sent over `http://localhost`. Development uses `ENVIRONMENT=development` (default); production sets `ENVIRONMENT=production` so cookies require HTTPS.

### Why global exception handlers?

Without them, FastAPI returns inconsistent error shapes (sometimes `detail` string, sometimes list). Every error — validation, HTTP, unhandled — returns `{error: {code, message}}`. The frontend `apiRequest` can always parse failures the same way.

---

## What This Proves (Thesis Alignment)


| Signal                       | How prompt 01 demonstrates it                                                                  |
| ---------------------------- | ---------------------------------------------------------------------------------------------- |
| **Understands auth deeply**  | Rotating refresh tokens with family revocation — not copy-pasted Passport.js                   |
| **Production patterns**      | Rate limiting, bcrypt, httpOnly cookies, consistent error contracts, DB migrations             |
| **Deliberate stack choices** | Vite over Next.js, uv over pip, Caddy over nginx — each with documented rationale              |
| **Tests real behavior**      | 7 pytest cases covering rotation, reuse detection, rate limits — not `expect(true).toBe(true)` |
| **Ops-ready from day one**   | Docker multi-stage, CI pipeline, health check that pings DB, `.env.example` with comments      |


Prompt 01 contains zero AI. That's intentional. Production AI infrastructure (RAG, LLM adapter, observability) needs a solid foundation: auth, DB, API contracts, deploy pipeline. Building the brain before the skeleton is how demos fail in production.

---

## How to Run Locally

```bash
# 1. Backend env
cd backend
cp .env.example .env
# Fill DATABASE_URL (Neon), JWT_SECRET, ADMIN_PASSWORD_HASH
uv run python -m app.core.hash_password yourpassword  # paste into .env
uv run alembic upgrade head
uv run uvicorn app.main:app --reload

# 2. Frontend env
cd frontend
cp .env.example .env
npm install && npm run dev

# 3. Verify
# http://localhost:5173        → public placeholder
# http://localhost:5173/admin  → redirects to login
# http://localhost:8000/api/health → {status, db, version}
```

---

## Acceptance Criteria Status

- [x] `cd frontend && npm run dev` serves the app; `/admin` redirects to login
- [x] `cd backend && uv run uvicorn app.main:app` starts; `/api/health` pings DB
- [x] Wrong password → 401; 6th rapid attempt → 429
- [x] Correct password → admin dashboard placeholder loads
- [x] Refresh token rotation works; reusing old token revokes family
- [x] `docker compose up` config ready (Caddy + API)
- [x] CI passes (lint, type-check, build, ruff, pytest)
- [x] just just No Next.js anywhere
- [x] No secrets committed

---

## What's Next (Prompt 02)

Full database schema (projects, case studies, blog, chunks, etc.), Alembic migrations for all tables, admin CRUD API + dashboard UI. The auth and API client built here are the foundation those features plug into.