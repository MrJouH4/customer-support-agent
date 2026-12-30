CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES users(id),
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    shipping_address TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(id),
    amount NUMERIC(10, 2) NOT NULL,
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS refund_requests (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id TEXT NOT NULL UNIQUE REFERENCES orders(id),
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS policy_chunks (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source TEXT NOT NULL,
    policy_type TEXT NOT NULL,
    language TEXT NOT NULL,
    section TEXT NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(1024) NOT NULL,
    UNIQUE (source, section)
);

ALTER TABLE policy_chunks ADD COLUMN IF NOT EXISTS search_text TSVECTOR
    GENERATED ALWAYS AS (
        CASE language
            WHEN 'ar' THEN to_tsvector('arabic', content)
            ELSE to_tsvector('english', content)
        END
    ) STORED;

CREATE INDEX IF NOT EXISTS policy_chunks_search_idx
    ON policy_chunks USING gin (search_text);

CREATE INDEX IF NOT EXISTS policy_chunks_embedding_idx
    ON policy_chunks USING hnsw (embedding vector_cosine_ops); 

INSERT INTO users (id, email, full_name) VALUES
    ('user-001', 'alex@example.com', 'Alex Morgan'),
    ('user-002', 'sam@example.com', 'Sam Lee')
ON CONFLICT (id) DO NOTHING;

INSERT INTO orders (id, user_id, status, shipping_address) VALUES
    ('order-1001', 'user-001', 'shipped', '100 Example Street'),
    ('order-1002', 'user-002', 'processing', '200 Example Avenue')
ON CONFLICT (id) DO NOTHING;

INSERT INTO transactions (id, order_id, amount, status) VALUES
    ('txn-5001', 'order-1001', 49.99, 'paid'),
    ('txn-5002', 'order-1002', 19.50, 'paid')
ON CONFLICT (id) DO NOTHING;
