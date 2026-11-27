import os
import psycopg2
from psycopg2.extras import execute_values

DB = os.getenv(
    "DATABASE_URL",
    "postgresql://ventas_user:ventas_pass@localhost:5432/ventas"
)

def main():
    conn = psycopg2.connect(DB)
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE products RESTART IDENTITY")
                rows = [
                    (f"SKU-{i:06d}", f"Producto {i}", round(1 + (i % 10000) / 100, 2))
                    for i in range(1, 200001)
                ]
                execute_values(
                    cur,
                    "INSERT INTO products (sku, name, price) VALUES %s",
                    rows,
                    page_size=10000
                )
        print("Carga finalizada: 200 000 productos.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
