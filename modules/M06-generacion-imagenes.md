---
id: M06
name: Generación de imágenes
version: 1.0.0
depends: [M05, M22, M27, M28, M26]
modes: [completo, imagenes, video, carrusel]
implementation: scripts/scme/adapters/comfyui.py
test: tests/test_comfyui.py
---
# M06 · Generación de imágenes

**Propósito.** Producir recursos visuales reales e individuales por escena con el motor disponible y registrar su procedencia.

**Entradas.** `brief.json`, prompts por escena (M22), motor elegido (M27), presupuesto (M28), dimensiones de destino (M32).

**Salidas.** `assets/originals/NN-<rol>.png` (uno por escena), entrada en `manifest.json` con `origin: generated`, `engine`, `model`, `seed`, `prompt`, `license` del modelo, `scene`, `sha256`, `width`, `height`.

**Dependencias.** M05, M22, M27, M28; registra en M26 y M29.

**Activación.** Cuando el guion requiere imágenes que el usuario no aporta y el estilo no es fotografía real del producto del usuario.

**Procedimiento.**
1. Si el contenido es un producto o pedido real del usuario, pedir fotos reales; no generar «pedidos» que parezcan reales.
2. Elegir motor con M27: local (ComfyUI + modelo instalado, costo 0) → incluido en el plan del usuario → de pago (solo con autorización M28).
3. Generar a la proporción de destino (9:16 → 1080×1920; carrusel 4:5 → 1080×1350) o mayor y recortar dentro del margen seguro.
4. Sin rótulos incrustados si el texto se añade en montaje.
5. Mantener la biblia visual (M36): mismos descriptores de sujeto y paleta en cada prompt; registrar la semilla.
6. Revisar cada imagen: anatomía, texto ilegible generado, logos, parecidos con personas reales y que ilustre de verdad la escena; regenerar con otra semilla o descartar. `scme.py review-visual` prepara la revisión y el subagente `scme-revisor-visual` (o tú, con la misma lista) escribe `review/visual-review.json`; sin dictamen, `validate-deliverables` lista cada imagen generada como revisión humana, y con dictamen `regenerar` bloquea la entrega.
7. Diagramas y procesos científicos (`visual.kind: diagrama`) no se generan con IA: los modelos producen imágenes plausibles pero no exactas (en la prueba real, Flux schnell dibujó un vaso en lugar de un prisma con espectro). Usar composición gráfica (Pillow) o render 3D (Blender) y reservar la generación para atmósfera y escenas ilustrativas.

**Fallback.** Sin generador: (a) recursos del usuario, (b) composiciones gráficas con Pillow (tarjetas, diagramas, tipografía) marcadas `origin: composed`, (c) render 3D con Blender si el estilo lo permite. Se reporta como degradación; nunca se presentan placeholders como imágenes finales.

**Validación.** Archivo existe, dimensiones ≥ destino, hash en manifest, una imagen por escena que la necesite, procedencia completa.

**Prueba.** `tests/test_comfyui.py` (real si el servidor responde en 127.0.0.1:8188; si no, prueba del fallback).
