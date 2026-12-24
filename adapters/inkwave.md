# Adaptador opcional · InkWave Reel Studio (`inkwave-1`)

SCME no es una extensión de InkWave ni lo necesita. Este adaptador solo prepara un paquete que la app pueda importar y, si está instalada, lo comprueba con su propio validador sin modificar nada.

## Contrato (leído de la app instalada, `src/inkwave_studio/creator/prompt_import.py`)

| Campo | Regla |
|---|---|
| `format` | exactamente `inkwave-1` |
| `title` | texto de 1 a 75 caracteres |
| `duration` | entero ≥ 4; **igual a la suma** de `seconds` |
| `style` | `brand`, `warm` o `tech` (estilos del adaptador, no del catálogo artístico) |
| `music` | `true` / `false` |
| `production` | opcional: cinematic (defecto), explainer, cartoon, ai_video, product, carousel, animation3d (3d_scene por defecto), classic |
| `engine_policy` | opcional: `manual` (defecto) o `hybrid`: InkWave elige el motor de cada escena **sin** `visual` y guarda el motivo; un visual explícito nunca se cambia |
| `output` | opcional: vertical (1080×1920, defecto), portrait, square, landscape |
| `scenes` | 1–40; `seconds` entero 4–30; `title` 1–75; `narration` legible (≤ 3 palabras/s y ≤ 24 caracteres/s) |
| `motion` | maestro: zoom_in, zoom_out, still; la app actual acepta además pan_left y pan_right |
| `language` | opcional, raíz o escena: `es-MX` o `en-US`. SCME lo toma de `idioma`; otro idioma es un error |
| `visual` | opcional: `file`, `ai_video`, diagramas (`steps`, `compare`, `focus` con `labels`), biblioteca, `3d_planet`, `3d_cartoon`, `3d_product`, `procedural_2d`, `3d_scene` o `auto` (la app elige y explica) |
| `scene2d` | obligatorio con `procedural_2d`: `{version: 1, template, subject, action, camera, seed, params, cues}` (contrato `docs/CONTRATO-SCENE2D-V1.md` de la app). Sin `image`, `image_generation`, `image_seed`, `reference_scene` ni `animation_prompt`; `motion` siempre `still`. Una `version` mayor pide actualizar InkWave |
| `scene3d`, `scene3d_quality`, `scene3d_voice` | opcionales con `3d_scene`: objeto de escena (si falta, la app lo sugiere del texto), `fast`/`detail`, `true`/`false` |
| `image_generation` | `flux` o `continuity` (con `reference_scene` anterior); sin `image`; describe en `visual_description` |
| `animation_*`, `narration_*`, `caption_*`, `image_seed` | opcionales; los valores admitidos están en `CHOICES` del adaptador |
| `image` | nombre de archivo **sin ruta**, JPG/JPEG/PNG/MP4, que exista en la carpeta elegida al importar |
| `visual_description` | ≤ 2000 caracteres |

Área visual de la plantilla 1080×1200 dentro de la salida 1080×1920: deja el sujeto en esa franja.

## Uso

```
python scripts/scme.py inkwave <proyecto> --style tech [--music] [--verify-import]
```

- **JSON autónomo:** `--autonomo` cuando el usuario quiere que InkWave genere el video («dame el JSON», «que lo genere InkWave»). No pide imágenes, videos ni modelos: entrega solo el JSON. Usa FLUX para la imagen y LTX para el movimiento (`production` pasa a `ai_video`); avisa si el usuario pidió no usar FLUX y ofrece `steps`/`compare`/`focus`, biblioteca, `procedural_2d` o `3d_scene` sin modelos propios. Escribe `visual.prompt` (qué se ve) y `motion.prompt` (qué se mueve) en cada escena, y `continuity` para repetir personaje u objeto. Se detiene ante fotos o clips reales, diagramas sin `labels` y modelos `.glb`: no los inventa. Corrige los `avisos` del comando antes de entregar. No hagas renders de prueba salvo que los pidan.
- Selección híbrida: `--engine-policy hybrid` o `scenes[].inkwave = {"visual": "auto"}`. Reglas de la app (locales, sin IA): archivo propio → evidencia real; relación causal cubierta por una plantilla 2D → `procedural_2d`; pasos o comparación → diagrama; volumen o mecánica → `3d_scene`; movimiento generativo → `ai_video` con FLUX; si nada aplica → `card`. `--verify-import` devuelve `engines` y `reasons` por escena. La réplica `validate_package` no decide el motor: solo comprueba el archivo, si lo hay.
- Opciones: `--production`, `--output`, `--language` y `--generate-missing flux` (solo escenas `kind: generada` sin archivo; nunca fotos, clips reales ni diagramas científicos).
- Campos propios de la app por escena: `scenes[].inkwave` en `plan.json`, p. ej. `{"visual": "ai_video", "animation_quality": "detail"}`. Un campo desconocido detiene la exportación.
- FLUX, LTX, RIFE y Real-ESRGAN los ejecuta InkWave: que el JSON importe no prueba que el motor genere bien.
- Crea `<proyecto>/inkwave/inkwave-1.json` y copia los recursos con nombres `NN-rol.ext` en la misma carpeta.
- `validate_package` replica el contrato para validar sin la app.
- `--verify-import` ejecuta `import_prompt` de la app con su Python 3.13 (`py -3.13 -B`, `PYTHONDONTWRITEBYTECODE=1`): no escribe bytecode ni archivos y no abre la interfaz. El resultado (`ok`, escenas, duración, movimientos) es la evidencia de compatibilidad.
- La exportación a MP4 dentro de InkWave y su Voice Studio son de la app; SCME no los automatiza. Para voz propia, prepara la guía de grabación; para voz sintética, entrega `audio/scene-NN.wav`.

Antes de cambiar este contrato, vuelve a leer `prompt_import.py` de la versión instalada: el formato puede evolucionar.


### Ampliación experimental de voz

Consulta [Voice Engine V2](../core/voice-v2.md) para el flujo alternativo, controles efectivos, consentimiento, exportación y recuperación. Se mantienen los comandos anteriores.
