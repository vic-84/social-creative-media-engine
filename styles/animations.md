# Catálogo de animaciones (M34)

Generado desde `animations.json`. `camera_move` = la cámara se mueve sobre algo fijo; `real_animation` = un motor mueve sujetos u objetos. Un zoom no es animación de personaje.

| id | Técnica | Tipo | Motores | Estado v1 |
|---|---|---|---|---|
| `ken_burns` | Ken Burns (zoom / paneo sobre imagen) | camera_move | ffmpeg | implementado |
| `parallax_25d` | Parallax 2.5D | camera_move | ffmpeg | contrato |
| `motion_graphics` | Motion graphics | real_animation | hyperframes, blender, editor_manual | contrato |
| `kinetic_typography` | Kinetic typography | real_animation | hyperframes, editor_manual | manual |
| `character_animation` | Animación de personaje | real_animation | blender | contrato |
| `frame_by_frame` | Frame by frame | real_animation | editor_manual | manual |
| `stop_motion` | Stop motion (secuencia de fotos) | real_animation | ffmpeg | implementado |
| `morphing` | Morphing | real_animation | ai_video | contrato |
| `particulas` | Partículas | real_animation | blender | contrato |
| `visualizacion_cientifica` | Visualización científica animada | real_animation | blender | implementado |
| `exploded_view` | Vista explotada | real_animation | blender | implementado |
| `whiteboard` | Whiteboard | real_animation | editor_manual | manual |
| `data_animation` | Animación de datos | real_animation | hyperframes, editor_manual | contrato |
| `animacion_3d` | Animación 3D | real_animation | blender | implementado |
| `voxel_animado` | Voxel animado (bloques que se ensamblan) | real_animation | blender | implementado |
| `image_to_video` | Image-to-Video (IA) | real_animation | ai_video | contrato |
| `text_to_video` | Text-to-Video (IA) | real_animation | ai_video | contrato |
| `lip_sync` | Lip sync | real_animation | — | bloqueado — No hay motor local; además requiere consentimiento si usa el rostro o la voz de una persona real. |
| `camara_orbital` | Cámara orbital | camera_move | blender | implementado |
| `camara_cinematografica` | Cámara cinematográfica (dolly / grúa) | camera_move | blender | implementado |
| `ensamblaje` | Ensamblaje | real_animation | blender | implementado |
| `sin_animacion` | Sin animación (plano fijo) | none | ffmpeg | implementado |

## Selección inteligente

| Categoría | Técnicas sugeridas |
|---|---|
| ciencia | animacion_3d, visualizacion_cientifica, exploded_view |
| ciencia_hipotetica | visualizacion_cientifica, animacion_3d, ken_burns |
| historia | ken_burns, parallax_25d |
| emocion | parallax_25d, ken_burns |
| tecnologia | motion_graphics, exploded_view, camara_orbital |
| producto | camara_orbital, ken_burns, stop_motion |
| negocio_propio | sin_animacion, ken_burns, stop_motion |
| ficcion | animacion_3d, voxel_animado, character_animation |
| tutorial | sin_animacion, exploded_view, whiteboard |
| salud | visualizacion_cientifica, ken_burns |
| curiosidad | ken_burns, animacion_3d |
| cultura | ken_burns, parallax_25d |
| deporte | ken_burns, sin_animacion |
| otro | ken_burns, sin_animacion |
