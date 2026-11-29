---
id: M22
name: Prompt Engine
version: 1.0.0
depends: [M05, M36]
modes: [completo, imagenes, animaciones, video, carrusel]
implementation: scripts/scme/prompts.py
test: tests/test_prompts.py
---
# M22 · Prompt Engine

**Propósito.** Escribir prompts por modelo con restricciones, continuidad y formato de salida, para que cada recurso respete el brief.

**Entradas.** `brief.json` (estilo, paleta, sujetos, biblia), escena, modelo destino (M27), dimensiones.

**Salidas.** `prompts.json`: por escena y motor `positive`, `negative` (si el modelo lo usa), `width`, `height`, `seed`, `steps`, `notes`; para Blender, una especificación de escena JSON (`scripts/scme/adapters/blender_scenes.py`); para video, `motion_prompt`.

**Dependencias.** M05, M36; lo usan M06 y M21.

**Activación.** Antes de cualquier generación.

**Procedimiento.**
1. `scme.py prompts brief.json plan.json --engine flux` genera la base: sujeto + acción + entorno + estilo (descriptores del catálogo) + iluminación/cámara (M35) + paleta + restricciones.
2. Repetir textualmente los descriptores de sujetos recurrentes (biblia) en cada escena.
3. Adaptar al modelo: escribir `visual.prompt` en inglés (la descripción en español queda para humanos); Flux schnell funciona con lenguaje natural, sin prompt negativo y con 4 pasos, y casi no respeta negaciones: expresar restricciones en positivo («textless wordless clean illustration») y no usar descriptores que inviten rótulos (label, annotation, typography); modelos SD usan negativo; T2V necesita verbo de movimiento y duración.
4. Restricciones fijas: sin texto incrustado (salvo que se pida), sin logos ni marcas registradas, sin personas reales identificables, sin assets oficiales de videojuegos (estéticas «inspiradas en», con diseño original).
5. Guardar prompt y semilla en el manifest para reproducir.

**Fallback.** Modelo desconocido → prompt en lenguaje natural genérico, marcado `no_optimizado`.

**Validación.** `test_prompts.py`: los descriptores de cada sujeto aparecen en todas las escenas donde participa; dimensiones múltiplos de 8; restricciones presentes.

**Prueba.** `tests/test_prompts.py`.
