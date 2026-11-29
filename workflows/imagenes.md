# Flujo · Imágenes

1. Brief (M05) con estilo del catálogo (M33), paleta y biblia visual (M36).
2. `python scripts/scme.py prompts <p> --engine flux` → `prompts.json` con descriptores repetidos por sujeto y restricciones.
3. `python scripts/scme.py route image --project <p>` muestra qué motor se usará y por qué.
4. `python scripts/scme.py generate-images <p>`; si ComfyUI está apagado, pregunta al usuario si autoriza encenderlo; si no, la composición gráfica de respaldo queda declarada como degradación.
5. Revisa cada imagen (anatomía, texto generado, logos, parecidos) y `check-consistency`; regenera con otra semilla lo que no sirva.
6. Toda imagen queda en el manifest con motor, modelo, semilla, prompt y licencia del modelo.
