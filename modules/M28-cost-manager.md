---
id: M28
name: Cost Manager
version: 1.0.0
depends: []
modes: [completo, imagenes, animaciones, video, edicion, carrusel]
implementation: scripts/scme/budget.py
test: tests/test_budget.py
---
# M28 · Cost Manager

**Propósito.** Estimar créditos o costos, registrar el uso y bloquear gastos no aprobados.

**Entradas.** Ruta elegida (M27), tarifas declaradas del servicio (las aporta el usuario o la documentación del proveedor; SCME no inventa precios), presupuesto autorizado.

**Salidas.** `budget.json`: `currency`, `authorized_total` (0 por defecto), `authorizations[]` (`amount`, `scope`, `by`, `date`), `estimates[]`, `charges[]`, `remaining`.

**Dependencias.** Ninguna; lo consultan M06, M21, M27.

**Activación.** Antes de cualquier operación con costo > 0 o de créditos limitados.

**Procedimiento.**
1. `scme.py budget estimate <proyecto> --engine X --units N --unit-cost C` registra la estimación (si el costo unitario es desconocido, queda `desconocido` y se bloquea).
2. `scme.py budget authorize <proyecto> --amount A --scope "…" --by usuario` solo cuando el usuario lo dijo explícitamente en la conversación.
3. `budget.charge()` se llama antes de ejecutar; si `remaining < costo` lanza `BudgetBlocked` y no se ejecuta.
4. Locales (ComfyUI, Blender, FFmpeg, SAPI, faster-whisper) cuestan 0 y no consumen presupuesto.

**Fallback.** Sin autorización: ruta gratuita o paquete parcial.

**Validación.** `remaining` nunca negativo; todo cargo tiene autorización previa que lo cubre.

**Prueba.** `tests/test_budget.py` y `tests/test_acceptance.py::budget_publication`.
