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

### 5. `test_tools.py` did not test any tools
- **Symptom:** the file name suggested tool tests, but no tool was ever called.
- **Cause:** both tests in the file called `triage_node`. The name came from the generated scaffold.
- **Fix:** renamed it to `tests/test_triage.py` so the name says what it tests.

### 6. The graph tests could not run
- **Symptom:** `pytest` failed both graph tests with "async def functions are not natively supported", plus warnings about the unknown `asyncio_mode` option.
- **Cause:** `pytest-asyncio` was listed only under the optional `dev` extra, and a plain `uv sync` does not install extras. `pytest` had also been added to the main `dependencies`, so a test tool would ship to production.
- **Fix:** installed the extra with `uv sync --extra dev` and removed `pytest` from the main dependencies. All async tests now run.

### 7. `get_llm()` read a setting that does not exist
- **Symptom:** calling `get_llm()` raised `AttributeError: 'Settings' object has no attribute 'llm_provider'`.
- **Cause:** `src/llm.py` used `settings.llm_provider`, but `src/config.py` defines the field as `model_provider`.
- **Fix:** used the same name, `model_provider`, in both files.

### 8. Compiled `.pyc` files were tracked by git
- **Symptom:** `git status` showed `__pycache__/*.pyc` files as modified after every test run (41 files).
- **Cause:** `.gitignore` had no `__pycache__/` rule, so the first commit included them.
- **Fix:** added `__pycache__/` to `.gitignore` and untracked the files with `git rm -r --cached` (they stay on disk).

### 9. The Gemini key was loaded but never used
- **Symptom:** the LLM worked in a VS Code notebook but failed from the terminal, pytest and the API with "API key required for Gemini Developer API".
- **Cause:** pydantic-settings reads `GEMINI_API_KEY` from `.env` into `settings.gemini_api_key` but does not set an environment variable, and `get_llm()` never passed the key to `init_chat_model`. VS Code's Jupyter loads `.env` into the kernel environment, which hid the bug.
- **Fix:** `get_llm()` now passes `api_key=settings.gemini_api_key` to `init_chat_model`.

### 10. `.env.example` described the wrong provider
- **Symptom:** a new clone would set up `OPENAI_API_KEY` and `gpt-4o-mini`, which the app does not use.
- **Cause:** `.env.example` was left over from the scaffold after the switch to Gemini.
- **Fix:** replaced them with `GEMINI_API_KEY=` and `MODEL_NAME=gemini-3.5-flash-lite`. An empty `MODEL_NAME=` would have overridden the default in `config.py` with an empty string.

### 11. A missing API key crashed the graph instead of falling back
- **Symptom:** with no Gemini key (as in CI), both graph tests failed with a pydantic validation error, even though the evaluation reported 0 fallbacks.
- **Cause:** in `llm_triage_node`, the model was created before the `try` block. The error happened during creation, not during the call, so it skipped the keyword fallback.
- **Fix:** model creation now has its own `try`. A configuration error goes straight to the keyword fallback without retrying, since retrying can't fix a missing key. Call and parsing errors still retry once. The graph tests now mock triage, so CI needs no API key.

### 12. The policy reply leaked the system prompt and internal data
- **Symptom:** the customer's reply started with the full `POLICY_SYSTEM_PROMPT`, followed by internal lines: `Intent: ...`, `Order context: ...` and the raw `Policy context: ...` excerpts.
- **Cause:** in `src/agent/nodes/policy.py`, `policy_node` built `response` by joining the system prompt and the internal state with the customer sentence. A system prompt is input for the model, but here it was sent as output to the customer. The test only checked that `response` was not empty, so it passed.
- **Fix:** `response` now holds only the customer-facing sentence. `policy_context` stays in the graph state for later steps. Removed the unused `POLICY_SYSTEM_PROMPT` import (ruff F401). `test_graph_runs_triage_then_policy` now asserts that the prompt and `"Intent:"` are not in the response; it fails if the leak comes back.