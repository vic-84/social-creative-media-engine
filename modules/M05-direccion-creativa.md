---
id: M05
name: Dirección creativa
version: 1.0.0
depends: [M03, M33, M37]
modes: [completo, imagenes, animaciones, video, carrusel]
implementation: scripts/scme/consistency.py
test: tests/test_consistency.py
---
# M05 · Dirección creativa

**Propósito.** Fijar el brief visual de la pieza —estilo, paleta, composición, storyboard y continuidad— antes de generar recursos.

**Entradas.** `plan.json`, estilo elegido (M33), lenguaje artístico (M37), perfil de marca (M23), referencias del usuario.

**Salidas.** `brief.json` (plantilla `templates/brief.md`): `style_id`, `palette[]` (hex), `typography`, `composition_rules`, `subjects[]` (descripción fija de cada sujeto recurrente), `settings[]`, `storyboard[]` (una fila por escena: encuadre, sujeto, acción, texto, transición), `continuity_bible` (M36), `do_not[]` (ej. no logos ajenos, no assets oficiales de videojuegos).

**Dependencias.** M33, M37; alimenta M06, M21, M22, M34–M38.

**Activación.** Siempre que se generen o compongan imágenes, animaciones o carruseles.

**Procedimiento.**
1. Elegir estilo con M33 y declarar por qué encaja con el tema y el público.
2. Paleta de 3–6 colores con contraste suficiente para texto (WCAG ≥ 4,5:1 para rótulos sobre fondo).
3. Describir cada sujeto recurrente con rasgos fijos (forma, color, vestuario, proporción) para reutilizarlos en todos los prompts.
4. Storyboard por escena alineado con la narración: qué se ve exactamente cuando se dice cada idea.
5. Reservar el margen seguro para texto y botones de la app.

**Fallback.** Sin referencias: brief a partir del catálogo y la marca, marcado `provisional` para aprobación.

**Validación.** `scme.py check-consistency brief.json plan.json`: cada escena tiene fila de storyboard, cada sujeto citado existe en la biblia, paleta en hex válido, contraste de texto calculado.

**Prueba.** `tests/test_consistency.py`.
