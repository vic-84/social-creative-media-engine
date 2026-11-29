---
id: M24
name: Content Repurposing
version: 1.0.0
depends: [M32, M29]
modes: [completo, estrategia, edicion, carrusel]
implementation: scripts/scme/platforms.py
test: tests/test_platforms.py
---
# M24 · Content Repurposing

**Propósito.** Derivar piezas por formato y plataforma a partir de una original, conservando contexto y derechos.

**Entradas.** Pieza aprobada (plan + recursos), plataformas destino, derechos de cada recurso (M29).

**Salidas.** `derivatives.json`: por derivado `source_piece`, `platform`, `format`, `aspect`, cambios (recorte, duración, texto), `rights_ok` y archivos en `deliverables/<plataforma>/`.

**Dependencias.** M32 (requisitos), M29 (derechos).

**Activación.** Cuando se pide la misma pieza en varias redes o formatos (Reel → carrusel, Reel → Story, Reel → Shorts).

**Derivaciones típicas.**
| Desde | Hacia | Qué cambia |
|---|---|---|
| Reel 9:16 | Story 9:16 | texto más corto, sticker/encuesta como sugerencia, sin hashtags largos |
| Reel 9:16 | Carrusel 4:5 | una idea por lámina con los fotogramas clave, texto ampliado |
| Reel 9:16 | Post 1:1 | fotograma de revelación + descripción |
| Reel | Facebook | mismo clip con texto que dé contexto a esa audiencia; métricas aparte |
| Reel | Shorts/TikTok | verificar duración máxima y zona segura propia |

**Procedimiento.** Reencuadrar sin cortar sujetos ni texto (`scme.py reframe`), reescribir el texto según la plataforma (M25), conservar créditos, no reutilizar material cuyo permiso era solo para una red.

**Fallback.** Si el reencuadre corta información esencial, proponer composición nueva (fondo extendido o layout con bandas) y declararlo.

**Validación.** Dimensiones según `references/platform-specs.md`; `rights_ok` verdadero para cada recurso.

**Prueba.** `tests/test_platforms.py::test_reframe`.
