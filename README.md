# Customer Support Agent

A support agent for an online store, built with LangGraph and FastAPI. It classifies the customer's intent, looks up the order in Postgres, and searches store policies in Chroma.

## Status

Phase 1 of 4 (in progress).

- Works: LLM intent triage with structured output (Arabic, English and mixed), order lookup, policy search, `/chat` and `/chat/stream`.
- Triage falls back to a keyword classifier if the LLM fails, so the graph never stops on a model error.
- Not yet: LLM-written answers (the reply is still a template), tool calling, pgvector, live demo.

## Stack

Python, FastAPI, LangGraph, Gemini (via LangChain `init_chat_model`), Pydantic structured output, PostgreSQL 16, Chroma (all-MiniLM-L6-v2 embeddings), Docker Compose.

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

## Evaluation: intent triage

Each message is classified into one of 4 intents (refund, shipping, technical, general).
The LLM returns a validated `TriageResult` (Pydantic schema: intent, language, confidence, needs_human).
It is compared with a keyword baseline on 80 hand-labelled cases.

| Method | English (50) | Arabic (15) | Mixed (15) | Overall (80) |
|---|---|---|---|---|
| Keyword baseline | 100% | 20% | 67% | 79% |
| LLM (Gemini Flash Lite) | 100% | 100% | 100% | 100% |

LLM fallbacks to keywords during the run: 0 / 80.

**What the numbers show**
- The keyword baseline only knows the English words in its lists, so it fails on Egyptian Arabic (20%).
- Anything the keywords don't recognise falls into `general`, so keyword precision for `general` is only 0.50.
- One label was corrected after error analysis. The message mentioned a late delivery and a refund, and the prompt's rule says the first intent wins, so the right label is shipping, not refund. The LLM had followed the rule; the label had not.

**Limitations**
- 100% on 80 cases does not mean the triage is perfect. The set is small: in the Arabic and mixed groups, one error moves accuracy by about 7 points.
- The English cases were written together with the keyword lists, so the keyword score on English is optimistic.
- I wrote both the prompt and the test cases, so real customer messages will be harder. The next step is adding harder cases (sarcasm, very short messages, three intents).
- The predicted `language` field is not scored yet.

**Run it** (needs `GEMINI_API_KEY` in `.env`; about 80 API calls with a 5 s pause between them):

```bash
uv run python -m tests.evaluation.evaluate
```

## Docs

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for services, tables and fixed bugs.