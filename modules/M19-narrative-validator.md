---
id: M19
name: Narrative Validator
version: 1.0.0
depends: [M13, M14, M15, M18]
modes: [completo, guion, video, carrusel]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M19 · Narrative Validator

**Propósito.** Verificar que el desarrollo y la conclusión cumplen la promesa inicial.

**Entradas.** `plan.json` completo.

**Salidas.** Sección `narrative` del informe de `validate-plan`: `promise`, `fulfilled_at` (escena), `issues[]`.

**Dependencias.** M13, M14, M15, M18.

**Activación.** Siempre antes de producir y después de cada cambio de guion.

**Procedimiento.**
1. Escribir la promesa del gancho en una frase (`plan.promise`).
2. Localizar la escena que la cumple (`plan.resolution.scene`) y comprobar que está después del gancho y antes del CTA.
3. Revisar que cada escena intermedia acerca a esa respuesta.
4. Revisar que la conclusión no añade afirmaciones nuevas sin fuente.
5. Si la promesa no se cumple: cambiar el gancho (no estirar el contenido).

**Fallback.** No aplica: si falta `promise` o `resolution`, el plan no pasa.

**Validación.** `validate-plan` falla si: falta `promise`; `resolution.scene` fuera de rango o ≤ escena del gancho; la escena de resolución no tiene narración ni texto.

**Prueba.** `tests/test_plan_validate.py::test_promise`.
