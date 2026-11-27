from decimal import Decimal
from functools import lru_cache
from threading import RLock
from .db import connect

# Caché en memoria del proceso: apropiada para el prototipo de un solo proceso.
# En despliegues con múltiples procesos/instancias se necesitaría una estrategia compartida.
_product_cache = {}
_cache_lock = RLock()

def clear_cache():
    with _cache_lock:
        _product_cache.clear()

def _fetch_one(cur, sku):
    cur.execute(
        "SELECT sku, name, price FROM products WHERE sku = %s",
        (sku,)
    )
    row = cur.fetchone()
    if row is None:
        raise ValueError(f"Producto no encontrado: {sku}")
    return row

def generate_receipt(mode: str, skus: list[str]):
    if mode not in {"M0", "M1", "M2", "M3"}:
        raise ValueError("Modo no válido. Use M0, M1, M2 o M3.")

    with connect() as conn:
        with conn.cursor() as cur:
            if mode == "M0":
                # Línea base: una consulta por cada línea del comprobante.
                products = [_fetch_one(cur, sku) for sku in skus]

            elif mode in {"M1", "M2"}:
                # Una consulta agrupada para recuperar todos los productos.
                cur.execute(
                    "SELECT sku, name, price FROM products WHERE sku = ANY(%s)",
                    (list(set(skus)),)
                )
                found = {row["sku"]: row for row in cur.fetchall()}
                missing = [sku for sku in set(skus) if sku not in found]
                if missing:
                    raise ValueError(f"Productos no encontrados: {missing[:5]}")
                products = [found[sku] for sku in skus]

            else:  # M3
                # Consulta agrupada con caché en memoria.
                unique_skus = list(set(skus))
                found = {}
                missing = []
                with _cache_lock:
                    for sku in unique_skus:
                        if sku in _product_cache:
                            found[sku] = _product_cache[sku]
                        else:
                            missing.append(sku)

                if missing:
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT sku, name, price FROM products WHERE sku = ANY(%s)",
                            (missing,)
                        )
                        fetched = {row["sku"]: row for row in cur.fetchall()}
                    absent = [sku for sku in missing if sku not in fetched]
                    if absent:
                        raise ValueError(f"Productos no encontrados: {absent[:5]}")
                    with _cache_lock:
                        _product_cache.update(fetched)
                    found.update(fetched)

                products = [found[sku] for sku in skus]

    total = sum((Decimal(str(p["price"])) for p in products), Decimal("0.00"))
    return {
        "mode": mode,
        "lines": len(skus),
        "total": str(total.quantize(Decimal("0.01"))),
        "items": len(products)
    }
