---
id: M31
name: Version Control
version: 1.0.0
depends: []
modes: [completo, guion, imagenes, animaciones, edicion, video, carrusel]
implementation: scripts/scme/versioning.py
test: tests/test_versioning.py
---
# M31 · Version Control

**Propósito.** Mantener versiones, manifest de cambios y rollback, con los originales siempre intactos.

**Entradas.** Archivos de proyecto versionables (`plan.json`, `brief.json`, perfiles de marca y voz, entregables).

**Salidas.** `<proyecto>/versions/<archivo>/vN.<ext>` + `versions/history.jsonl` (`file`, `version`, `sha256`, `reason`, `date`, `parent`).

**Dependencias.** Ninguna; la usan M23, M26, M30, M42, T08.

**Activación.** Antes de modificar un archivo versionable y al aprobar una entrega.

**Procedimiento.**
1. `scme.py snapshot <proyecto> <archivo> --reason "…"` guarda la versión actual.
2. `scme.py versions <proyecto> <archivo>` lista; `scme.py rollback <proyecto> <archivo> vN` restaura creando una versión nueva (nunca borra historial).
3. Originales de `assets/originals/` no se versionan porque no se modifican.
4. Si el proyecto está en git, se puede usar git además; SCME no lo exige.

**Fallback.** Sin espacio en disco: avisar antes de escribir; no borrar versiones automáticamente.

**Validación.** Hash de cada versión coincide; el rollback produce un archivo idéntico a la versión elegida.

**Prueba.** `tests/test_versioning.py`.
