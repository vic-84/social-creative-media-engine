---
id: M11
name: Métricas y optimización
version: 1.0.0
depends: [M02]
modes: [completo, analisis, estrategia]
implementation: scripts/scme/metrics.py
test: tests/test_metrics.py
---
# M11 · Métricas y optimización

**Propósito.** Leer resultados reales y convertirlos en un informe comparable: alcance, retención, guardados, compartidos, seguidores y conversiones documentadas.

**Entradas.** CSV exportado por el usuario (Insights, Meta Business Suite, Metricool) o plantilla `templates/metricas.csv`; columna `fuente` = `insights`, `manual` o `fixture`; edad de la pieza al medir (`corte`: 24h, 7d).

**Salidas.** `metrics-report.json` y `.md`: por pieza y plataforma, tasas por 1 000 alcanzados (seguidores, guardados, compartidos, comentarios), tiempo medio vs duración, cotizaciones reales; comparaciones solo entre piezas con el mismo `corte` y objetivo; recomendaciones con nivel de evidencia.

**Dependencias.** M02 (objetivos y pruebas); alimenta M30.

**Activación.** Modo análisis; al cerrar una prueba A/B; cuando el usuario comparte Insights.

**Procedimiento.**
1. `scme.py metrics <csv> [--corte 24h]`.
2. Instagram y Facebook se procesan por separado; nunca se suman.
3. Comparar a edades equivalentes (24 h con 24 h, 7 d con 7 d); una pieza sin el corte no entra en la comparación.
   Lee `<métrica>_24h`/`_7d` (y `tiempo_medio_24h_seg`), likes, retención reportada y alcance de no seguidores; identifica por `id`. Una columna con corte que no reconoce se avisa.
4. Con n < 3 piezas por grupo, el informe dice «observación», no «tendencia».
5. Datos `fixture` llevan la etiqueta en el informe; nunca alimentan el aprendizaje (M30).
6. Horarios: si no hay «Momentos de más actividad» con período y zona horaria, el calendario sigue siendo experimental.

**Fallback.** Sin datos: plantilla vacía y lista de qué capturar a las 24 h y 7 d.

**Validación.** Números no negativos, alcance > 0 para calcular tasas, `corte` válido, plataforma declarada.

**Prueba.** `tests/test_metrics.py` (fixture identificado).
