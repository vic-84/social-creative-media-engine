---
id: M21
name: AI Video Engine
version: 1.0.0
depends: [M22, M27, M28, M06]
modes: [completo, animaciones, video]
implementation: scripts/scme/router.py
test: tests/test_router.py
---
# M21 · AI Video Engine

**Propósito.** Generar clips con modelos Text-to-Video o Image-to-Video cuando hay un motor real, comprobar cada clip y, si no hay motor, usar un fallback estático identificado.

**Entradas.** Prompt de movimiento por escena (M22), imagen de partida (I2V), duración, motor (M27), presupuesto (M28).

**Salidas.** `renders/ai/scene-NN.mp4` con manifest (`engine`, `model`, `seed`, `prompt`, `duration`, `fps`, `cost`), o degradación registrada `camera_move_on_still`.

**Dependencias.** M22, M27, M28, M06.

**Activación.** Animación `text_to_video` o `image_to_video` elegida en M34.

**Adaptadores.** Contrato en `adapters/ai-video.md`. v1.0.0 no incluye un motor T2V/I2V implementado: el detector busca nodos/modelos de video en ComfyUI y servicios configurados por el usuario; si no los hay, estado `contrato`.

**Procedimiento.**
1. Preferir motores locales; un servicio de pago requiere estimación y autorización (M28).
2. Generar clips cortos (2–6 s) y comprobar: duración, fps, artefactos, continuidad del sujeto con la biblia visual (M36).
3. Descartar clips con deformaciones; regenerar con otra semilla dentro del presupuesto.
4. Nunca sustituir un clip por una imagen sin decirlo.

**Fallback.** Movimiento de cámara sobre la imagen fija (Ken Burns / parallax con FFmpeg), registrado como `camera_move_on_still` en `degradations[]` y en el informe; animación real con Blender si la escena lo permite (M34).

**Validación.** Clip existe, duración > 0, fps declarado, sin presentarse como IA si es fallback.

**Prueba.** `tests/test_router.py::test_ai_video_fallback`.
