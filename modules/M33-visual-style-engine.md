---
id: M33
name: Visual Style Engine
version: 1.0.0
depends: [M12]
modes: [completo, imagenes, animaciones, video, carrusel]
implementation: scripts/scme/styles.py
test: tests/test_styles.py
---
# M33 · Visual Style Engine

**Propósito.** Ofrecer el catálogo artístico y seleccionar el estilo de forma manual, inteligente, híbrida o experimental.

**Entradas.** `topic.category`, objetivo, público, marca, `estilo` y `seleccion_estilo` de `project.json`.

**Salidas.** `brief.style` = `{id, family, label, descriptors[], palette_hint, selection_mode, reason, custom (si aplica)}`.

**Dependencias.** M12; alimenta M05, M22, M37.

**Activación.** Siempre que haya imágenes.

**Catálogo.** `styles/visual-styles.json` (fuente) y `styles/visual-styles.md` (lectura). Familias: realismo, cartoon y videojuegos, voxel, 3D, tradicional, digital. Las etiquetas equivalentes se agrupan con `aliases` sin eliminar variantes.

**Modos de selección.**
- **Manual:** el usuario da el id; se respeta.
- **Inteligente:** `scme.py styles --suggest <categoria>` según la tabla de afinidad del catálogo; se declara el motivo.
- **Híbrida:** el usuario elige la familia o dos estilos; SCME concreta la variante o la mezcla (p. ej. «documental + acuarela en transiciones»).
- **Experimental:** combinación no habitual propuesta como prueba A/B, etiquetada `experimental`.
- **Personalizado:** `personalizado:<descripción>`; se guardan los descriptores para reutilizarlos.

**Procedimiento.** Elegir por tema y objetivo; mantener referencias de color y sujetos; no garantizar identidad exacta de un personaje entre escenas sin validación (M36); estéticas inspiradas en juegos con diseño original.

**Fallback.** Estilo que el motor disponible no logra (p. ej. claymation real) → la variante más cercana que sí se puede producir, declarada.

**Validación.** `styles --validate`: ids únicos, cada alias apunta a un id, toda familia del maestro presente.

**Prueba.** `tests/test_styles.py`.
