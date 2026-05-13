# CortexFlow

AI agent orchestration platform for **email triage**, **meeting scheduling**, and **note summarization** with LangGraph, FastAPI, Pinecone RAG (with offline fallback), and MCP tool servers.


## Architecture

```
React Dashboard <--REST/WS--> FastAPI <--LangGraph--> Agents (email/scheduler/notes)
                                  |                          |
                              WsManager                  MCP tool servers
                                                          + Pinecone/memory RAG
```
