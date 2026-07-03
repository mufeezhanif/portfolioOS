# Summary — Prompt 07: OSS Packaging

**Thesis:** PortfolioOS is a product others can star, fork, and self-host — demo mode, eval harness, and config separation prove engineering maturity beyond a personal site.

## Built

### Identity separation
- `portfolio.config.yaml` — site name, domain, accent, footer badge, feature flags, AI chain
- `GET /api/public/config` exposes config to frontend
- Footer "Powered by PortfolioOS" badge (disable via config)

### Demo mode foundation
- `DEMO_MODE=true` → mock LLM provider
- `backend/fixtures/completions.json` for deterministic chat
- `docker compose --profile demo` in Makefile

### Eval harness
- `backend/evals/` — golden YAML format, `uv run python -m evals`
- Thresholds: retrieval ≥ 0.8, faithfulness ≥ 0.85
- `make eval` target

### Tooling
- `Makefile` — dev, demo, eval, seed, test, lint, deploy-backend
- ADRs: 001 (pgvector), 004 (APScheduler), 005 (no LangChain)

### Docs to extend
- `docs/setup.md`, `configuration.md`, `architecture.md`
- `scripts/setup.py` interactive wizard
- Full README with demo GIF, CI eval job

## OSS virality loop
Footer badge → GitHub repo → fork → `portfolio.config.yaml` swap → their portfolio on the same engine.
