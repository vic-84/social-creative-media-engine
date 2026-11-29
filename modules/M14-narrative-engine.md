---
id: M14
name: Narrative Engine
version: 1.0.0
depends: [M12, M13]
modes: [completo, guion, video, carrusel]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M14 · Narrative Engine

**Propósito.** Dar a la pieza una estructura coherente adaptada al formato y la duración.

**Entradas.** `topic`, gancho elegido, duración, formato, `has_problem`.

**Salidas.** `plan.structure` (id) y `plan.scenes[].role` en orden.

**Dependencias.** M12, M13; usa M15 cuando hay problema; valida con M19.

**Activación.** Todo guion.

**Flujo adaptable.** gancho → contexto → problema/pregunta → causas → desarrollo → resolución/respuesta → evidencia → conclusión → CTA. Se omiten pasos que el tema no necesita; no se fuerza un problema.

**Estructuras.**
| id | Uso | Roles |
|---|---|---|
| revelacion | 12–18 s, resultado visual | gancho, proceso, revelacion, cta |
| problema_solucion | errores, ajustes, tutoriales | gancho, problema, causa, solucion, evidencia, cta |
| explicacion | 25–40 s, ciencia o técnica | gancho, contexto, pregunta, desarrollo, respuesta, conclusion, cta |
| comparacion | A/B | gancho, opcion_a, opcion_b, criterio, cta |
| lista | 3–7 puntos | gancho, punto×n, conclusion, cta |
| historia | emoción, regalo, origen | gancho, contexto, giro, resolucion, cta |
| tutorial | pasos seguros y verificables | gancho, resultado, paso×n, verificacion, cta |
| largo_120 | ejemplo de 120 s | 0–3 gancho, 3–12 contexto, 12–25 problema, 25–45 causas, 45–75 desarrollo, 75–105 resolución, 105–115 conclusión, 115–120 CTA (adaptar, no imponer) |

**Procedimiento.** Elegir estructura por tema y duración; repartir segundos enteros; en tutoriales mostrar una secuencia segura y verificable; en ficción y ciencia hipotética etiquetar recreaciones; cada escena debe aportar algo nuevo.

**Fallback.** Duración que no alcanza para la estructura → reducir pasos (no comprimir narración por encima de 3 palabras/s).

**Validación.** `validate-plan`: primer rol = gancho, último = cta (o conclusión si `cta: none` justificado), roles reconocidos, sin escenas sin rol.

**Prueba.** `tests/test_plan_validate.py::test_structure`.
