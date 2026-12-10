# AETLN Makefile — developer convenience targets
.PHONY: up down migrate seed test lint typecheck frontend-install frontend-build

## Docker
up:
	docker-compose up -d

down:
	docker-compose down

## Backend
migrate:
	docker-compose exec backend alembic upgrade head

seed:
	docker-compose exec backend python /app/scripts/setup_all.py --skip-clone

test:
	cd backend && pytest --cov=app --cov-report=term-missing -q

lint:
	cd backend && ruff check app tests

typecheck:
	cd backend && mypy app

## Frontend
frontend-install:
	cd frontend && npm ci

frontend-build:
	cd frontend && npm run build

## Development (run locally without Docker)
dev-backend:
	cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev
