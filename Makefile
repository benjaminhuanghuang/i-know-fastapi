.PHONY: dev test lint typecheck migrate fmt

dev:
	uv run uvicorn app.main:app --reload

test:
	uv run pytest -v

lint:
	uv run ruff check .

fmt:
	uv run ruff format .

typecheck:
	uv run mypy app

migrate:
	uv run alembic upgrade head
