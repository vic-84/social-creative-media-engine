---
id: M36
name: Visual Consistency Engine
version: 1.0.0
depends: [M05]
modes: [completo, imagenes, animaciones, video, carrusel]
implementation: scripts/scme/consistency.py
test: tests/test_consistency.py
---
# M36 · Visual Consistency Engine

**Propósito.** Mantener una biblia visual y controlar la continuidad de sujetos, objetos y escenarios entre escenas.

**Entradas.** `brief.json → subjects[], settings[], palette`, prompts (M22), recursos generados.

**Salidas.** `brief.continuity_bible` = `{subjects: {id: {descriptors[], reference_asset, seed}}, settings: {...}, palette, lighting}` y `continuity.json` con revisión por escena (`subject_ok`, `palette_ok`, `notes`).

**Dependencias.** M05; la usan M06, M21, M22, M09.

**Activación.** Piezas con sujetos o escenarios recurrentes.

**Procedimiento.**
1. Definir cada sujeto con 4–8 descriptores fijos y una imagen de referencia aprobada.
2. Reutilizar descriptores y, cuando el motor lo permita, la misma semilla o imagen de referencia.
3. Comprobar la paleta de cada recurso contra la del brief (`scme.py check-consistency --images`: distancia de color dominante).
4. Revisar a ojo lo que el script no puede: rasgos, proporciones, vestuario; marcar `revision_humana`.
5. No garantizar identidad exacta de un personaje entre imágenes generadas sin esa validación.

**Fallback.** Si un motor no mantiene al sujeto, reducir su protagonismo (planos de detalle, siluetas) o usar Blender con el mismo modelo 3D en todas las escenas.

**Validación.** Cada escena cita sujetos existentes; desviación de paleta por debajo del umbral o `aviso`.

**Prueba.** `tests/test_consistency.py`.
