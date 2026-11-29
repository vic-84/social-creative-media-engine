---
id: M08
name: Integración de herramientas
version: 1.0.0
depends: []
modes: [completo, imagenes, animaciones, edicion, video, carrusel]
implementation: scripts/scme/detect.py
test: tests/test_detect.py
---
# M08 · Integración de herramientas

**Propósito.** Conectar SCME con motores externos mediante adaptadores independientes que diagnostican disponibilidad, versión y permisos antes de usarlos.

**Entradas.** Sistema operativo, PATH, rutas habituales, variables `SCME_*` (p. ej. `SCME_BLENDER`, `SCME_INKWAVE_DIR`, `SCME_COMFYUI_URL`), permisos del usuario.

**Salidas.** `tools.json` (`scme.py detect --json --out tools.json`): por herramienta `available`, `version`, `path`, `capabilities[]`, `cost` (local/incluido/pago), `requires_permission`, `status` (`disponible`, `detectado_no_iniciado`, `contrato`, `ausente`).

**Dependencias.** Ninguna; lo usan M06, M07, M21, M27, M34, M04.

**Activación.** Al inicio de cada proyecto y antes de cualquier generación o render.

**Procedimiento.**
1. Ejecutar `scme.py detect`. Nunca asumir que algo está instalado por haberlo visto en otro equipo o sesión.
2. Cada adaptador vive en `scripts/scme/adapters/<motor>.py` con `detect()` y sus operaciones; su contrato en `adapters/<motor>.md`.
3. Herramientas sin automatización (Photoshop, Affinity, Edits, Metricool) se tratan como destino manual: SCME entrega archivos compatibles y pasos, no controla la app.
4. No instalar dependencias, iniciar sesiones en cuentas ni descargar modelos sin autorización explícita; si una herramienta pide instalar algo, se reporta.

**Fallback.** Herramienta ausente → siguiente opción de la cadena de M27/T02; si no hay ninguna, paquete parcial.

**Validación.** `detect` solo marca `disponible` cuando el ejecutable respondió con versión o el servicio contestó.

**Prueba.** `tests/test_detect.py` (estructura del informe; herramienta inexistente simulada → `ausente`).
