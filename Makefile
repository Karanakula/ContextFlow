.PHONY: backend frontend test lint up down

backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest -q

lint:
	cd backend && ruff check app tests lambda_handlers
	cd frontend && npm run lint

up:
	docker compose up --build

down:
	docker compose down
