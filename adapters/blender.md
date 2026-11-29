# Adaptador · Blender headless

`python scripts/scme.py blender --scene <escena> --out <carpeta> [--frames 72 --width 540 --height 960 --engine workbench|eevee|cycles --camera orbit|dolly|static|isometric --fps 24]`

o `--spec spec.json` con los mismos campos más `palette` (lista hex), `orbit_degrees`, `reverse` (ensamblaje), `grid` (voxel), `samples`.

| Escena | Qué produce | Técnicas del catálogo |
|---|---|---|
| `voxel_build` | mundo de bloques original (terreno, casa, árbol) que se ensambla bloque a bloque | voxel_animado, ensamblaje, camara_orbital; `--camera isometric` para voxel isométrico |
| `orbit_object` | objeto de producto genérico en estudio | camara_orbital, 3d_producto |
| `exploded_view` | dispositivo de 5 piezas que se separa (o se ensambla con `reverse`) | exploded_view, ensamblaje, 3d_tecnico |
| `planet_system` | luna helada, planeta gigante y estrella (recreación, no a escala) | visualizacion_cientifica, camara_cinematografica |

Salida: `frame_####.png`, `clip.mp4` (FFmpeg) o `still.png` con `--frames 1`, y `result.json` con `engine`, `objects`, `animated_mesh_objects`, `camera_animated` y `motion_kind`:

- `real_animation` si algún objeto tiene animación propia;
- `camera_move` si solo se mueve la cámara;
- `render_estatico` si es un solo fotograma.

Así el informe nunca llama animación a un render fijo. Todo es geometría y color originales; no se usan assets de terceros. Ruta del ejecutable: PATH, `SCME_BLENDER` o la carpeta habitual de instalación.
