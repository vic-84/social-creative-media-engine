# Contratos de entrega

Validación: `python scripts/scme.py validate-deliverables <proyecto>` (T10). Requisitos de plataforma: `references/platform-specs.md`.

## Reel / video vertical

- 1080×1920 (9:16) cuando la plataforma lo requiera; H.264 + AAC en MP4.
- Duración inteligente o explícita. Escenas en segundos enteros de 4 a 30 (hasta 40 con `long_scene_reason`). Ejemplo: 10 escenas de 12 s para 120 s.
- El gancho vive en la primera escena y se entiende en los primeros 2–3 s (imagen + primera frase + rótulo).
- Narración estimada a ~2 palabras por segundo como referencia de escritura; la duración real se mide en el audio (FFprobe) y se ajustan escenas si no cabe.
- Imágenes individuales por escena, margen seguro (≥ 7 % lateral, 9 % superior, 22 % inferior para la interfaz de la app), sin rótulos incrustados si el editor los añade después.
- Subtítulos: SRT aparte y, si se pide, quemados dentro del margen seguro.
- Recreaciones, maquetas e ilustraciones se etiquetan como tales en pantalla o en la descripción.

## Carrusel

- 7 láminas por defecto (configurable), 1080×1350 (4:5).
- Lámina 1 = portada con la promesa; una idea por lámina; última = conclusión y CTA.
- PNG (o JPG) finales con el texto aplicado, dentro del margen seguro; tipografía legible en teléfono (≥ 40 px de cuerpo a 1080 px de ancho).

## Stories y otros formatos

Dimensiones y límites según `references/platform-specs.md`. Si una especificación no está verificada para la fecha, se marca `por_verificar` y se pide confirmación antes de exportar en ese formato.

## Paquete de producción

```
<proyecto>/
  project.json        parámetros, decisiones, degradaciones
  plan.json           guion, escenas, ganchos, fuentes
  assets/originals/   originales recibidos o generados, numerados (01-gancho.png …)
  assets/derived/     recortes, versiones, clips intermedios
  audio/              narración (propia o sintética), música con licencia
  renders/            clips por escena y MP4 final
  deliverables/       archivos finales (MP4, PNG del carrusel, SRT, descripción)
  manifest.json       inventario con hash, origen, licencia, escena
  checkpoint.json     estado por etapa y escena
  logs/production.jsonl
  approvals.json      aprobaciones explícitas del usuario (publicación)
  budget.json         presupuesto autorizado y gastos
```

`scme.py package-project` crea un ZIP de `deliverables/`, `assets/`, `plan.json` y `manifest.json`. Si no hay motor de render, el paquete es parcial y `project.json → status` lo dice (`paquete_parcial` + lista de pendientes). No se inventan rutas: todo lo listado debe existir.

## Adaptador InkWave

Ver `adapters/inkwave.md`. Área visual 1080×1200, salida 1080×1920, formato exacto `inkwave-1`; estilos del adaptador brand/warm/tech (no son el catálogo artístico); `image` = nombre de archivo existente sin ruta; suma de segundos = `duration`.
