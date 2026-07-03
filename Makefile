.PHONY: dev demo eval seed test lint backend

dev:
	cd backend && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

demo:
	DEMO_MODE=true docker compose --profile demo up --build

eval:
	cd backend && uv run python -m evals

seed:
	cd backend && uv run python -m app.seed

sync:
	cd backend && uv run python -m app.sync_content

test:
	cd backend && uv run pytest -v

lint:
	cd backend && uv run ruff check .

deploy-backend:
	docker compose --profile full up -d --build api caddy worker
