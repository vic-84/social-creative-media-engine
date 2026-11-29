---
id: M16
name: Retention Engine
version: 1.0.0
depends: [M14]
modes: [completo, guion, video]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M16 · Retention Engine

**Propósito.** Mantener la atención con revelaciones progresivas, ritmo y cambios útiles de plano, sin relleno ni trucos.

**Entradas.** Estructura (M14), escenas, duración.

**Salidas.** Por escena: `reveal` (qué información nueva entrega), `shot_change` (sí/no y por qué), `open_loop` opcional (pregunta que se responde más adelante con `closes_at`). `plan.retention_forecast` siempre con `type: hipotesis`.

**Dependencias.** M14; complementa M17.

**Activación.** Videos y Reels de más de 12 s.

**Procedimiento.**
1. Cada escena revela algo nuevo; si no, se fusiona o se elimina.
2. Cambiar de plano cuando cambia la idea, no por calendario; mantener la toma el tiempo que requiere entenderse.
3. Preguntas intermedias solo si se responden (`closes_at`).
4. Dejar completar acciones satisfactorias (retirar el film, un giro, una revelación).
5. La curva de retención esperada es una hipótesis; los datos reales llegan de M11.
6. Lista prohibida: «quédate hasta el final», «no vas a creer», «espera a ver esto» sin contenido que lo justifique; pausas artificiales; repetir la misma toma para alargar.

**Fallback.** Si el material es poco variado, usar cambios de escala (amplio → macro) del mismo objeto en lugar de material ajeno.

**Validación.** `validate-plan`: cada escena con `reveal` no vacío; todo `open_loop` cierra en una escena posterior; `retention_forecast.type == hipotesis`; sin frases prohibidas.

**Prueba.** `tests/test_plan_validate.py::test_retention`.
