---
id: M17
name: Visual Storytelling Engine
version: 1.0.0
depends: [M03, M05]
modes: [completo, guion, imagenes, animaciones, video, carrusel]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M17 · Visual Storytelling Engine

**Propósito.** Traducir cada concepto narrado en una escena visual relevante y sincronizable.

**Entradas.** Narración por escena, brief (M05), recursos disponibles.

**Salidas.** `scenes[].visual` = `{description, asset (archivo esperado), kind (foto_real, clip_real, generada, compuesta, render_3d, diagrama, texto), sync_word (palabra de la narración donde ocurre el cambio)}`.

**Dependencias.** M03, M05; alimenta M06, M22, M34.

**Activación.** Toda escena con imagen.

**Procedimiento.**
1. Para cada idea, preguntar «¿qué se ve exactamente cuando se dice esto?». Mostrar el objeto, no una metáfora genérica.
2. Procesos invisibles (dentro del cuerpo, en un circuito, en el espacio) → visualización científica, 3D técnico o diagrama, etiquetados si son recreaciones. Si la exactitud importa, `kind: diagrama` o `render_3d`, no `generada` (ver M06 paso 7).
3. Sincronizar: el cambio visual coincide con la palabra clave (`sync_word`).
4. Una imagen por paso cuando ayuda a seguir una secuencia.
5. Usar animación para tamaño, colocación o causa y efecto que la cámara no alcanza.

**Fallback.** Si no hay recurso posible para una idea, convertirla en texto en pantalla sobre una imagen relacionada real y declarar la sustitución.

**Validación.** `validate-plan`: cada escena tiene `visual.description` y `visual.kind`; `kind` de recreación lleva `label`.

**Prueba.** `tests/test_plan_validate.py::test_visuals`.
