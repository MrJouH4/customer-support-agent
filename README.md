# Customer Support Agent

A support agent for an online store, built with LangGraph and FastAPI. It answers in Arabic and English, looks up orders in Postgres, searches store policies with pgvector, and saves refund requests for a person to review.

## Status

- Works: an agent loop that picks its own tools, LLM intent triage (Arabic, English and mixed), `/chat` and `/chat/stream`.
- Tools: `get_order_status`, `search_policy` and `request_refund`.
- `request_refund` only saves a request with status `pending`. It never pays money, and each order can have only one request.
- The customer ID comes from the request, not from the model, so the model can't choose another customer's orders.
- The loop has a step limit. At the limit, the customer gets a polite reply, not an error.
- Triage falls back to a keyword classifier if the LLM fails.
- Policy search works across languages: an Arabic question can find an English policy. Each result comes with its source file and section.
- Not yet: login (the API trusts the customer ID it receives), human approval of refunds, measured search quality, live demo.

## Stack

Python, FastAPI, LangGraph, Gemini (via LangChain `init_chat_model`), Pydantic structured output, PostgreSQL 16 with pgvector, bge-m3 embeddings (via Ollama), Docker Compose.

## Run locally

Needs Docker Desktop, [Ollama](https://ollama.com) and a Gemini API key.

1. Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
2. Download the embedding model:

```bash
ollama pull bge-m3
```

3. Start everything:

```bash
docker compose up -d --build
```

4. Load the policies. Run this again when a policy file changes:

```bash
docker compose exec api python -m src.tools.policy_store
```

Postgres is on port 5433 of your machine, so it does not clash with a local Postgres on 5432.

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