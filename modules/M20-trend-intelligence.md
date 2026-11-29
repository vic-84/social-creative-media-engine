---
id: M20
name: Trend Intelligence
version: 1.0.0
depends: [M01]
modes: [completo, investigar, estrategia]
implementation: scripts/scme/research.py
test: tests/test_research.py
---
# M20 · Trend Intelligence

**Propósito.** Identificar tendencias con fecha, evidencia, contexto y relevancia, sin inventar viralidad.

**Entradas.** Plataforma, nicho, fecha, acceso web, comparables (M01).

**Salidas.** `research.json → trends[]`: `name`, `platform`, `date_observed`, `evidence[]` (URL + qué se vio), `metric` observada (vistas públicas, número de piezas, audio en tendencia) o `null`, `relevance` (por qué sirve a este tema), `risk` (derechos de audio, caducidad), `confidence` (baja/media/alta).

**Dependencias.** M01.

**Activación.** Modo investigar/estrategia; completo cuando el usuario pide «lo que está funcionando» o algo de temporada.

**Procedimiento.**
1. Una tendencia necesita al menos dos evidencias independientes y fecha.
2. Comparar contra la mediana del perfil (sin fijados), no contra el máximo.
3. Adaptar la estructura, no copiar el contenido; los audios en tendencia tienen derechos (M29).
4. Las tendencias caducan: anotar fecha y revisar antes de publicar.
5. No afirmar que algo «es viral» sin una cifra pública fechada.

**Fallback.** Sin acceso web: no se reportan tendencias; se ofrecen formatos estables con evidencia del caso de referencia.

**Validación.** `validate-research`: cada tendencia con `date_observed`, ≥ 2 evidencias y `confidence`.

**Prueba.** `tests/test_research.py::test_trends`.
