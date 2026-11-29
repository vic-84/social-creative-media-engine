# Estilos vocales (M04)

Generado desde `voice-styles.json`. Los controles `sapi` solo se aplican con el motor local SAPI; con voz propia o motores sin controles se usa la columna «Lectura».

## Origen

| id | Origen | Nota |
|---|---|---|
| `propia` | Grabación propia | El usuario graba con la guía GRABAR.md. |
| `propia_mejorada` | Grabación propia mejorada | Limpieza de ruido, nivel y cortes de pausas con FFmpeg; sin alterar la identidad de la voz. |
| `sintetica` | Voz sintética genérica | Motor local (SAPI) u otro autorizado; no imita a nadie. |
| `inteligente` | Elección inteligente | Sintética para borradores; propia para testimonios o marca personal (se pregunta). |

Modos de voz: manual, inteligente, hibrida, adaptativa, personalizada.

## Estilos

| id | Estilo | rate | volume | pitch | Lectura |
|---|---|---|---|---|---|
| `natural` | Natural | 0 | 100 | default | Como si hablaras con alguien enfrente; frases cortas, sin impostar. |
| `documental` | Documental | -1 | 95 | low | Pausado y sobrio; deja respirar las imágenes. |
| `cinematografico` | Cinematográfico | -2 | 100 | low | Tono grave, pausas largas antes de la revelación. |
| `educativo` | Educativo | 0 | 100 | default | Claro y ordenado; marca los pasos («uno», «dos»). |
| `publicitario` | Publicitario | 1 | 100 | high | Energía alta pero creíble; sin promesas exageradas. |
| `epico` | Épico | -2 | 100 | low | Crescendo hacia el final; enfatiza una palabra por frase. |
| `misterioso` | Misterioso | -2 | 85 | low | Voz baja, pausas antes de la palabra clave. |
| `energico` | Enérgico | 2 | 100 | high | Ritmo rápido sin comerse palabras. |
| `profesional` | Profesional | 0 | 95 | default | Neutro y seguro; sin muletillas. |
| `emotivo` | Emotivo | -1 | 90 | default | Cálido; pausas tras las frases que importan. |
| `cartoon` | Cartoon | 2 | 100 | x-high | Exagerado y juguetón; solo en piezas de ficción. |
| `robotico` | Robótico | 0 | 100 | x-low | Monótono intencional; usar con moderación. |
| `humoristico` | Humorístico | 1 | 100 | default | Timing de remate: pausa antes del chiste. |
| `reflexivo` | Reflexivo | -2 | 90 | default | Lento, como pensando en voz alta. |
| `podcast` | Podcast | 0 | 95 | default | Conversacional, cercano al micrófono. |
| `personalizado` | Personalizado | 0 | 100 | default | Definido por el perfil de voz aprobado del usuario (M39). |

## Interpretación por escena (ejemplo, adaptar)

| Rol | Estilo |
|---|---|
| gancho | misterioso |
| contexto | natural |
| problema | documental |
| causa | educativo |
| solucion | educativo |
| desarrollo | educativo |
| respuesta | natural |
| evidencia | profesional |
| conclusion | reflexivo |
| cta | natural |
| revelacion | natural |
| proceso | natural |
