# Flujo · Carrusel (4:5)

1. `plan.json` con `format: carrusel` y `slides[]` (modelo: `templates/carousel.example.json`): 7 láminas por defecto, portada, una idea por lámina, conclusión/CTA. `validate-plan` sin errores.
2. Imágenes por lámina (opcional): `asset add <p> <foto> --scene N --role scene_visual`. Sin imagen, la lámina usa fondo de la paleta del brief.
3. `python scripts/scme.py carousel <p>` → `deliverables/slide-NN.png` 1080×1350 y `carousel.json` con caja de texto, contraste y margen por lámina.
4. `python scripts/scme.py validate-deliverables <p>`: número de láminas, dimensiones, texto dentro del margen seguro, contraste ≥ 4,5.
5. Revisión humana: legibilidad en el teléfono, orden de lectura, que la portada prometa lo que cumplen las láminas.
6. Descripción y texto alternativo (M25): `python scripts/scme.py check-caption "…" --platform instagram --format carrusel`.
