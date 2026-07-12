# PortfolioOS

AI-powered, open-source portfolio management system.

## Stack

- **Frontend:** React 18 + TypeScript + Vite, Tailwind CSS + shadcn/ui, React Router v7, TanStack Query — deployed on Vercel
- **Backend:** Python FastAPI, deployed on DigitalOcean (Docker + Caddy)
- **Database:** Neon Postgres + pgvector

## Quick start

### Backend

```bash
cd backend
cp .env.example .env   # fill in DATABASE_URL, JWT_SECRET, ADMIN_PASSWORD_HASH
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Generate admin password hash:

```bash
uv run python -m app.core.hash_password yourpassword
```

### Frontend

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open **http://localhost:5173** — `/admin` redirects to login when unauthenticated.

## Development prompts

Build in order: `prompts/01-foundation.md` through `prompts/11-conversion-polish.md`.

## Project layout

```
├── frontend/          # React SPA (Vercel)
├── backend/           # FastAPI API (DigitalOcean)
├── docs/adr/          # Architecture decision records
├── docker-compose.yml # Caddy + API for droplet deploy
└── prompts/           # Phased build prompts
```

