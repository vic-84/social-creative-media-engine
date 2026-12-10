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
| `production` | opcional: cinematic (defecto), explainer, cartoon, ai_video, product, carousel, classic |
| `output` | opcional: vertical (1080×1920, defecto), portrait, square, landscape |
| `scenes` | 1–40; `seconds` entero 4–30; `title` 1–75; `narration` legible (≤ 3 palabras/s y ≤ 24 caracteres/s) |
| `motion` | maestro: zoom_in, zoom_out, still; la app actual acepta además pan_left y pan_right |
| `language` | opcional, raíz o escena: `es-MX` o `en-US`. SCME lo toma de `idioma`; otro idioma es un error |
| `visual` | opcional: `file`, `ai_video`, diagramas (`steps`, `compare`, `focus` con `labels`), biblioteca, `3d_planet`, `3d_cartoon`, `3d_product` |
| `image_generation` | `flux` o `continuity` (con `reference_scene` anterior); sin `image`; describe en `visual_description` |
| `animation_*`, `narration_*`, `caption_*`, `image_seed` | opcionales; los valores admitidos están en `CHOICES` del adaptador |
| `image` | nombre de archivo **sin ruta**, JPG/JPEG/PNG/MP4, que exista en la carpeta elegida al importar |
| `visual_description` | ≤ 2000 caracteres |

Área visual de la plantilla 1080×1200 dentro de la salida 1080×1920: deja el sujeto en esa franja.

## Uso

```
python scripts/scme.py inkwave <proyecto> --style tech [--music] [--verify-import]
```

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
