# Especificaciones por plataforma

Fuente de código: `scripts/scme/platforms.py` (`python scripts/scme.py spec <plataforma> <formato>`).

Las plataformas cambian duraciones, límites y zonas de interfaz sin aviso. Por eso cada dato lleva su estado:

- **maestro**: valor fijado por el maestro SCME §9 (1080×1920 para Reel/video vertical, 1080×1350 para carrusel), que es un requisito de producción del proyecto.
- **por_verificar**: valor de uso común que debe confirmarse en la documentación oficial (con fecha) antes de recortar o rechazar contenido por ese límite. SCME lo reporta como aviso, no como error.

| Plataforma · formato | Dimensiones | Zona segura (izq/der/sup/inf) | Otros límites registrados | Estado |
|---|---|---|---|---|
| Instagram · Reel | 1080×1920 (9:16) | 7 % / 7 % / 9 % / 22 % | descripción 2 200 caracteres, 30 hashtags | dimensiones: maestro; resto: por_verificar |
| Instagram · Carrusel | 1080×1350 (4:5), 7 láminas por defecto | 7 % / 7 % / 9 % / 8 % | máximo de láminas | dimensiones: maestro; resto: por_verificar |
| Instagram · Story | 1080×1920 | 7 % / 7 % / 14 % / 20 % | duración por historia | por_verificar |
| Facebook · Reel | 1080×1920 | como Instagram | duración | por_verificar |
| TikTok | 1080×1920 | 7 % / 15 % / 9 % / 25 % | duración, descripción | por_verificar |
| YouTube · Shorts | 1080×1920 | como Instagram | duración máxima | por_verificar |
| YouTube · video | 1920×1080 | 5 % / 5 % / 5 % / 10 % | — | por_verificar |
| LinkedIn · post | 1080×1350 | como carrusel | — | por_verificar |

Para verificar: abre la ayuda oficial de la plataforma, anota fecha y URL, y actualiza `platforms.py` cambiando el estado a `{"source": "<URL>", "date": "<AAAA-MM-DD>"}`.
