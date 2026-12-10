---
id: M39
name: Voice Learning Engine
version: 1.0.0
depends: [M40, M42]
modes: [completo, guion, video]
implementation: scripts/scme/voice_profile.py
test: tests/test_voice_profile.py
---
# M39 · Voice Learning Engine

**Propósito.** Aprender el estilo de escritura, vocabulario y preferencias expresivas aprobadas del usuario para escribir guiones que suenen a él.

**Entradas.** Transcripciones o textos aportados voluntariamente (M40), correcciones aprobadas (M42), perfil actual.

**Salidas.** `<private_dir>/profiles/voice-profile.json` (plantilla `templates/voice-profile.example.json`): `language`, `person_usage` (primera para lo hecho, segunda para guiar), `sentence_length` (palabras promedio), `habitual_words[]`, `approved_expressions[]`, `avoid[]`, `pause_style`, `closing_styles` por objetivo, `pronunciations{}`, `examples[]`, `version`.

**Dependencias.** M40 (consentimiento y muestras), M42 (versionado de feedback).

**Activación.** Cuando el usuario quiere guiones «con su voz» y dio consentimiento de escritura.

**Procedimiento.**
1. Sin consentimiento (`consent.json → opt_in` con alcance `escritura`): usar solo el perfil provisional y no guardar nada.
2. `scme.py voice analyze <texto|transcripción>` extrae métricas objetivas (longitud de frase, palabras frecuentes, uso de persona); el agente propone cambios cualitativos.
3. Conservar expresiones reales; no añadir muletillas no observadas.
4. Cada cambio entra como propuesta y solo se aplica con aprobación (M42).
5. Esto es un perfil de escritura, no un modelo acústico: no se describe como «entrenamiento de voz».

**Fallback.** Sin muestras: perfil base genérico (`templates/voice-profile.example.json`), marcado `provisional`.

**Validación.** Perfil cumple el esquema; versión incrementada solo con feedback aprobado.

**Prueba.** `tests/test_voice_profile.py`.


### Ampliación experimental de voz

Consulta [Voice Engine V2](../core/voice-v2.md) para el flujo alternativo, controles efectivos, consentimiento, exportación y recuperación. Se mantienen los comandos anteriores.
