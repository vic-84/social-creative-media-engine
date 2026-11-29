# Compatibilidad entre agentes (T07)

| Agente | Instalación | Invocación | Notas |
|---|---|---|---|
| Codex (CLI, IDE, app) | `~/.agents/skills/social-creative-media-engine/` (usuario) o `.agents/skills/` del repositorio | `$social-creative-media-engine` o implícita por la descripción | `agents/openai.yaml` define nombre visible y política de invocación. |
| Claude Code | `~/.claude/skills/social-creative-media-engine/` o `.claude/skills/` del proyecto | `/social-creative-media-engine` o implícita | Mismo SKILL.md. |
| ChatGPT u otro chat | Adjuntar SKILL.md y los módulos que pida el mapa de carga | Pegar «Usa SKILL.md…» | Sin scripts: el agente sigue las reglas y entrega paquetes parciales. |

El núcleo es Markdown + JSON + Python estándar, con rutas relativas a la carpeta de la skill. Nada depende de un agente concreto. `scripts/install.py` copia la skill al destino elegido solo con `--yes`.
