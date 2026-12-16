# Architecture

## Services
- api: FastAPI app on port 8000
- db: Postgres 16, tables created by data/init_db.sql

## Database tables
- users: one row per user (id, email, full_name)
- orders: one row per customer order (id, user_id, status, created_at, shipping_address)
- transactions: one row per order transaction (id, order_id, amount, status, created_at)

## Relationships
- users 1 -> many orders (order.user_id)
- orders 1 -> many transactions (transactions.order_id)

## Known bugs (found and fixed)

### 1. Compose volume paths pointed outside the project
- **Symptom:** Postgres started but `\dt` showed no tables.
- **Cause:** `docker-compose.yml` used `../data/...`, written for when the file lived in a `docker/` folder. From the repo root, `../data` points outside the project, so `init_db.sql` was never mounted and never ran.
- **Fix:** changed both paths to `./data/...`, then `docker compose down -v` and `up -d` so Postgres ran the init script on an empty volume.

### 2. Policy search required an OpenAI key it never used
- **Symptom:** `POST /chat` returned 500 with `RuntimeError: OPENAI_API_KEY is required to create policy embeddings.`
- **Cause:** `src/tools/vector_store.py` checked for `OPENAI_API_KEY`, but the collection uses Chroma's local `DefaultEmbeddingFunction` (all-MiniLM-L6-v2). The check blocked every search with no key.
- **Fix:** removed the check.

### 3. Unpinned `tokenizers` broke Chroma's embedding model
- **Symptom:** `POST /chat` returned 500 with `AttributeError: 'tokenizers.Tokenizer' object has no attribute 'enable_truncation'`.
- **Cause:** chromadb allows any `tokenizers>=0.13.2`, so the image installed tokenizers 1.0.0, which no longer has `enable_truncation`.
- **Fix:** pinned `tokenizers<1.0` in pyproject.toml and rebuilt with `docker compose up -d --build`.

### 4. Policies were never loaded into Chroma
- **Symptom:** `/chat` answered with "Policy context: No matching policy documents were found." even though `data/policies` had files.
- **Cause:** `src/tools/vector_store.py` only queried the collection. No code anywhere called `.add()` or `.upsert()`, so the Chroma collection stayed empty.
- **Fix:** added `load_policies()`, which upserts every file in `data/policies` (file name as id), and called it once at startup through FastAPI's `lifespan` in `src/api/main.py`. The startup log now shows "Loaded 2 policy files", and `/chat` returns the matching policy text.