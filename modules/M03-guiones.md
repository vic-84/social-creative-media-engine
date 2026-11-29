---
id: M03
name: Guiones y storytelling
version: 1.0.0
depends: [M12, M13, M14, M15, M16, M17, M18]
modes: [completo, guion, video, carrusel]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M03 · Guiones y storytelling

**Propósito.** Escribir el guion original completo: tomas, tiempos, narración, rótulos, sonido, portada, descripción y CTA, listo para grabar o producir.

**Entradas.** Tema (M12), gancho elegido (M13), estructura (M14/M15), escenas visuales (M17), CTA (M18), perfil de voz (M39) si existe, `research.json`.

**Salidas.** `plan.json` según `templates/plan.example.json`: `title`, `format`, `duration`, `hooks[]`, `chosen_hook`, `promise`, `resolution`, `scenes[]` (`n`, `seconds`, `role`, `narration`, `on_screen_text`, `visual`, `shot`, `motion`, `motion_purpose`, `sound`, `label` si es recreación/maqueta), `cover`, `caption`, `cta`, `sources[]`, `claims[]`.

**Dependencias.** M12–M18; valida con M19.

**Activación.** Cualquier pieza con narración o texto: Reel, video, carrusel, Story.

**Procedimiento.**
1. Partir de lo que se puede mostrar: archivo, muestra, pedido, demostración o visualización. En negocio propio, usar solo pedidos reales autorizados o pruebas identificadas.
2. Escena 1 = gancho visual + primera frase + rótulo, comprensible en 2–3 s.
3. Una idea por escena; segundos enteros 4–30 (hasta 40 con `long_scene_reason`).
4. Narración a ~2 palabras/s para estimar; marcar pausas (`/`) y silencios o acciones (`[deja oír el film]`). Leer en voz alta y acortar lo difícil de decir.
5. Video que se entienda en silencio: 1–2 líneas de texto en pantalla legibles con margen.
6. Cerrar con CTA congruente (M18) y descripción que dé contexto, no repita el guion.
7. Si hay voz propia, adaptar al perfil (M39): primera persona para lo hecho, segunda para guiar la mirada; sin muletillas no observadas.

**Fallback.** Si falta material, entregar el guion con la lista mínima de tomas a grabar (duración 4–8 s cada una, 1 s libre al inicio y al final, 8–10 s de ambiente).

**Validación.** `scme.py validate-plan plan.json`: suma de segundos = duración, rangos de escena, gancho en escena 1, palabras/s ≤ 3, promesa resuelta, CTA presente, fuentes para cada afirmación de hecho.

**Prueba.** `tests/test_plan_validate.py` (fixture válido y 8 fixtures con un defecto cada uno).
