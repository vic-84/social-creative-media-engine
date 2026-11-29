# Catálogo de estilos visuales (M33)

Generado desde `visual-styles.json` (`scme.py styles --markdown`). No editar a mano.

Selección: manual (id o alias), inteligente (afinidad por categoría), híbrida (familia o `a+b`), experimental (fuera de la afinidad, para A/B) o `personalizado:<descripción>`.

## Realismo

| id | Estilo | Alias | Motores v1 | Restricciones |
|---|---|---|---|---|
| `hiperrealista` | Hiperrealista | hiperrealismo, fotorrealista | comfyui, user | No presentar como fotografía real de un pedido o persona. |
| `cinematografico` | Cinematográfico | cine, cinematic | comfyui, user | — |
| `documental` | Documental | estilo documental | user, comfyui | Si es generada, etiquetar como ilustración, no como registro documental. |
| `fotografia_comercial` | Fotografía comercial | foto de producto, comercial | user, comfyui | El producto del usuario se fotografía real; la generación solo para conceptos o fondos. |
| `visualizacion_cientifica` | Visualización científica | sci-viz, ilustración científica | blender, comfyui, pillow | Etiquetar recreaciones e hipótesis; no inventar datos de escala. |

## Cartoon y videojuegos

| id | Estilo | Alias | Motores v1 | Restricciones |
|---|---|---|---|---|
| `cartoon_2d` | Cartoon 2D | caricatura 2d, dibujo animado | comfyui, pillow | Personajes originales; no imitar personajes de franquicias. |
| `anime` | Anime | manga animado | comfyui | Diseño original; no imitar estudios o personajes concretos. |
| `comic` | Cómic | historieta, comic book | comfyui, pillow | — |
| `pixel_art` | Pixel art | 8 bits, 16 bits | comfyui, pillow | Sin sprites ni logotipos de juegos existentes. |
| `low_poly` | Low poly | poligonal | blender, comfyui | — |
| `claymation` | Claymation | plastilina | comfyui | Estética de plastilina generada, no stop motion real salvo que el usuario lo grabe. |
| `paper_craft` | Paper craft | papel recortado, papercraft | comfyui | — |
| `urbano_videojuego_tropical` | Arte urbano de videojuego (inspirado en GTA VI) | gta vi, estilo gta, loading screen art | comfyui | Inspiración estética únicamente: sin logotipos, tipografía del título, personajes, vehículos ni assets oficiales; personajes y ciudad originales. |

## Voxel / bloques

| id | Estilo | Alias | Motores v1 | Restricciones |
|---|---|---|---|---|
| `voxel_clasico` | Voxel clásico (bloques) | minecraft, estilo minecraft, bloques | blender, comfyui | Estética cúbica original: sin texturas, personajes, logotipos ni assets oficiales de Minecraft. |
| `voxel_cinematografico` | Voxel cinematográfico | minecraft cinematográfico | blender, comfyui | Diseño original sin assets oficiales. |
| `voxel_isometrico` | Voxel isométrico | diorama voxel | blender, comfyui | Diseño original sin assets oficiales. |
| `voxel_3d_animado` | Voxel 3D animado | animación voxel | blender | Movimiento real solo con motor 3D; con imagen fija es movimiento de cámara. |

## 3D

| id | Estilo | Alias | Motores v1 | Restricciones |
|---|---|---|---|---|
| `3d_realista` | 3D realista | render 3d realista, render realista | blender, comfyui | — |
| `cartoon_3d` | Cartoon 3D | 3d cartoon, caricatura 3d | blender, comfyui | Personajes originales. |
| `3d_estilizado` | 3D estilizado | stylized 3d | blender, comfyui | — |
| `3d_isometrico` | 3D isométrico | isométrico 3d | blender, comfyui | — |
| `3d_cinematografico` | 3D cinematográfico | cgi cinematográfico | blender, comfyui | — |
| `3d_videojuego` | 3D de videojuego | game art 3d | blender, comfyui | Sin assets de juegos existentes. |
| `3d_producto` | 3D de producto | render de producto, packshot 3d | blender, comfyui | Si representa un producto real del usuario, validar forma y color contra fotos reales. |
| `3d_tecnico` | 3D educativo / técnico | 3d educativo, 3d técnico, vista explotada | blender | Distinguir render estático de animación. |

## Tradicional

| id | Estilo | Alias | Motores v1 | Restricciones |
|---|---|---|---|---|
| `acuarela` | Acuarela | watercolor | comfyui | — |
| `oleo` | Óleo | pintura al óleo, oil painting | comfyui | No imitar obras concretas de artistas vivos. |
| `gouache` | Gouache | — | comfyui | — |
| `lapiz` | Lápiz | grafito, boceto | comfyui, user | — |
| `tinta_grabado` | Tinta y grabado | grabado, tinta, linograbado | comfyui | — |
| `graffiti_urbano` | Graffiti urbano | street art, graffiti | comfyui | Sin firmas ni piezas de artistas reales. |

## Digital

| id | Estilo | Alias | Motores v1 | Restricciones |
|---|---|---|---|---|
| `cyberpunk` | Cyberpunk | — | comfyui, blender | — |
| `steampunk` | Steampunk | — | comfyui | — |
| `synthwave` | Synthwave | retrowave, outrun | comfyui, pillow | — |
| `retro_vintage` | Retro vintage | vintage, retro | comfyui, pillow | — |
| `minimalista` | Minimalista | minimal, flat | pillow, comfyui | — |
| `isometrico_digital` | Isométrico digital (2D) | isométrico, isometric illustration | comfyui, pillow | — |

## Selección inteligente

| Categoría | Estilos sugeridos (en orden) |
|---|---|
| ciencia | 3d_tecnico, visualizacion_cientifica, 3d_cinematografico |
| ciencia_hipotetica | 3d_cinematografico, visualizacion_cientifica, cinematografico |
| historia | documental, oleo, tinta_grabado |
| emocion | acuarela, cinematografico, cartoon_3d |
| tecnologia | 3d_isometrico, isometrico_digital, minimalista |
| producto | fotografia_comercial, 3d_producto |
| negocio_propio | documental, fotografia_comercial |
| ficcion | cartoon_3d, anime, voxel_cinematografico |
| tutorial | documental, minimalista, 3d_tecnico |
| salud | visualizacion_cientifica, minimalista |
| curiosidad | cartoon_2d, 3d_cinematografico, low_poly |
| cultura | acuarela, graffiti_urbano, documental |
| deporte | cinematografico, documental |
| otro | minimalista, cinematografico |
