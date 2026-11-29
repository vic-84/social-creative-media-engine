# Flujo · Video (largo u horizontal)

Igual que `reel.md` con estos cambios:

- Duración inteligente ≥ 60 s; usa la estructura `explicacion` o `largo_120` de M14 y adapta los tramos al contenido.
- 16:9 (YouTube): `python scripts/scme.py spec youtube video` da 1920×1080 (por verificar). `render-reel` produce 9:16; para 16:9 usa el adaptador FFmpeg con `w=1920, h=1080` (API) o exporta el paquete parcial para editor.
- Escenas de hasta 30 s (40 s con `long_scene_reason`); en 120 s, p. ej. 10 escenas de 12 s.
- Más investigación: cada afirmación de hecho necesita fuente (R01). En ciencia hipotética, etiqueta en pantalla qué es recreación y qué es dato.
- Voz: prefiere estilo `documental` o `educativo` y adapta por escena (`--adaptive`).
