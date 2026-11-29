---
id: M07
name: Producción audiovisual
version: 1.0.0
depends: [M03, M04, M06, M26, M34]
modes: [completo, edicion, video, animaciones, carrusel]
implementation: scripts/scme/render.py
test: tests/test_render.py
---
# M07 · Producción audiovisual

**Propósito.** Montar la pieza final —imagen o clip por escena, narración, subtítulos, movimiento y sonido— y exportarla verificada, o entregar un paquete parcial con estado explícito.

**Entradas.** `plan.json`, recursos por escena (`assets/`), audios (`audio/`), técnica de movimiento por escena (M34), motor detectado (FFmpeg).

**Salidas.** `renders/scene-NN.mp4`, `deliverables/<slug>.mp4` (1080×1920, H.264, AAC, 30 fps), `deliverables/<slug>.srt`, entradas en manifest y checkpoint; carruseles: `deliverables/slide-NN.png` (`scme.py carousel`).

**Dependencias.** M03, M04, M06, M34; M26 (inventario), M09/T10 (validación), T04 (checkpoints).

**Activación.** Modos completo, edición, video, carrusel; siempre que haya recursos y motor.

**Procedimiento.**
1. `scme.py render-reel <proyecto>`: por escena, ajustar el recurso a 1080×1920 (cover + recorte centrado), aplicar el movimiento declarado (`zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `still`, o clip real), mezclar narración, escribir SRT con los tiempos reales.
2. Checkpoint por escena con hash; `--resume` omite escenas válidas.
3. Concatenar, normalizar audio (loudnorm a −14 LUFS integrado como referencia de redes), exportar MP4.
4. Respetar el sonido real útil (film, prensa, ambiente) cuando el usuario aporta clips.
5. Dejar completar movimientos que revelan (retirar el film, giros).

**Fallback.** Sin FFmpeg: paquete parcial (`plan.json`, recursos, SRT, guía de montaje para Edits/CapCut/Premiere) con `status: paquete_parcial`. Sin audio: video con rótulos y silencio marcado. Un movimiento de cámara sobre imagen fija se registra como `camera_move_on_still`.

**Validación.** `validate-deliverables`: MP4 existe, 1080×1920, duración = suma de escenas (± 0,25 s), pista de audio presente si hay narración, SRT con el mismo número de bloques que escenas narradas.

**Prueba.** `tests/test_render.py` (real con FFmpeg y fixtures sintéticos).
