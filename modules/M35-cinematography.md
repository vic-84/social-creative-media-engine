---
id: M35
name: Cinematography Engine
version: 1.0.0
depends: [M05]
modes: [completo, imagenes, animaciones, video, guion]
implementation: scripts/scme/prompts.py
test: tests/test_prompts.py
---
# M35 · Cinematography Engine

**Propósito.** Definir cámara, iluminación, lentes, encuadres, movimientos y composición de cada escena.

**Entradas.** Storyboard (M05), estilo, motor.

**Salidas.** `scenes[].camera` = `{shot (macro, detalle, medio, amplio, cenital, tres_cuartos, pov), lens_mm, angle, movement (fijo, dolly, orbita, paneo, grua, mano), lighting (lateral_suave, contraluz, clave_alta, clave_baja, natural_ventana, estudio_tres_puntos), composition (tercios, centrado, simetria, lineas_guia, espacio_negativo)}`.

**Dependencias.** M05; lo usan M22 (prompts), el adaptador Blender (cámara real) y las guías de grabación.

**Activación.** Escenas generadas, renderizadas o grabadas por el usuario (en este caso como instrucciones de toma).

**Procedimiento.**
1. Macro y luz lateral suave para texturas y acabados; colores fieles.
2. Comparaciones A/B con cámara, luz y distancia idénticas.
3. Revelaciones: encuadre fijo para dejar completar el movimiento.
4. Orbital para producto y 3D; dolly lento para detalle cinematográfico.
5. Grabación del usuario: vertical, 1080×1920 o más, lente limpia, trípode, 1 s libre al inicio y al final.

**Fallback.** Motor sin control de cámara (imagen fija) → el encuadre se describe en el prompt y el movimiento se simula con `camera_move` declarado.

**Validación.** Valores dentro de los vocabularios; comparaciones con parámetros iguales.

**Prueba.** `tests/test_prompts.py::test_camera_in_prompt`.
