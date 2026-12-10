# Voz: origen, aprendizaje y privacidad

Implementación: `scripts/scme/voice_profile.py` (`scme.py voice …`), `scripts/scme/adapters/sapi_tts.py`, `scripts/scme/adapters/whisper_local.py`. Reglas: `core/rules.md → RV1–RV8`.

## Qué hace y qué no hace v1.0.0

| Sí | No |
|---|---|
| Perfil narrativo: vocabulario, longitud de frase, expresiones aprobadas, ritmo y pausas preferidas, pronunciaciones. | Clonar una voz ni entrenar un modelo acústico. |
| Narración con la voz grabada del usuario (guion + marcas de pausa) o con una voz sintética genérica local. | Imitar una persona identificable. |
| Evaluar calidad de un audio (duración, silencios, nivel, palabras/s, sincronía con escenas). | Subir audios a servicios externos sin permiso para ese archivo y servicio. |
| Versionar el perfil, comparar versiones y volver atrás. | Guardar muestras sin consentimiento o recopilarlas solas. |

## Ciclo

1. **Consentimiento** — `scme.py voice init --private-dir <ruta>` crea la estructura privada y `consent/consent.json` con `opt_in: false`. El usuario lo activa con `scme.py voice consent --yes --scope escritura,muestras` (registro con fecha y alcance).
2. **Grabación voluntaria** — el usuario entrega un archivo; `scme.py voice add-sample <archivo>` lo copia a `samples/` solo si hay consentimiento con alcance `muestras`.
3. **Evaluación** — `scme.py voice quality <archivo>` (M41) → `quality-reports/`.
4. **Transcripción** — local con faster-whisper si está en caché (`scme.py transcribe`); si no, el usuario pega el texto. → `transcriptions/`.
5. **Perfil de preferencias** — el agente propone cambios (palabras habituales, frases, ritmo); se guardan como propuesta.
6. **Narración** — se usa el perfil para escribir; la voz es la grabada o la sintética.
7. **Feedback aprobado** — `scme.py voice feedback --change "…" --reason "…" --approved` crea una versión nueva en `versions/` (M42).
8. **Comparación / rollback** — `scme.py voice diff v1 v2`, `scme.py voice rollback v1`.

Desactivar: `scme.py voice disable` (deja de aprender; conserva lo existente). Borrar muestras: `scme.py voice delete-samples --yes` (borra `samples/` y `transcriptions/`, registra el borrado sin contenido).

## Directorio privado

Por defecto `<proyecto>/.scme-private/`, o `SCME_PRIVATE_DIR`. Nunca dentro de la carpeta de la skill. `private-data-schema/` muestra la estructura vacía que se crea.

## Parámetros de interpretación

Velocidad, tono, energía, expresividad, pausas y pronunciación se aplican como controles reales solo si el motor los admite (SAPI admite `rate` −10…10, `volume` 0–100 y SSML con `<break>`, `<prosody>` y `<emphasis>` según la voz instalada). Si no, se entregan como instrucciones de lectura para el usuario o de edición posterior. Mantener la identidad del narrador y adaptar la interpretación por escena (ver `styles/voice-styles.md`).


### Ampliación experimental de voz

Consulta [Voice Engine V2](../core/voice-v2.md) para el flujo alternativo, controles efectivos, consentimiento, exportación y recuperación. Se mantienen los comandos anteriores.
