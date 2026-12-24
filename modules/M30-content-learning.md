---
id: M30
name: Content Learning
version: 1.0.0
depends: [M11, M31]
modes: [completo, analisis, estrategia]
implementation: scripts/scme/metrics.py
test: tests/test_metrics.py
---
# M30 · Content Learning

**Propósito.** Actualizar recomendaciones a partir de métricas reales y correcciones aprobadas, con historial auditable.

**Entradas.** `metrics-report.json` (M11, solo `fuente` real), correcciones aprobadas por el usuario, `learnings.json` previo.

**Salidas.** `<private_dir>/learning/learnings.json` versionado: `rules[]` con `statement` (p. ej. «En gorras, abrir con el giro supera a abrir con la gorra fija en guardados/1 000»), `evidence` (piezas, cortes, valores), `n`, `confidence`, `status` (`observacion`, `patron`, `descartada`), `created`, `version`.

**Dependencias.** M11, M31.

**Activación.** Al cerrar una prueba o al recibir correcciones aprobadas.

**Procedimiento.**
1. `scme.py learn <proyecto> --from metrics-report.json` propone reglas; ninguna se aplica sin aprobación.
2. Datos `fixture` se rechazan para aprendizaje.
3. Una regla con n < 3 comparaciones es `observacion`; ≥ 3 consistentes, `patron`.
4. Si datos nuevos contradicen una regla, se baja de nivel o se descarta, con registro.
5. Las reglas aprobadas se consultan en M02 y M13 como sugerencias, no como leyes.

**Memoria entre publicaciones.** `scme.py resultados` (`scripts/scme/results.py`) guarda cada publicación por cuenta en `~/.scme/`, la analiza y muestra los hallazgos en `scme.py config`. Son sugerencias recalculadas con los datos vigentes, así que un hallazgo que deja de cumplirse desaparece solo. `learn` queda para pruebas A/B dentro de un proyecto. Prueba: `tests/test_results.py`.

**Fallback.** Sin métricas: no se aprende; se mantiene el plan experimental.

**Validación.** Cada regla tiene evidencia trazable a filas reales; historial no se reescribe.

**Prueba.** `tests/test_metrics.py::test_learning_rejects_fixture`.
