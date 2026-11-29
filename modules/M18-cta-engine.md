---
id: M18
name: CTA Engine
version: 1.0.0
depends: [M02]
modes: [completo, guion, video, carrusel]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M18 · CTA Engine

**Propósito.** Cerrar con una llamada a la acción congruente con el objetivo, sin manipulación.

**Entradas.** Objetivo de la pieza, contenido, canal de contacto confirmado por el usuario.

**Salidas.** `plan.cta` = `{goal, text, on_screen_text, channel}`.

**Dependencias.** M02 (objetivo).

**Activación.** Toda pieza, salvo `cta: none` justificado (p. ej. pieza artística).

**Correspondencia objetivo → CTA.**
| Objetivo | CTA |
|---|---|
| seguidores | prometer el siguiente proceso o serie concreta («Sígueme para ver el siguiente pedido») |
| compartidos | señalar a quién le sirve («Mándaselo a quien esté eligiendo…») |
| guardados | dar motivo para volver («Guarda esto para tu próximo pedido») |
| comentarios | pregunta concreta y fácil de responder («¿Frente o costado?») |
| cotizaciones | pedir los datos mínimos (diseño, producto, cantidad, fecha) por el canal confirmado |
| tiempo_medio / educar | conclusión clara; CTA ligera o ninguna |

**Procedimiento.** Una sola acción; vincularla al contenido mostrado; no inventar canales ni promociones; no urgencia falsa ni culpa.

**Fallback.** Canal de contacto no confirmado → CTA sin canal y pendiente «confirmar vía de contacto».

**Validación.** `validate-plan`: `cta.goal` igual al objetivo del proyecto; texto no vacío; sin frases prohibidas (lista compartida con M13/M16).

**Prueba.** `tests/test_plan_validate.py::test_cta`.
