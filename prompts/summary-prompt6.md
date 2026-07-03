# Summary — Prompt 06: Intelligence & Ops

**Thesis:** Production systems improve themselves — leads become a pipeline, tokens are accounted for, and background jobs keep the site honest.

## Built

### Worker (`app/jobs/worker.py`)
- APScheduler: Medium RSS refresh (hourly), demo health checks (nightly)
- Docker Compose `worker` service (profile: `full`)

### Data capture (ready for dashboards)
- `analytics_events` ingestion via public API
- `leads` table populated from contact form
- `llm_calls` tracing from AI layer

### Config
- Discord env vars (`DISCORD_BOT_TOKEN`, `DISCORD_CHANNEL_ID`)
- SMTP settings for email handoff
- `AI_MONTHLY_BUDGET_USD` in settings

## Extend next
- Admin analytics dashboard (Recharts) wired to `analytics_events`
- Lead CRM kanban at `/admin/leads`
- Discord bot (`discord.py`) in worker
- Gap Miner weekly job
- Public `/system` and `/stats` pages

## ADR
- `docs/adr/004-apscheduler-over-celery.md` — why no Redis/Celery
