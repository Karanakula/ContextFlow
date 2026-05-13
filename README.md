# CortexFlow

AI agent orchestration platform for **email triage**, **meeting scheduling**, and **note summarization** with LangGraph, FastAPI, Pinecone RAG (with offline fallback), and MCP tool servers.


## Architecture

```
React Dashboard <--REST/WS--> FastAPI <--LangGraph--> Agents (email/scheduler/notes)
                                  |                          |
                              WsManager                  MCP tool servers
                                                          + Pinecone/memory RAG
```

Data flows: user actions hit REST endpoints → services persist state → orchestrator runs LangGraph nodes → each node emits telemetry → WebSocket clients receive live traces; notes embed into the vector store for RAG search.

## Setup

1. Clone the repository and enter the project root.
2. Copy environment templates:

```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

3. Fill `OPENAI_API_KEY` in `.env` (compose loads the root `.env`).

4. Start everything with Docker:

```bash
docker compose up --build
```

Open **http://localhost:5173** for the dashboard and **http://localhost:8000/docs** for Swagger.

### Local without Docker

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

## Local-only mode (no Pinecone / AWS)

- Omit `PINECONE_API_KEY`: RAG uses an **in-memory cosine similarity store** (still uses OpenAI embeddings when the key is present).
- Keep `STORAGE_BACKEND=sqlite` and the default `SQLITE_PATH`: no DynamoDB required.
- MCP servers run as separate stdio processes; the orchestrator uses in-process adapters so workflows run without spawning servers.

For offline demos without OpenAI, leave `OPENAI_API_KEY` unset: the backend uses deterministic mocks from `app.utils.mocks` (responses are synthetic but structured).

## Adding a new agent

1. Implement agent logic under `backend/app/agents/<name>.py` (async functions, structured outputs where applicable).
2. Register prompts in `backend/app/agents/prompts.py`.
3. Extend `OrchestratorState` / graph in `backend/app/agents/orchestrator.py`: add a node, edges from `route`, and telemetry wrapping.
4. Map the new intent in `classify_intent` and the conditional router.
5. Expose workflow creation through `WorkflowService` if new parameters are required.

## Adding a new MCP tool server

1. Create `backend/app/mcp/<domain>_server.py` using the MCP Python SDK (`Server`, tools/resources/prompts handlers).
2. Add `if __name__ == "__main__"` with the stdio loop so `python -m app.mcp.<module>` works.
3. Register tools with `@server.tool()` / resources / prompts.
4. Wire tool calls from agents via shared service functions (keep orchestration independent of transport).

## API reference

Interactive docs: **http://localhost:8000/docs** (Swagger UI).

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/workflows` | Create and run workflow |
| GET | `/api/workflows` | List recent workflows |
| GET | `/api/workflows/{id}` | Workflow detail + trace |
| GET | `/api/notes` | List notes |
| POST | `/api/notes` | Create note (embed async) |
| GET | `/api/notes/{id}` | Get note |
| PUT | `/api/notes/{id}` | Update note |
| DELETE | `/api/notes/{id}` | Delete note + vectors |
| POST | `/api/notes/search` | RAG search |
| GET | `/api/telemetry` | Rolling metrics |
| WS | `/ws` | Real-time telemetry stream |

## Testing

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

Frontend:

```bash
cd frontend
npm install
npm run lint
npx tsc --noEmit
npm run build
```

## License

Proprietary — CortexFlow reference implementation.

## Troubleshooting

- `uvicorn` cannot bind to port 8000 → another process holds the port; export `API_PORT=8001` and re-run.
- WebSocket reports `closed` in the UI → confirm `VITE_WS_URL` resolves and CORS allows the dashboard origin.
- Pinecone errors at startup → unset `PINECONE_API_KEY` to fall back to the in-memory index for local dev.
