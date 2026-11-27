import os, sys, time, csv, statistics
from pathlib import Path
import psycopg2
from app.receipt import generate_receipt, clear_cache

DB = os.getenv(
    "DATABASE_URL",
    "postgresql://ventas_user:ventas_pass@localhost:5432/ventas"
)
SIZES = [10, 100, 500, 1500]
MODES = ["M0", "M1", "M2", "M3"]
WARMUPS = 5
REPETITIONS = 30

def set_index(mode):
    conn = psycopg2.connect(DB)
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("DROP INDEX IF EXISTS idx_products_sku")
                if mode in {"M2", "M3"}:
                    cur.execute("CREATE INDEX idx_products_sku ON products(sku)")
    finally:
        conn.close()

def run():
    out = Path("results")
    out.mkdir(exist_ok=True)
    path = out / "raw_measurements.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["mode", "lines", "iteration", "elapsed_seconds"]
        )
        writer.writeheader()

        for mode in MODES:
            set_index(mode)
            for size in SIZES:
                clear_cache()
                skus = [f"SKU-{(i % 200000) + 1:06d}" for i in range(size)]

                for _ in range(WARMUPS):
                    generate_receipt(mode, skus)

                for iteration in range(1, REPETITIONS + 1):
                    start = time.perf_counter()
                    generate_receipt(mode, skus)
                    elapsed = time.perf_counter() - start
                    writer.writerow({
                        "mode": mode,
                        "lines": size,
                        "iteration": iteration,
                        "elapsed_seconds": f"{elapsed:.9f}"
                    })
                    f.flush()
                print(f"Finalizado: {mode}, {size} líneas")
    print(f"Mediciones guardadas en {path}")

if __name__ == "__main__":
    run()
