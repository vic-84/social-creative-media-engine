---
id: M09
name: Control de calidad
version: 1.0.0
depends: [M19, M29, M36, M41]
modes: [completo, guion, imagenes, animaciones, edicion, video, carrusel, analisis]
implementation: scripts/scme/validate.py
test: tests/test_validate.py
---
# M09 · Control de calidad

**Propósito.** Revisar la pieza en cinco frentes —factual, narrativo, visual, técnico y archivos— antes de entregarla.

**Entradas.** `plan.json`, `research.json`, `brief.json`, `manifest.json`, archivos de `deliverables/`, informe de voz (M41).

**Salidas.** `qa.json`: `checks[]` con `area`, `check`, `status` (ok, aviso, error, revision_humana), `evidence`; resumen y lista de correcciones.

**Dependencias.** M19 (narrativa), M29 (derechos), M36 (continuidad), M41 (voz), T10 (archivos).

**Activación.** Siempre antes de entregar y después de cada corrección.

**Procedimiento.**
1. **Factual:** cada afirmación de hecho con fuente; estimaciones y recreaciones etiquetadas.
2. **Narrativo:** M19 (promesa cumplida, gancho específico, CTA congruente).
3. **Visual:** continuidad de sujetos y paleta (M36), texto dentro del margen seguro, legibilidad a tamaño teléfono, sin logos ajenos.
4. **Técnico:** dimensiones, duración, fps, audio presente, niveles (`scme.py validate-deliverables`).
5. **Archivos:** existen, hash coincide, manifest completo, procedencia y licencia.
6. Revisión independiente: si hay subagentes, `scme-revisor-guion` (guion) y `scme-revisor-visual` (imágenes y fotogramas) revisan con ojos frescos; sus dictámenes entran al informe. Bloquean la entrega: guion con `cambios`, dictamen de guion mal formado o de una versión anterior del guion, e imagen `regenerar`. Corrige y vuelve a pasar el revisor; no edites su dictamen.
7. Lo que solo un humano puede juzgar (estética, tono, verdad de un pedido) queda `revision_humana` con lo que hay que mirar: primer cuadro, punto de giro y resultado en el teléfono.

**Fallback.** Si un chequeo automático no puede ejecutarse (falta FFprobe), queda `revision_humana` con el motivo, nunca `ok`.

**Validación.** Ningún `error` abierto al entregar; los `aviso` se reportan.

**Prueba.** `tests/test_validate.py`.
