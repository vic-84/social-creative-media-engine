---
id: M25
name: Social SEO
version: 1.0.0
depends: [M12]
modes: [completo, estrategia, guion, video, carrusel]
implementation: scripts/scme/social_text.py
test: tests/test_social_text.py
---
# M25 · Social SEO

**Propósito.** Escribir títulos, palabras clave y descripciones relevantes para que la pieza se encuentre, sin prometer posicionamiento.

**Entradas.** Tema, pregunta central, público, idioma, plataforma.

**Salidas.** `plan.caption` por plataforma, `plan.keywords[]` (3–8 términos que la audiencia usaría), `plan.hashtags[]` (pocos y específicos), texto alternativo para carruseles e imágenes.

**Dependencias.** M12; lo usa M10.

**Activación.** Toda pieza destinada a publicarse.

**Procedimiento.**
1. Primera línea de la descripción con la palabra clave principal y la promesa real.
2. Palabras clave en el texto en pantalla y en la narración cuando sea natural (las plataformas leen subtítulos y texto).
3. Hashtags: 3–5 específicos del tema; sin listas genéricas largas.
4. Texto alternativo descriptivo para accesibilidad.
5. No afirmar que el contenido «posicionará» o «se hará viral».

**Fallback.** Sin plataforma: descripción neutra de 125–150 caracteres en la primera parte.

**Validación.** `scme.py check-caption`: longitud dentro del límite de la plataforma (`references/platform-specs.md`), número de hashtags ≤ máximo configurado, sin frases de promesa de posicionamiento.

**Prueba.** `tests/test_social_text.py`.
