---
id: M15
name: Problem-Solution Engine
version: 1.0.0
depends: [M12, M01]
modes: [completo, guion, video, carrusel]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M15 · Problem-Solution Engine

**Propósito.** Cuando el tema tiene un problema, desarrollarlo con rigor: problema, causas, consecuencias, solución fundamentada y demostración. Si no lo tiene, responder la pregunta central.

**Entradas.** `topic.has_problem`, `central_question`, `research.json`, material demostrable.

**Salidas.** `plan.problem` = `{statement, causes[], consequences[], solution, evidence, demonstration_scene}` o `plan.answer` = `{question, answer, evidence, scene}`.

**Dependencias.** M12, M01; lo usan M14, M19.

**Activación.** Siempre; la rama depende de `has_problem`.

**Procedimiento.**
1. Hacer visible el problema antes de mostrar la corrección (en el caso de referencia: «una letra se perdía» → mostrar la letra perdida, luego el ajuste, luego antes/después bajo la misma luz).
2. Causas con evidencia (fuente o demostración); no inventar causas plausibles.
3. Solución que el público pueda aplicar o verificar; en tutoriales, pasos seguros.
4. Demostración: comparación en condiciones idénticas (misma luz, encuadre, distancia).
5. Sin problema real: no fabricarlo; plantear la pregunta, desarrollar y responder.

**Fallback.** Sin evidencia de la causa: presentarla como hipótesis o quitarla.

**Validación.** `validate-plan`: con `problem`, existen `causes` (≥ 1), `solution` y `demonstration_scene` dentro del rango de escenas; con `answer`, la respuesta aparece en una escena posterior a la pregunta.

**Prueba.** `tests/test_plan_validate.py::test_problem_or_answer`.
