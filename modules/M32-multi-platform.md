---
id: M32
name: Multi-Platform Engine
version: 1.0.0
depends: []
modes: [completo, estrategia, edicion, video, carrusel, calendario]
implementation: scripts/scme/platforms.py
test: tests/test_platforms.py
---
# M32 · Multi-Platform Engine

**Propósito.** Adaptar formato, zonas seguras, longitud y textos según los requisitos verificados de cada red.

**Entradas.** Plataforma y formato; `references/platform-specs.md` (con fecha y fuente de cada dato).

**Salidas.** `spec` = `{width, height, aspect, max_duration, safe_area (px), caption_limit, verified (fecha/fuente o por_verificar)}` para render, carrusel y textos.

**Dependencias.** Ninguna; la usan M06, M07, M10, M24, M25.

**Activación.** Siempre que se exporta o se escribe para una red concreta.

**Procedimiento.**
1. `scme.py spec <plataforma> <formato>` devuelve la especificación y su estado de verificación.
2. Si el dato está `por_verificar`, decirlo y pedir confirmación (o verificar en la documentación oficial con fecha) antes de cortar duración o recortar.
3. Zona segura por defecto para 9:16: 7 % lateral, 9 % superior, 22 % inferior (botones, descripción y barra de audio).
4. No afirmar límites que cambian sin fecha: las plataformas modifican duraciones y tamaños.

**Fallback.** Plataforma desconocida → 1080×1920 para video y 1080×1350 para imagen, con aviso.

**Validación.** Toda especificación devuelta incluye `verified`.

**Prueba.** `tests/test_platforms.py`.
