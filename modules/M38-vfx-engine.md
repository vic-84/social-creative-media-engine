---
id: M38
name: VFX Engine
version: 1.0.0
depends: [M34, M37]
modes: [completo, animaciones, video, edicion]
implementation: scripts/scme/plan_validate.py
test: tests/test_plan_validate.py
---
# M38 · VFX Engine

**Propósito.** Añadir efectos, partículas, atmósferas y composición solo cuando el contenido los justifica.

**Entradas.** Escena, técnica de animación (M34), dirección de arte (M37), motor.

**Salidas.** `scenes[].vfx[]` = `{effect (particulas, niebla, brillo, desenfoque_profundidad, destello, polvo, chispas, transicion, resaltado), justification, engine, params}`.

**Dependencias.** M34, M37.

**Activación.** Cuando un efecto explica algo (flujo, calor, energía, foco de atención) o crea la atmósfera que el tema requiere.

**Procedimiento.**
1. Cada efecto lleva `justification` ligada a la narración; sin ella, se elimina.
2. Preferir efectos en el motor que ya se usa (Blender para partículas 3D; FFmpeg para fundidos, viñeta, desenfoque, resaltado).
3. No usar efectos que imiten interfaces de la app o botones (confunden).
4. No exagerar: un efecto por escena como regla general.

**Fallback.** Sin motor del efecto → omitirlo y anotar; nunca prometerlo en la entrega.

**Validación.** `validate-plan`: todo `vfx` con `justification` no vacía y `effect` del vocabulario.

**Prueba.** `tests/test_plan_validate.py::test_vfx_justified`.
