---
id: M13
name: Hook Engine
version: 1.0.0
depends: [M12]
modes: [completo, guion, video, carrusel]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M13 · Hook Engine

**Propósito.** Proponer al menos tres ganchos adecuados al tema, elegir uno y justificarlo, sin clickbait.

**Entradas.** `topic` (M12), objetivo, público, material visible disponible.

**Salidas.** `plan.hooks[]` (≥ 3): `type`, `visual` (qué se ve en el primer cuadro), `line` (primera frase), `on_screen_text`, `why`; `plan.chosen_hook` (índice) y `plan.chosen_hook_reason`.

**Dependencias.** M12; lo usan M03, M14, M19.

**Activación.** Toda pieza con apertura: Reel, video, carrusel (portada), Story.

**Tipos.** curiosidad, contraste, problema_solucion, descubrimiento, beneficio, intriga, resultado_anticipado, contradiccion, sorpresa, accion_a_punto (algo está por ocurrir), pregunta_concreta, comparacion.

**Procedimiento.**
1. Partir de lo que se ve: el primer cuadro muestra una acción, un detalle o un resultado, y la primera frase lo complementa.
2. Escribir tres ganchos de tipos distintos, todos específicos del tema (deben perder sentido si se cambia el tema).
3. Elegir por lo visible en el primer cuadro, el objetivo y la promesa que el video sí cumple.
4. Prohibido: promesas que el contenido no cumple, cifras no verificadas, «no vas a creer», «nadie te dice esto», urgencia falsa, miniaturas engañosas.
5. En lotes, no repetir tipo de apertura en piezas consecutivas.

**Fallback.** Sin material visual aún: gancho con texto y voz, y anotar la toma que lo reforzaría.

**Validación.** `validate-plan`: ≥ 3 ganchos, tipos de la lista, al menos 2 tipos distintos, `chosen_hook` válido con razón, gancho elegido = escena 1, sin frases de la lista prohibida.

**Prueba.** `tests/test_plan_validate.py::test_hooks`.
