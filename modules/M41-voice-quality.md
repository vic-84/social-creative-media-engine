---
id: M41
name: Voice Quality Engine
version: 1.0.0
depends: [M04]
modes: [completo, edicion, video]
implementation: scripts/scme/voice_quality.py
test: tests/test_voice_quality.py
---
# M41 · Voice Quality Engine

**Propósito.** Evaluar claridad, ritmo, pausas, pronunciación, naturalidad y sincronía de una narración.

**Entradas.** Audio (WAV/MP3/M4A), texto esperado, segundos de la escena, transcripción (si hay motor).

**Salidas.** `quality-reports/<archivo>.json`: `duration`, `peak_db`, `mean_db` (FFmpeg volumedetect), `silences[]` (silencedetect), `words`, `words_per_second`, `fits_scene`, `transcript_match` (proporción de palabras esperadas encontradas si hay transcripción), `issues[]`, y `human_review[]` para naturalidad y pronunciación.

**Dependencias.** M04; usa los adaptadores FFmpeg y faster-whisper.

**Activación.** Después de cada grabación o síntesis y antes del montaje.

**Procedimiento.**
1. `scme.py voice quality <audio> --text "…" --seconds N`.
2. Señalar: picos > −1 dBFS (saturación), nivel medio muy bajo (< −35 dB), silencios > 2 s no marcados, > 3 palabras/s.
3. Con transcripción local, comparar con el texto esperado para detectar palabras omitidas o mal pronunciadas.
4. Naturalidad y entonación quedan para escucha humana.

**Fallback.** Sin FFmpeg: solo duración por cabecera WAV y estimación de palabras/s; el resto `revision_humana`.

**Validación.** El informe se genera con todos los campos o con la razón de su ausencia.

**Prueba.** `tests/test_voice_quality.py` (real con FFmpeg y audio SAPI si está disponible).


### Ampliación experimental de voz

Consulta [Voice Engine V2](../core/voice-v2.md) para el flujo alternativo, controles efectivos, consentimiento, exportación y recuperación. Se mantienen los comandos anteriores.
