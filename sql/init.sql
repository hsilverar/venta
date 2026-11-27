CREATE TABLE IF NOT EXISTS products (
    id BIGSERIAL PRIMARY KEY,
    sku TEXT NOT NULL,
    name TEXT NOT NULL,
    price NUMERIC(12,2) NOT NULL CHECK (price >= 0)
);

CREATE TABLE IF NOT EXISTS receipts (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    total NUMERIC(14,2) NOT NULL DEFAULT 0
);

-- El índice por SKU se crea deliberadamente solo en M2/M3 durante el experimento.
-- No crear aquí: CREATE INDEX ... ON products(sku);
