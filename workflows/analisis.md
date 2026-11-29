# Flujo · Análisis de métricas

1. Pide el CSV exportado (Insights, Meta Business Suite, Metricool) o llena `templates/metricas.csv`; columna `fuente` = insights/manual/fixture.
2. `python scripts/scme.py metrics datos.csv --corte 24h --out informe.json` (y luego `--corte 7d`).
3. Lee el informe: tasas por 1 000 alcanzados, retención media, comparaciones solo a la misma edad y objetivo, nivel `observacion` si n < 3.
4. Aprendizaje (M30): `python scripts/scme.py learn informe.json --project <p>` crea propuestas; ninguna se aplica sin aprobación. Datos fixture se rechazan.
5. Recomienda la siguiente prueba de una sola variable.
