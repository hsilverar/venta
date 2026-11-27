# Sistema experimental de ventas: Python + PostgreSQL

Este repositorio es un **prototipo nuevo** para reproducir el diseño experimental del estudio. No es el sistema original de la organización ni demuestra por sí mismo los resultados del artículo.

## Requisitos
- Docker Desktop con Docker Compose.
- (Opcional, para ejecutar scripts localmente) Python 3.12.

## 1. Iniciar PostgreSQL y la API
```bash
docker compose up --build -d
```
API: http://localhost:8000  
Documentación interactiva: http://localhost:8000/docs

## 2. Cargar 200 000 productos
```bash
docker compose exec api python scripts/seed.py
```

## 3. Probar la API
```bash
curl http://localhost:8000/receipts/M0?lines=100
curl http://localhost:8000/receipts/M1?lines=100
curl http://localhost:8000/receipts/M2?lines=100
curl http://localhost:8000/receipts/M3?lines=100
```

## 4. Ejecutar el experimento
```bash
docker compose exec api python scripts/benchmark.py
docker compose exec api python scripts/analyze.py
```
Los archivos CSV se generan dentro del contenedor en `results/`. Para copiarlos al equipo:
```bash
docker cp ventas_api:/app/results ./results
```

## Diseño de las configuraciones
- **M0:** consulta individual por cada línea del comprobante.
- **M1:** agrupación de consultas en una sola consulta por comprobante.
- **M2:** M1 más índice sobre `products(sku)`.
- **M3:** M2 más caché en memoria del proceso.

El benchmark aplica cinco iteraciones de calentamiento descartadas y registra treinta mediciones por configuración y tamaño (10, 100, 500 y 1500 líneas).

## Consideraciones metodológicas importantes
1. Ejecutar las configuraciones en el mismo equipo y sin otras cargas relevantes.
2. No comparar resultados obtenidos con distinta versión de software o hardware.
3. El índice se elimina antes de M0/M1 y se crea para M2/M3.
4. M3 usa caché en memoria del proceso; las cinco iteraciones de calentamiento permiten poblarla antes de registrar tiempos.
5. El escenario es secuencial y de un solo cliente. No permite afirmar capacidad bajo concurrencia.
6. `p95` y especialmente `p99` son estimaciones inestables con solo 30 observaciones. Interpretarlas con cautela.
7. `analyze.py` calcula medianas, media, p95, p99 y pruebas U de Mann-Whitney. Los valores p no sustituyen el análisis del tamaño del efecto ni la relevancia operativa.
8. El análisis inicial no implementa todavía intervalos bootstrap. Deben añadirse antes de presentar intervalos de confianza en el artículo.
9. Los SKU usados por el benchmark son deterministas y cada comprobante contiene productos seleccionados de forma reproducible.
10. Antes de usar datos reales, adaptar el modelo, reglas de negocio, impuestos y validaciones al sistema que se desea representar.

## Limpieza
```bash
docker compose down
```
Para eliminar también los datos persistidos:
```bash
docker compose down -v
```
