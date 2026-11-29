---
id: M37
name: Art Direction Engine
version: 1.0.0
depends: [M33]
modes: [completo, imagenes, animaciones, video, carrusel]
implementation: scripts/scme/consistency.py
test: tests/test_consistency.py
---
# M37 · Art Direction Engine

**Propósito.** Definir el lenguaje artístico de la pieza: color, textura, tipografía y jerarquía visual.

**Entradas.** Estilo (M33), marca (M23), plataforma, tema.

**Salidas.** `brief.art_direction` = `{color_strategy (análoga, complementaria, monocromática, acento único), texture, typography {title, body, sizes}, hierarchy (qué se ve primero, segundo, tercero), highlight_rule (una palabra resaltada cuando ayude), contrast_ratios}`.

**Dependencias.** M33; la usan M05, M06, carrusel y rótulos.

**Activación.** Toda pieza visual.

**Procedimiento.**
1. Protagonista grande, una idea por cuadro, una palabra resaltada como máximo por rótulo.
2. Contraste de texto ≥ 4,5:1 (se calcula en `check-consistency`).
3. Tipografía: una familia para títulos y otra (o la misma) para cuerpo; tamaños legibles en teléfono.
4. Textura acorde al estilo (grano documental, papel en acuarela, píxel limpio en voxel).
5. Jerarquía en carrusel: título → imagen → apoyo; misma posición del título en todas las láminas.

**Fallback.** Sin tipografías de marca: fuentes del sistema disponibles (detectadas) con licencia de uso local.

**Validación.** Contraste calculado para cada combinación texto/fondo; tamaños mínimos.

**Prueba.** `tests/test_consistency.py::test_contrast`.
