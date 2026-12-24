---
id: M34
name: Animation Engine
version: 1.0.0
depends: [M33, M27, M08]
modes: [completo, animaciones, video, edicion]
implementation: scripts/scme/styles.py
test: tests/test_styles.py
---
# M34 · Animation Engine

**Propósito.** Elegir la técnica de movimiento y el motor por la necesidad de la escena y la disponibilidad real.

**Entradas.** Escena (qué debe moverse y por qué), estilo, `tools.json`, `animacion` de `project.json`.

**Salidas.** `scenes[].motion` = `{technique, kind (camera_move | real_animation | none), engine, purpose, params}`.

**Dependencias.** M33, M27, M08.

**Activación.** Toda escena de video.

**Catálogo.** `styles/animations.json` / `.md`: Ken Burns, parallax 2.5D, motion graphics, kinetic typography, character animation, frame-by-frame, stop motion, morphing, partículas, visualización científica, exploded view, whiteboard, data animation, animación 3D, voxel animado, image-to-video, text-to-video, lip sync, cámara orbital, cámara cinematográfica, ensamblaje, sin animación.

**Regla central.** Distinguir estilo estático de movimiento real. Un zoom o paneo sobre una imagen es `camera_move`; solo hay `real_animation` si un motor movió sujetos u objetos (Blender, video IA, frame-by-frame real). Nunca llamar «animación del personaje» a un zoom.

**Afinidad.** ciencia → 3D técnico/cinemático, visualización científica; historia → documental, óleo, Ken Burns; emoción → acuarela, parallax; tecnología → isométrico, motion graphics; producto → fotografía o 3D de producto, órbita; ficción → cartoon/anime/voxel con animación 3D.

**Motores v1.0.0.** FFmpeg: Ken Burns, paneos, fundidos, kinetic typography simple. Blender: animación 3D, órbita, exploded view, ensamblaje, voxel animado. IA de video: contrato (M21). Lip sync: bloqueado (sin motor).

**InkWave (opcional).** Al exportar a InkWave hay dos técnicas de `real_animation` sin archivo: `procedural_2d` (animación 2D programada con bloque `scene2d` versionado: plantilla, acción, cámara, parámetros y eventos; la cámara va dentro, por eso `motion` es `still`) y `3d_scene` (animación 3D programada con Blender). Elegir 2D para una relación causal que cubre una plantilla instalada, diagrama para pasos o comparación, Blender para volumen y mecánica, video IA para movimiento generativo y archivo propio para evidencia real.

**Fallback.** Técnica sin motor → la más cercana disponible, registrada en `degradations[]` con `kind` correcto.

**Validación.** `validate-plan`: cada escena con `motion.kind` coherente con la técnica (catálogo) y `purpose` no vacío.

**Prueba.** `tests/test_styles.py::test_animation_kinds`.
