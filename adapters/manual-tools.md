# Herramientas de uso manual o por contrato

SCME no controla estas aplicaciones: entrega archivos compatibles y pasos claros.

| Herramienta | Qué entrega SCME | Notas |
|---|---|---|
| Photoshop / Illustrator / Affinity | PNG por lámina o escena, paleta hex, textos en `plan.json`, márgenes seguros | Para portadas y carruseles editables. Detectadas por `detect` si están en Program Files. |
| Edits de Instagram, CapCut, Premiere | Clips por escena (`renders/`), SRT, guion con tiempos, narración | Exportar MP4 vertical H.264 + AAC. |
| HyperFrames | Plan y textos para composiciones HTML animadas | Solo si la CLI está instalada; `npx` podría descargar paquetes y no se usa sin permiso. |
| Instagram Insights / Meta Business Suite | Plantilla `templates/metricas.csv` y pasos para exportar | Registrar período y zona horaria; Instagram y Facebook por separado. |
| Metricool | Igual que Insights (CSV) | Ningún acceso a la cuenta desde SCME. |
| ChatGPT u otro chat sin herramientas | SKILL.md + módulos como instrucciones; el usuario adjunta los archivos | Sin scripts: validar a mano con las mismas reglas. |
