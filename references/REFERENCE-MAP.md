# Origen y lecciones del caso de referencia

SCME se diseñó a partir de un proyecto real de Reels para un pequeño taller de playeras y gorras personalizadas. Esta versión pública **no incluye** los documentos originales de ese proyecto (estrategia, auditoría de cuentas, guiones, perfil de voz y calendario del negocio). Sí incluye los métodos que se aprendieron de él, convertidos en reglas, módulos y validadores generales.

## Métodos heredados y dónde viven

| Método aprendido | Dónde vive en SCME |
|---|---|
| Investigar comparables, compararlos contra la mediana de cada cuenta **sin publicaciones fijadas**, registrar fecha, enlace y datos faltantes, y no presentar una descripción como transcripción del gancho | M01, M20, `scripts/scme/research.py` |
| No atribuir ventas ni seguidores a cuentas ajenas: sus estadísticas privadas quedan como desconocidas | M01, R02 |
| Una variable por prueba (plano inicial, frase, duración u horario), comparando a 24 h y 7 días piezas de edad y objetivo equivalentes | M02, M11 |
| Seguidores, guardados y compartidos por cada 1 000 cuentas alcanzadas; cotizaciones reales; tiempo medio frente a duración | M11, `scripts/scme/metrics.py` |
| Instagram y Facebook se miden por separado; los horarios son experimentales hasta tener «Momentos de más actividad» con período y zona horaria | M02, M11, `scripts/scme/content_calendar.py` |
| Revelación de 12–18 s y explicación de 25–40 s como puntos de partida; 120 s solo si cada tramo aporta | `scripts/scme/invocation.py`, M14 |
| Demostración real, sonido original, luz consistente y revelación completa | M03, M16, M35 |
| Abrir con una acción que se ve en los primeros 2 segundos; el original usaba dos aperturas, SCME exige tres ganchos y elige uno con motivo | M13 |
| Carrusel para guardar: portada, una idea por lámina, cierre con CTA (SCME usa 7 láminas por defecto) | `core/deliverables.md`, `scripts/scme/carousel.py` |
| No inventar pedidos, cifras, precios, técnicas ni plazos; identificar maquetas y pruebas como tales | R02, `plan_validate.py` (etiquetas), M23 (`por_confirmar`) |
| Perfil de voz construido con las palabras reales del dueño (primera persona para lo hecho, segunda para guiar la mirada, sin muletillas no observadas) | M39, `templates/voice-profile.example.json` |

## Lecciones de las pruebas reales (2026-11-28)

- La voz sintética real tarda más que la estimación de 2 palabras/s: por eso existe `scme.py fit-audio`, que alarga escenas según el audio medido en lugar de recortar la voz.
- Los modelos de imagen locales (Flux schnell) inventan letras si el prompt invita rótulos y no son exactos en diagramas: los prompts se escriben en inglés, sin descriptores de rótulos y con restricciones en positivo; los diagramas se componen o se renderizan en 3D.
- La aprobación para publicar debe referirse a la versión que la persona ya revisó: SCME la liga al hash del archivo.
- Un fallback solo es honesto si de verdad sirve para el contenido: Blender no cuenta como «animación real» sin una escena aplicable.

`templates/plan.example.json` y `templates/carousel.example.json` conservan, en forma genérica, dos piezas del caso de referencia como ejemplo de formato.
