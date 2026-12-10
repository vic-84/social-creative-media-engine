---
id: M40
name: Voice Training Manager
version: 1.0.0
depends: []
modes: [completo, guion, video]
implementation: scripts/scme/voice_profile.py
test: tests/test_voice_profile.py
---
# M40 · Voice Training Manager

**Propósito.** Administrar muestras voluntarias autorizadas, privacidad, transcripciones y perfiles. No confundir un perfil con entrenamiento acústico.

**Entradas.** Archivos que el usuario entrega explícitamente, consentimiento, directorio privado.

**Salidas.** Estructura privada (`profiles/`, `samples/`, `transcriptions/`, `feedback/`, `quality-reports/`, `versions/`, `consent/`), `consent/consent.json` (`opt_in`, `scope[]`, `date`, `revoked`), `samples/index.json` (archivo, hash, fecha, origen, uso permitido).

**Dependencias.** Ninguna; la usan M39, M41, M42.

**Activación.** Cuando el usuario ofrece muestras de voz o textos para el perfil.

**Procedimiento.**
1. `scme.py voice init --private-dir <ruta>`; por defecto `<proyecto>/.scme-private`, nunca dentro de la skill.
2. `scme.py voice consent --yes --scope escritura,muestras` solo tras la aceptación expresa del usuario en la conversación.
3. `scme.py voice add-sample <archivo>` copia la muestra (no la mueve) y registra hash y uso permitido; rechaza si no hay consentimiento con `muestras`.
4. Transcribir en local (`scme.py transcribe`); no enviar audio a servicios externos sin permiso para ese archivo y servicio.
5. `scme.py voice disable` detiene el aprendizaje; `scme.py voice delete-samples --yes` borra muestras y transcripciones y deja un registro sin contenido; `scme.py voice revoke` revoca el consentimiento.
6. Nunca recopilar grabaciones automáticamente (p. ej. desde la carpeta de descargas).

**Fallback.** Sin consentimiento: todo funciona con voz sintética genérica o la grabación del usuario para esa pieza, sin guardar muestras.

**Validación.** Muestras solo dentro del directorio privado; el empaquetador de la skill rechaza audio y perfiles.

**Prueba.** `tests/test_voice_profile.py::test_consent_required`, `::test_delete_samples`.


### Ampliación experimental de voz

Consulta [Voice Engine V2](../core/voice-v2.md) para el flujo alternativo, controles efectivos, consentimiento, exportación y recuperación. Se mantienen los comandos anteriores.
