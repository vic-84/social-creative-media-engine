# Social Creative Media Engine (SCME)

Skill para agentes de IA (Claude Code, Codex y otros) que produce contenido para redes sociales de principio a fin: investigación con fuentes, estrategia, ganchos, guion, dirección artística, imágenes, animación, voz, montaje de Reels/TikTok/Shorts, carruseles, calendarios y análisis de métricas, con validación de archivos, checkpoints, control de gasto y aprobación antes de publicar.

> *An AI-agent skill (Claude Code, Codex) for end-to-end social media production: researched scripts with 3 hooks, art direction, images, animation, voice, Reel/carousel assembly, validation and metrics — never spends or publishes without explicit approval. Documentation in Spanish (Mexico).*

**Versión:** ver `VERSION` (candidata 1.0.0-rc.3). **Idioma por defecto:** español de México (configurable).

[Voice Engine V2 en evaluación](core/voice-v2.md) · motores opcionales, memoria, mezcla y recuperación.

## Qué hace distinto

- **No inventa:** cada afirmación de hecho necesita fuente con fecha; las cifras, testimonios y viralidad sin evidencia se rechazan.
- **Guiones validados por script:** al menos 3 ganchos con uno elegido y justificado, escenas de 4–30 s que suman la duración, promesa del gancho resuelta, CTA alineado al objetivo.
- **Honesta con los motores:** detecta lo que hay en tu equipo y, si algo falta, usa un respaldo declarado (por ejemplo, nunca presenta un zoom sobre una imagen como «video IA»).
- **Segura por defecto:** presupuesto 0, sin publicar ni programar; la aprobación queda ligada a la versión que revisaste.
- **Voz respetuosa:** perfil de escritura opt-in y reversible; no clona ni entrena voces.
- **42 módulos** con contrato (entradas, salidas, fallback, validación, prueba), **38 estilos visuales**, **22 técnicas de animación**, **16 estilos vocales**.

## Instalación

Requisito mínimo: Python 3.10+ (solo biblioteca estándar). Los motores son opcionales y se detectan.

**Claude Code**
```bash
git clone https://github.com/vic-84/social-creative-media-engine.git ~/.claude/skills/social-creative-media-engine
```
Úsala con `/social-creative-media-engine`.

**Codex**
```bash
git clone https://github.com/vic-84/social-creative-media-engine.git ~/.agents/skills/social-creative-media-engine
```
Reinicia Codex y úsala con `$social-creative-media-engine`.

En Windows, `~` es `C:\Users\<tu-usuario>`.

## Uso

```
/social-creative-media-engine                       → configuración asistida (pide el tema)
/social-creative-media-engine tema="Por qué el cielo es azul" objetivo=guardados modo=guion
/social-creative-media-engine hazme un carrusel sobre cómo cuidar plantas de interior
```

Modos: completo (por defecto), investigar, estrategia, guion, imágenes, animaciones, edición, análisis, calendario, carrusel, video. La CLI completa: `python scripts/scme.py -h`.

## Revisores independientes (opcionales, Claude Code)

Tres subagentes que revisan con ojos frescos lo que el agente principal produce: `scme-investigador` (fuentes y research.json validado), `scme-revisor-guion` (gancho, promesa, hechos sin fuente) y `scme-revisor-visual` (texto inventado, si la imagen ilustra la escena, continuidad). Instálalos con:

```bash
python scripts/install.py --agents --yes
```

Con `scme.py review-visual` y el revisor visual, una escena marcada `regenerar` bloquea la entrega; también la bloquea un guion con dictamen `cambios` o editado después de revisarse. En plataformas sin subagentes, el agente principal aplica las mismas listas.

## Motores opcionales

| Motor | Para qué |
|---|---|
| FFmpeg / FFprobe | Montaje del MP4, subtítulos, análisis de audio |
| Pillow | Carruseles PNG y composiciones gráficas |
| Blender | Animación 3D real (voxel, vista explotada, órbita, sistema planetario) |
| ComfyUI local | Imágenes por escena (p. ej. Flux) |
| Windows SAPI | Voz sintética genérica local |
| faster-whisper | Transcripción local (modelos ya descargados) |

Sin motores, la skill entrega guiones, planes y paquetes parciales con su estado explícito. También incluye un adaptador opcional para InkWave Reel Studio que no hace nada si esa app no está instalada.

## Pruebas

```bash
python tests/run_acceptance.py --out ../scme-pruebas
```

143 pruebas (unitarias y de aceptación). Las que requieren un motor ausente se omiten con su motivo.

## Privacidad

Perfiles de voz, muestras, consentimientos y marcas se guardan en `<proyecto>/.scme-private/`, nunca dentro de la skill. `scripts/scme.py package-skill` rechaza empaquetar audio, credenciales o rutas personales.

## Origen

Nació de un proyecto real de Reels para un pequeño taller de playeras y gorras; las lecciones están en `references/REFERENCE-MAP.md` (los documentos privados de ese negocio no se incluyen).

## Licencia

[Apache License 2.0](LICENSE). Puedes usar, modificar y redistribuir la skill, también con fines comerciales, conservando el aviso de licencia y el archivo `NOTICE`, e indicando los cambios que hagas.
