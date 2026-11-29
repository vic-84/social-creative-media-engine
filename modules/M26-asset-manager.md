---
id: M26
name: Asset Manager
version: 1.0.0
depends: [M29, M31]
modes: [completo, imagenes, animaciones, edicion, video, carrusel]
implementation: scripts/scme/assets.py
test: tests/test_assets.py
---
# M26 · Asset Manager

**Propósito.** Llevar el inventario de recursos: originales, archivos numerados, metadatos, licencias y relación escena-recurso.

**Entradas.** Archivos aportados por el usuario, generados o renderizados.

**Salidas.** `manifest.json` (`templates/manifest.example.json`): `assets[]` con `id`, `path` (relativa al proyecto), `role`, `scene`, `kind`, `origin` (usuario, generado, compuesto, render, sintetico, tercero), `engine`, `prompt`/`seed`, `license`, `permission`, `sha256`, `bytes`, `width`, `height`, `duration`, `created`, `parent` (si deriva de otro).

**Dependencias.** M29, M31.

**Activación.** Cada vez que entra o se genera un archivo.

**Procedimiento.**
1. `scme.py asset add <proyecto> <archivo> --role gancho --scene 1 --origin usuario --license propia` copia a `assets/originals/NN-<rol>.<ext>` sin modificar el original fuera del proyecto.
2. Los originales no se editan: toda transformación crea un derivado en `assets/derived/` con `parent`.
3. `scme.py asset verify <proyecto>` recalcula hashes y detecta cambios o faltantes.
4. Rutas siempre relativas al proyecto; nada de rutas absolutas en el manifest.

**Fallback.** Si no se puede leer metadatos (dimensiones/duración) se registra `null` y el campo queda pendiente de revisión.

**Validación.** IDs únicos, rutas existentes, hashes coinciden, cada escena con su recurso.

**Prueba.** `tests/test_assets.py`.
