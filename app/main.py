from fastapi import FastAPI, HTTPException, Query
from .receipt import generate_receipt, clear_cache

app = FastAPI(
    title="Sistema experimental de ventas",
    description="Prototipo para evaluar estrategias M0, M1, M2 y M3.",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "API experimental de ventas", "docs": "/docs"}

@app.post("/cache/clear")
def cache_clear():
    clear_cache()
    return {"message": "Caché en memoria limpiada"}

@app.get("/receipts/{mode}")
def receipt(mode: str, lines: int = Query(default=100, ge=1, le=1500)):
    # Selección determinista de SKU para facilitar la repetibilidad.
    skus = [f"SKU-{(i % 200000) + 1:06d}" for i in range(lines)]
    try:
        return generate_receipt(mode.upper(), skus)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
