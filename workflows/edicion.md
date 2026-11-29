# Flujo · Edición (material existente)

1. Inventario: `asset add` de cada clip/foto con escena y permisos; `asset verify`.
2. Plan con escenas que apuntan a esos recursos; `validate-plan`.
3. Voz: propia (`audio/scene-NN.wav`) o sintética (`tts --plan`); `voice quality` por archivo.
4. `render-reel` (conserva sonido real con `keep_source_audio: true` en la escena).
5. `validate-deliverables` y revisión en teléfono: primer cuadro, punto de giro, resultado.
6. Sin FFmpeg: paquete parcial con plan, SRT y guía de cortes para Edits/CapCut/Premiere (H.264 + AAC, 1080×1920).
