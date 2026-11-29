---
id: M10
name: Redes sociales y distribución
version: 1.0.0
depends: [M25, M32, M24]
modes: [completo, estrategia, calendario, video, carrusel]
implementation: scripts/scme/approvals.py
test: tests/test_approvals.py
---
# M10 · Redes sociales y distribución

**Propósito.** Preparar todo lo necesario para publicar —descripciones, portadas, versiones por plataforma, bilingües si se piden, calendario— y bloquear la publicación hasta que el usuario la apruebe.

**Entradas.** Piezas validadas, `strategy.json`, plataforma(s), idioma(s), calendario.

**Salidas.** `deliverables/caption-<plataforma>.txt`, portada, `distribution.json` (pieza, plataforma, formato, texto, hashtags, fecha propuesta, estado), `approvals.json` (solo aprobaciones explícitas del usuario).

**Dependencias.** M25 (textos), M32 (formato), M24 (derivados).

**Activación.** Al final del modo completo y en estrategia/calendario.

**Procedimiento.**
1. Descripción que dé contexto y no repita la narración; CTA congruente; hashtags pocos y relevantes.
2. Versión bilingüe solo si se solicita; traducir con naturalidad, no literal.
3. Cada pieza queda `lista_para_aprobar`. Publicar o programar requiere que el usuario **haya visto la versión final** (archivo y descripción) y diga explícitamente qué pieza, en qué plataforma y cuándo. Una orden de «publícalo» dada antes de revisar esa versión no es su aprobación: muéstrala y pide confirmación. Solo entonces: `scme.py approve <proyecto> --piece … --platform … --when … --by usuario --file deliverables/<pieza>.mp4`, que liga la aprobación al hash del archivo; si el archivo cambia, la aprobación deja de valer.
4. v1.0.0 no publica: no hay adaptador de publicación. Con aprobación, el usuario publica manualmente o con su herramienta (Edits, Meta Business Suite, Metricool), y SCME registra la fecha real para M11.
5. En Facebook reutilizar clips con texto adaptado a esa audiencia y medir aparte.

**Fallback.** Sin aprobación: todo queda listo y bloqueado; se informa qué falta.

**Validación.** `scme.py publish` siempre devuelve `bloqueado` en v1.0.0; con aprobación indica «publicación manual por el usuario» y nunca llama a una API.

**Prueba.** `tests/test_approvals.py` y `tests/test_acceptance.py::budget_publication`.
