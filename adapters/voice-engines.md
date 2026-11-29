# Adaptadores de voz

## Windows SAPI (voz sintética genérica)

- `python scripts/scme.py tts --text "…" --out a.wav [--voice "Microsoft Sabina Desktop"]` o `--plan plan.json --project <p> [--adaptive]` (una pista por escena, estilo por rol con `styles/voice-styles.json → role_map_example`).
- Controles reales: `rate` (−10…10), `volume` (0–100), SSML `<break>` (de «/» y «[acción]») y `<prosody pitch>` (algunas voces lo ignoran).
- WAV 44,1 kHz 16 bits mono; la duración real se mide y se compara con la escena.
- Voces del sistema: genéricas, no imitan a nadie.

## faster-whisper (transcripción local)

- `python scripts/scme.py transcribe audio.wav --model small --out t.json`.
- Usa solo modelos ya presentes en la caché de Hugging Face (`local_files_only`); si no hay, se informa y no se descarga sin permiso.
- CPU int8 por compatibilidad.

## Otros motores TTS

Cualquier servicio remoto o neuronal requiere: permiso del usuario, revisión de costo (M28) y de privacidad; nunca subir grabaciones del usuario sin permiso para ese archivo y ese servicio. Clonación de voz: fuera de alcance de v1.0.0 (RV3, RV4).
