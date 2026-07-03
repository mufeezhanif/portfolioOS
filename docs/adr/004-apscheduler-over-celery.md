# ADR 004: APScheduler over Celery + Redis

## Context
Background jobs needed: RSS refresh, demo health, GitHub sync. Celery requires Redis/RabbitMQ.

## Decision
APScheduler in the worker process (`app/jobs/worker.py`). No message broker.

## Consequences
- **Pros:** Zero extra infra cost; honest free-tier story
- **Cons:** No distributed task queue; single-process scheduling
- **Code:** `backend/app/jobs/worker.py`, `docker-compose.yml` worker service
