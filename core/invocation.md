# Invocación y configuración

Implementación: `scripts/scme/invocation.py` (`python scripts/scme.py config …`). Prueba: `tests/test_invocation.py`.

## Datos base del usuario (solo la primera vez)

`python scripts/scme.py perfil` muestra el perfil o, si nunca se preguntó, las ocho preguntas y código 2. Implementación: `scripts/scme/base_profile.py`. Prueba: `tests/test_base_profile.py`.

| Comando | Efecto |
|---|---|
| `perfil guardar nicho="…" ofrece="…"` | Guarda o cambia solo esas claves: `nicho` (única obligatoria), `ofrece`, `zona`, `cliente`, `condiciones`, `redes`, `cuentas`, `tono`. Un valor vacío borra la clave |
| `perfil tarjeta` | Una línea con el perfil para pegar en un chat o proyecto que no conserva archivos |
| `perfil omitir` | No volver a preguntar |
| `perfil borrar` | Elimina el perfil y sus versiones; solo si el usuario lo pide |

- Se guarda en `~/.scme/` (o `SCME_HOME`), con versiones. Sirve en todos los proyectos y nunca se copia en ellos ni en sus ZIP.
- `config` lo muestra antes del resultado. No cambia los parámetros: un tema ajeno al nicho se trabaja igual que sin perfil.
- Es distinto de la marca (M23), que guarda paleta, tipografías y logotipo de una marca concreta.
- `zona` decide mercado, moneda, fechas, competencia e idioma. No se deduce del idioma en que escribe el usuario.
- Si falta un dato que la pieza necesita, se pregunta solo ese y se guarda. No se inventa.

## Formas de invocar

1. **Sin parámetros** (`$social-creative-media-engine`). Ejecuta `python scripts/scme.py config`. Devuelve código 2 y el diálogo textual:
   - muestra los valores por defecto (tabla de abajo) y el modo completo;
   - pide el tema (única pregunta obligatoria);
   - ofrece cambiar formato, objetivo, plataforma, estilo, voz o duración en una sola respuesta, sin interrogatorio paso a paso.
   Si el agente tiene herramientas de preguntas (p. ej. formularios de selección) puede usarlas; si no, el diálogo es texto. No describas ventanas ni botones que no existen.
2. **Directa** (`$social-creative-media-engine tema="Cómo se forma un arcoíris" formato=carrusel estilo=acuarela`). Cada parámetro explícito se respeta tal cual aunque contradiga lo que el motor inferiría; si un valor no existe en el catálogo, se reporta y se pide corrección o se acepta como estilo personalizado (`estilo=personalizado:<descripción>`).
3. **Inteligente** (`$social-creative-media-engine haz un video sobre la vida en Europa, la luna de Júpiter`). Inferir del tema y objetivo; el script da una base reproducible y el agente la puede refinar con su criterio, declarando cada decisión relevante en `project.json → decisions[]` con `parametro`, `valor`, `origen` (explicito/inferido/defecto) y `motivo`.

Mezcla: si hay parámetros y además texto libre, los parámetros son directos y el resto se infiere (modo híbrido).

## Claves y sinónimos aceptados

| Clave | Sinónimos | Valores |
|---|---|---|
| `tema` | topic | texto |
| `modo` | mode | completo, investigar, estrategia, guion, imagenes, animaciones, edicion, analisis, calendario, carrusel, video |
| `formato` | format | reel, video, carrusel, story, post, short, tiktok |
| `plataforma` | platform | instagram, facebook, tiktok, youtube, linkedin, x, multiple |
| `objetivo` | goal | seguidores, guardados, compartidos, comentarios, cotizaciones, tiempo_medio, alcance, educar |
| `publico` | audience | texto (por defecto «público general») |
| `duracion` | duration | entero en segundos o `inteligente` |
| `estilo` | style | id de `styles/visual-styles.json`, `inteligente`, `personalizado:<texto>` |
| `seleccion_estilo` | style_mode | manual, inteligente, hibrida, experimental |
| `animacion` | animation | id de `styles/animations.json` o `inteligente` |
| `voz` | voice | sintetica, propia, propia_mejorada, inteligente, ninguna |
| `estilo_voz` | voice_style | id de `styles/voice-styles.json` |
| `modo_voz` | voice_mode | manual, inteligente, hibrida, adaptativa, personalizada |
| `idioma` | language | es-MX por defecto; cualquier código BCP-47 |
| `marca` | brand | id de perfil de marca (M23) |
| `investigacion` | research | si/no |
| `validacion` | validation | si/no (no se puede desactivar la validación de archivos de entrega) |
| `diapositivas` | slides | entero (carrusel; 7 por defecto) |
| `presupuesto` | budget | monto máximo autorizado (0 por defecto) |

## Valores por defecto

| Parámetro | Valor | Nota |
|---|---|---|
| formato | reel | |
| publico | público general | |
| objetivo | según el tema | tutorial→guardados, historia/emoción→compartidos, negocio/pedido→cotizaciones, curiosidad→seguidores |
| duracion | inteligente | revelación 12–18 s, explicación 25–40 s, tema complejo 60–120 s; 120 s es una opción, no una duración óptima probada |
| estilo / animacion | inteligente | según `styles/*.md → Selección inteligente` |
| voz | sintética genérica | voz propia si el usuario la graba |
| modo | completo | |
| investigacion / validacion | sí | |
| idioma | es-MX | |
| plataforma | según la solicitud; si no se menciona, instagram | no implica acceso a la cuenta |
| presupuesto | 0 | cualquier gasto requiere autorización (M28) |

## Qué escribe `config`

`project.json` con `params` (valor final), `explicit` (claves dadas por el usuario), `decisions` (motivos), `modules` (módulos activados por modo y formato, ver `modules/registry.json → activation`) y `missing` (lo que falta pedir). El agente lee solo los archivos de los módulos listados en `modules`.
