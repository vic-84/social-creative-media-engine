# Flujo · Modo completo (predeterminado)

Ejecuta las etapas pertinentes al formato. No carga los 42 módulos: solo los de `project.json → modules`.

| # | Etapa | Módulos | Salida | Puede omitirse si… |
|---|---|---|---|---|
| 1 | Configuración | M12 | project.json | — |
| 2 | Diagnóstico | M08, M27 | tools.json, routes | — |
| 3 | Investigación | M01, M20 | research.json (`validate-research`) | el tema no afirma hechos (pieza testimonial propia) |
| 4 | Estrategia | M02, M25, M32 | objetivo medible, prueba A/B sugerida | pieza aislada sin serie (se anota igual el objetivo) |
| 5 | Guion | M03, M13–M19 | plan.json (`validate-plan` sin errores) | — |
| 6 | Dirección artística | M05, M33–M38, M22 | brief.json, prompts.json (`check-consistency`) | material 100 % grabado por el usuario (brief mínimo) |
| 7 | Generación | M06, M21, M04, M28 | assets/, audio/ con manifest | el usuario aporta todo el material |
| 8 | Montaje | M07, M26 | deliverables/*.mp4 o slide-NN.png | — (sin motor → paquete parcial) |
| 9 | Validación | M09, M29, T10 | qa.json (`validate-deliverables`) | — |
| 10 | Entrega | M31 | `package-project`, bloque Estado | — |
| 11 | Aprobación | M10 | approvals.json solo con aprobación explícita | — |
| 12 | Distribución | M10 | publicación manual por el usuario | sin aprobación (queda bloqueada) |
| 13 | Medición | M11, M30 | metrics-report, propuestas de aprendizaje | aún no hay datos (se deja la plantilla) |

Formatos: Reel → `reel.md`; carrusel → `carrusel.md`; video largo u horizontal → `video.md`; Story → `reel.md` con duración breve.

Reglas de la etapa: después de cada etapa larga, checkpoint (los comandos lo hacen); si algo falla, `--resume` reanuda; cada degradación se informa en el bloque Estado.
