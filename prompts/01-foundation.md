# Prompt 01 — Foundation: Monorepo, Shells, Docker, Auth

> Attach `prompts/plan.md` as context. Read it fully before writing code.

## Context

You are building **PortfolioOS**, an AI-powered open-source portfolio system. This prompt creates the project skeleton everything else builds on. Stack is locked: React 18 + TypeScript + Vite frontend (NO Next.js — do not use Next.js under any circumstance), Python FastAPI backend, Neon Postgres + pgvector, deployed Vercel (frontend) + DigitalOcean Docker (backend).

## Tasks

### 1. Monorepo scaffold
Create this structure with fully independent dependency trees (frontend has its own `package.json`; backend has its own `pyproject.toml` — no root package manager, no workspaces):

```
portfolioos/
├── frontend/
├── backend/
├── docs/adr/
├── docker-compose.yml
├── .github/workflows/ci.yml
├── .gitignore
└── README.md (stub)
```

### 2. Frontend shell (`/frontend`)
- Vite + React 18 + TypeScript (strict mode), Tailwind CSS, shadcn/ui initialized, React Router v7, TanStack Query.
- Route tree: `/` (public layout, placeholder), `/admin/login`, `/admin` (protected layout, placeholder dashboard).
- API client module (`src/api/client.ts`): typed fetch wrapper reading `VITE_API_URL`, attaches JWT from memory, auto-refreshes on 401 via refresh endpoint, queues concurrent requests during refresh.
- `npm run dev`, `npm run build`, `npm run lint` (eslint + prettier) all work.

### 3. Backend shell (`/backend`)
- FastAPI app with `pyproject.toml` (use `uv`), structure: `app/{api,core,models,services,jobs}`.
- `app/core/config.py`: Pydantic Settings loading from env (`DATABASE_URL`, `JWT_SECRET`, `ADMIN_PASSWORD_HASH`, `CORS_ORIGINS`, provider keys as optional).
- Async SQLAlchemy 2 engine for Neon (asyncpg, `sslmode=require`), session dependency, Alembic initialized with one empty baseline migration.
- `GET /api/health` returns `{status, db: ok|fail, version}` (actually pings DB).
- CORS middleware locked to `CORS_ORIGINS`. Global exception handler returning consistent `{error: {code, message}}` shape.

### 4. Admin auth (single user)
- `POST /api/auth/login` — body `{password}`, verifies against bcrypt `ADMIN_PASSWORD_HASH` env var, rate-limited 5/min/IP (slowapi). Returns access JWT (15 min, HS256) in body + rotating refresh token in httpOnly Secure SameSite=Strict cookie.
- `POST /api/auth/refresh` — rotates refresh token (old one invalidated; store token family in `refresh_tokens` table — create this one table + migration now). Reuse of a rotated token revokes the whole family.
- `POST /api/auth/logout` — revokes family, clears cookie.
- `require_admin` FastAPI dependency for protected routes.
- Frontend: login page wired to these endpoints; `/admin/*` redirects to login when unauthenticated.
- CLI helper `python -m app.core.hash_password` to generate the bcrypt hash.

### 5. Docker + deploy config
- `backend/Dockerfile` (multi-stage, slim, non-root user).
- `docker-compose.yml` for the DO droplet: `caddy` (reverse proxy, auto-TLS, `Caddyfile` proxying `api.DOMAIN` → api container) + `api` service. Worker container commented out (added in prompt 06).
- `frontend/vercel.json`: SPA rewrite (all routes → `index.html`).
- `.env.example` files in both `frontend/` and `backend/` listing every variable with comments.

### 6. CI (`.github/workflows/ci.yml`)
- Frontend job: install, lint, type-check, build.
- Backend job: uv install, ruff check, pytest.
- Write the first tests: auth login/refresh/rotation-reuse-revocation flow (pytest + httpx, SQLite or testcontainers ok for tests).

## Acceptance criteria
- [ ] `cd frontend && npm run dev` serves the app; `/admin` redirects to login.
- [ ] `cd backend && uv run uvicorn app.main:app` starts; `/api/health` shows `db: ok` against a real Neon URL.
- [ ] Wrong password → 401; 6th rapid attempt → 429. Correct password → admin dashboard placeholder loads.
- [ ] Refresh token rotation works; reusing an old refresh token logs the family out.
- [ ] `docker compose up` builds and serves the API behind Caddy.
- [ ] CI passes. No Next.js anywhere. No secrets committed.
