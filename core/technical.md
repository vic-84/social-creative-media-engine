# Diez mejoras técnicas transversales (T01–T10)

| ID | Mejora | Implementación | Prueba |
|---|---|---|---|
| T01 | Tool Detection | `scripts/scme/detect.py` (`scme.py detect [--json]`): busca ejecutables en PATH y rutas habituales, versiones, módulos Python, voces SAPI, servidor ComfyUI, GPU. Nunca marca disponible algo que no respondió. | `tests/test_detect.py` |
| T02 | Fallback System | `scripts/scme/router.py`: cadena de alternativas por capacidad; cada sustitución queda en `project.json → degradations[]` con `capacidad`, `pedido`, `entregado`, `motivo`. Un clip sustituido por imagen fija se etiqueta `camera_move_on_still`, nunca `video`. | `tests/test_acceptance.py::tool_absent` |
| T03 | Error Recovery | `scripts/scme/errors.py`: errores con código, causa y acción sugerida; `retry()` con máximo 2 reintentos y espera creciente; los resultados válidos previos no se borran. | `tests/test_errors.py` |
| T04 | Progress Checkpoint | `scripts/scme/checkpoint.py`: `checkpoint.json` con estado por etapa y escena (`pending`, `done`, `failed`) y SHA-256 de cada salida; `--resume` omite lo válido y rehace lo corrupto. | `tests/test_acceptance.py::interruption` |
| T05 | Token Optimization | SKILL.md breve + mapa de carga; módulos y catálogos en archivos separados; `project.json → modules` limita qué leer; los catálogos JSON se consultan con `scme.py styles --id`. | `tests/test_structure.py` (límite de tamaño de SKILL.md) |
| T06 | Budget Control | `scripts/scme/budget.py`: preferir local/gratuito; `estimate`, `authorize`, `charge`; si costo > autorizado → `BudgetBlocked`. | `tests/test_acceptance.py::budget_publication` |
| T07 | Cross-Agent Compatibility | Núcleo Markdown + scripts stdlib; `agents/openai.yaml` (Codex) y notas en `adapters/agents.md` para Claude Code, Codex y ChatGPT sin herramientas. | `tests/test_structure.py` |
| T08 | Update Manager | `scripts/scme/versioning.py`: `VERSION`, versiones por módulo en `modules/registry.json`, `scme.py version`, migraciones de `project.json` por `schema_version`, `snapshot`/`rollback` de archivos versionados. Nunca actualiza sin orden explícita. | `tests/test_versioning.py` |
| T09 | Production Logger | `scripts/scme/logger.py`: JSONL en `<proyecto>/logs/production.jsonl` con fuente, parámetros, herramienta, decisión, error y resultado; redacta claves, tokens, contraseñas y rutas del perfil de usuario. | `tests/test_logger.py` |
| T10 | Deliverable Validator | `scripts/scme/validate.py` (`validate-deliverables`): existencia, SHA-256 contra manifest, formato, dimensiones, duración (FFprobe), correspondencia escena↔recurso, conteo de láminas y lista de revisión visual/audio pendiente para el humano. | `tests/test_acceptance.py::carousel`, `::reel` |

## Códigos de estado de capacidades

`documentado` (instrucciones escritas) · `implementado` (código o procedimiento ejecutable) · `probado_fixture` (prueba automática con datos sintéticos) · `probado_real` (ejecutado con el motor real en esta máquina, con evidencia) · `parcial` (funciona con limitaciones declaradas) · `bloqueado` (falta motor, permiso o autorización). No se mezclan: un módulo documentado no es implementado.
