# Adaptadores (M08)

Cada adaptador es independiente: el núcleo de SCME funciona sin ninguno. `python scripts/scme.py detect` informa el estado real en cada máquina; esta tabla describe el contrato, no lo instalado.

| Adaptador | Código | Capacidades | Costo | Estado en v1.0.0 | Contrato |
|---|---|---|---|---|---|
| FFmpeg / FFprobe | `scripts/scme/adapters/ffmpeg.py` | montaje, Ken Burns, paneo, plano fijo, recorte de clips, secuencias, concatenación, loudnorm, subtítulos, análisis de audio | local | implementado | `ffmpeg.md` |
| Blender (headless) | `adapters/blender.py` + `blender_scenes.py` | render 3D, voxel animado, órbita, dolly, vista explotada/ensamblaje, sistema planetario | local | implementado | `blender.md` |
| ComfyUI local | `adapters/comfyui.py` | imagen por escena (Flux u otros checkpoints instalados) | local | implementado; requiere servidor encendido | `comfyui.md` |
| Pillow | `carousel.py`, `platforms.py` | carruseles, composición gráfica de respaldo, reencuadre | local | implementado | — |
| Windows SAPI | `adapters/sapi_tts.py` | voz sintética genérica con rate/volume/SSML | local | implementado (solo Windows) | `voice-engines.md` |
| faster-whisper | `adapters/whisper_local.py` | transcripción local con modelos ya descargados | local | implementado | `voice-engines.md` |
| InkWave Reel Studio | `adapters/inkwave.py` | paquete `inkwave-1` y verificación de importación en solo lectura | local | implementado (opcional) | `inkwave.md` |
| Video IA (T2V / I2V) | `router.py` (cadena) | clips generados | variable | contrato, sin motor | `ai-video.md` |
| HyperFrames, Photoshop, Affinity, Illustrator, Edits, Metricool, Insights, ChatGPT | — | edición manual, motion graphics, métricas | variable | manual / contrato | `manual-tools.md` |
| Publicación | `approvals.py` | — | — | bloqueado por diseño (R13) | `publication.md` |
| Agentes (Claude Code, Codex, ChatGPT) | — | invocación de la skill | — | ver | `agents.md` |

## Reglas comunes

1. `detect()` antes de usar; estado `disponible` solo si el motor respondió.
2. Sin instalaciones, descargas de modelos, inicios de sesión ni gastos sin autorización explícita.
3. Cada operación registra motor, versión, parámetros y resultado en `logs/production.jsonl` (sin secretos).
4. Si el motor falla: error claro (T03), reintentos limitados para fallos transitorios y fallback declarado (T02).
5. Variables opcionales: `SCME_FFMPEG`, `SCME_FFPROBE`, `SCME_BLENDER`, `SCME_COMFYUI_URL`, `SCME_COMFYUI_DIR`, `SCME_INKWAVE_DIR`, `SCME_PRIVATE_DIR`.
