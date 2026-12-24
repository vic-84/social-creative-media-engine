---
id: M27
name: Model Router
version: 1.0.0
depends: [M08, M28]
modes: [completo, imagenes, animaciones, video, edicion]
implementation: scripts/scme/router.py
test: tests/test_router.py
---
# M27 · Model Router

**Propósito.** Elegir el motor para cada tarea por capacidad, calidad, privacidad, costo y disponibilidad.

**Entradas.** Capacidad requerida (image, image_to_video, text_to_video, tts, transcription, render_3d, compose, edit_video), `tools.json` (M08), presupuesto (M28), sensibilidad del contenido.

**Salidas.** `route` = `{capability, engine, reason, cost, privacy (local/remoto), fallback_chain[], degraded}`; se escribe en `project.json → routes[]`.

**Dependencias.** M08, M28; aplica T02.

**Activación.** Antes de cada generación o render.

**Orden de preferencia.** 1) disponible localmente y gratuito → 2) incluido en el plan del usuario y autorizado → 3) de pago con autorización registrada. A igual costo: mayor calidad para la capacidad; contenido privado → solo local.

**Cadenas por capacidad (v1.0.0).**
| Capacidad | Cadena |
|---|---|
| image | comfyui_local → user_assets → pillow_compose → blender_render |
| render_3d | blender → pillow_compose (diagrama 2D) |
| image_to_video / text_to_video | ai_video_contract (no implementado) → blender (animación real) → ffmpeg camera_move_on_still |
| tts | sapi_local → guion de grabación |
| transcription | faster_whisper_local (modelo en caché) → texto pegado por el usuario |
| edit_video | ffmpeg → paquete parcial para editor manual |
| compose | pillow → paquete parcial |

**Procedimiento.** `scme.py route <capacidad> [--private] [--blender-scene <escena>]`; si el primero no está disponible se pasa al siguiente y se registra la degradación. En video, Blender solo cuenta si se indica una escena aplicable al contenido (voxel_build, orbit_object, exploded_view, planet_system); sin ella se salta con estado `sin_escena_aplicable` y el fallback honesto es `camera_move_on_still`.

**Salida a InkWave (opcional).** Si la pieza se monta en InkWave, la selección por escena la hace la app con sus reglas locales: SCME solo declara `engine_policy: "hybrid"` o `visual: "auto"` (ver `adapters/inkwave.md`) y conserva cualquier visual explícito. El motivo de cada elección vuelve en `--verify-import` (`engines`, `reasons`). Sin InkWave, esta cadena no cambia.

**Fallback.** Cadena agotada → `blocked` con lo que falta para desbloquear.

**Validación.** Nunca elige un motor `ausente`; nunca uno de pago sin autorización.

**Prueba.** `tests/test_router.py`.
