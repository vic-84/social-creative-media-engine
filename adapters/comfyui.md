# Adaptador · ComfyUI local

- Servidor: `SCME_COMFYUI_URL` (defecto `http://127.0.0.1:8188`). SCME **no** lo inicia: si está apagado, `detect` lo marca `detectado_no_iniciado` y el agente pregunta al usuario si autoriza encenderlo (p. ej. `run_nvidia_gpu.bat` de la instalación portable).
- Flujo API: CheckpointLoaderSimple → CLIPTextEncode (positivo y negativo) → latente → KSampler → VAEDecode → SaveImage; descarga con `/view`.
- Perfiles: checkpoints Flux → `EmptySD3LatentImage`, cfg 1, sin negativo; *schnell* 4 pasos, otros Flux 20. Resto (SD/SDXL) → `EmptyLatentImage`, cfg 7, 25 pasos, negativo de `prompts.py`.
- 9:16 se genera a 864×1536 y se escala/recorta a 1080×1920 con Lanczos; el manifest guarda `resized_from`.
- Cada imagen registra modelo, semilla, prompt y «verificar licencia del modelo».
- Costo 0 (local); igual pasa por `budget.charge` para dejar trazabilidad.
