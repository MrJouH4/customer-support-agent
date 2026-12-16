# Customer Support Agent

A support agent for an online store, built with LangGraph and FastAPI. It classifies the customer's intent, looks up the order in Postgres, and searches store policies in Chroma.

## Status

Early stage (Phase 0).

- Works: intent detection, order lookup, policy search, `/chat` and `/chat/stream`.
- Not yet: real LLM answers (the reply is still a fallback), tool calling, evals.

## Stack

Python, FastAPI, LangGraph, PostgreSQL 16, Chroma (all-MiniLM-L6-v2 embeddings), Docker Compose.

## Run locally

```bash
docker compose up -d --build
```

API docs: http://localhost:8000/docs

## Endpoints

- `GET /health`
- `POST /chat`
- `POST /chat/stream` (server-sent events)

Example request:

```json
{
  "message": "I need to refund this order",
  "thread_id": "1",
  "customer_id": "user-001",
  "order_id": "order-1001"
}
```

## Docs

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for services, tables and fixed bugs.