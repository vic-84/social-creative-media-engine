---
id: M04
name: Voz y narración
version: 1.0.0
depends: [M03, M39]
modes: [completo, guion, video, edicion]
implementation: scripts/scme/adapters/sapi_tts.py
test: tests/test_tts.py
---
# M04 · Voz y narración

**Propósito.** Convertir la narración del guion en audio (voz propia grabada o sintética genérica) con la interpretación adecuada a cada escena, y medir sus tiempos reales.

**Entradas.** `plan.json` (narración por escena), `voz` (sintetica, propia, propia_mejorada, inteligente, ninguna), `estilo_voz` y mapa por escena (`styles/voice-styles.md`), perfil narrativo (M39), motor detectado.

**Salidas.** `audio/scene-NN.wav` por escena (sintética) o guía de grabación `audio/GRABAR.md` (propia), `audio/timings.json` con duración real por escena, y estado en `checkpoint.json`.

**Dependencias.** M03 (texto), M39 (preferencias), M41 (calidad), M08 (motor).

**Activación.** Toda pieza con narración. `voz=ninguna` → solo texto en pantalla y sonido real.

**Procedimiento.**
1. **Voz propia:** generar `GRABAR.md` con cada frase por separado, pausas marcadas y una nota de interpretación por escena (ej. gancho intrigante, contexto natural, problema serio, causas educativas, solución clara, conclusión reflexiva, CTA conversacional). Pedir tomas separadas por frase.
2. **Voz sintética genérica:** `scme.py tts --plan plan.json --out audio/` (SAPI local: Sabina es-MX por defecto). Velocidad y pausas se aplican solo si el motor las admite (SAPI: `rate`, SSML `<break>`); lo demás queda como instrucción de edición.
3. **Inteligente:** sintética para borradores y pruebas; propia cuando el contenido es testimonial o de marca personal (preguntar).
4. `scme.py fit-audio <proyecto>`: mide cada audio (FFprobe) y sube los segundos de escena (entero) si la narración no cabe; guarda la versión previa del plan y registra la decisión `origen: medido`. Nunca acelera ni recorta la voz; más de 30 s exige `long_scene_reason` o dividir la escena.
5. Mantener la identidad del narrador en toda la pieza; cambiar solo la interpretación.

**Fallback.** Sin motor TTS: entregar guion de grabación y tiempos estimados (~2 palabras/s) marcados `estimado`. Nunca afirmar que existe un audio no generado.

**Validación.** Archivo existe, duración > 0, cabe en la escena (± 0,5 s), sin silencios mayores a 2 s no marcados (M41).

**Prueba.** `tests/test_tts.py` (real con SAPI si está disponible; omitida con motivo si no).


### Ampliación experimental de voz

Consulta [Voice Engine V2](../core/voice-v2.md) para el flujo alternativo, controles efectivos, consentimiento, exportación y recuperación. Se mantienen los comandos anteriores.
