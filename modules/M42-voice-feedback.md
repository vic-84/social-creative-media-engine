---
id: M42
name: Voice Feedback Engine
version: 1.0.0
depends: [M39, M31]
modes: [completo, guion, video]
implementation: scripts/scme/voice_profile.py
test: tests/test_voice_profile.py
---
# M42 · Voice Feedback Engine

**Propósito.** Registrar correcciones aprobadas, comparar versiones del perfil y recuperarlas.

**Entradas.** Corrección del usuario («no digo "checa", digo "revisa"»), perfil actual, aprobación.

**Salidas.** `feedback/feedback.jsonl` (`date`, `change`, `reason`, `approved`, `applied_version`), `versions/voice-profile-vN.json`, diff entre versiones.

**Dependencias.** M39, M31.

**Activación.** Cuando el usuario corrige un guion o aprueba un cambio de estilo.

**Procedimiento.**
1. `scme.py voice feedback --change "avoid+=checa; habitual_words+=revisa" --reason "corrección del usuario" --approved` crea la versión siguiente y registra qué cambió y por qué.
2. Sin `--approved` la corrección queda como propuesta y no modifica el perfil.
3. `scme.py voice diff v1 v2` muestra los cambios campo por campo.
4. `scme.py voice rollback v1` restaura v1 como nueva versión (el historial no se pierde).
5. Informar «perfil actualizado a vN» — no «voz entrenada».

**Fallback.** Si la carpeta privada no existe, pedir `voice init` antes de registrar.

**Validación.** Cada versión ≥ 2 tiene una entrada de feedback aprobada; rollback produce contenido idéntico a la versión elegida (salvo `version` y `restored_from`).

**Prueba.** `tests/test_voice_profile.py::test_feedback_and_rollback`.


### Ampliación experimental de voz

Consulta [Voice Engine V2](../core/voice-v2.md) para el flujo alternativo, controles efectivos, consentimiento, exportación y recuperación. Se mantienen los comandos anteriores.
