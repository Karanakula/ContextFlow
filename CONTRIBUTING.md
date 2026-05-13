# Contributing

Thanks for your interest in CortexFlow. Please open an issue before starting on large changes.

## Development setup

1. Fork and clone the repository.
2. Copy `.env.example` files and add the keys you need (only `OPENAI_API_KEY` is required for the full experience).
3. Backend: `cd backend && pip install -r requirements.txt && pytest -q`.
4. Frontend: `cd frontend && npm install && npm run lint && npm run build`.

## Style

- Backend: Black-style 100-col, ruff-clean. Type-hint everything.
- Frontend: strict TypeScript, single quotes, 2-space indent.
- Commits: conventional-ish prefixes (`feat`, `fix`, `chore`, `docs`, `test`).
