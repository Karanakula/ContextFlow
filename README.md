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
