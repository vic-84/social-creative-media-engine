---
id: M29
name: Copyright Checker
version: 1.0.0
depends: [M26]
modes: [completo, imagenes, animaciones, edicion, video, carrusel]
implementation: scripts/scme/assets.py
test: tests/test_assets.py
---
# M29 · Copyright Checker

**Propósito.** Registrar licencias y permisos de cada recurso y señalar incertidumbres. No certifica legalidad.

**Entradas.** `manifest.json`, declaraciones del usuario (propiedad, permisos de clientes, música con licencia), licencias de modelos usados.

**Salidas.** `rights.json` y sección de M09: por recurso `license`, `permission` (`propio`, `cliente_autorizado`, `licencia_libre`, `licencia_comercial`, `modelo_generativo`, `desconocido`), `attribution` requerida, `restrictions` (solo una red, sin uso comercial), `status` (`ok`, `incierto`, `bloqueado`).

**Dependencias.** M26.

**Activación.** Antes de entregar y antes de derivar a otras plataformas (M24).

**Procedimiento.**
1. Todo recurso sin `license`/`permission` queda `incierto` y se reporta.
2. Rostros, nombres o marcas de clientes requieren permiso explícito anotado.
3. Música y audios en tendencia: anotar la fuente y si la licencia permite uso comercial; en caso de duda, sonido original.
4. Estéticas «inspiradas en» videojuegos o franquicias usan diseño original: sin logos, personajes, texturas ni assets oficiales.
5. Modelos generativos: anotar el modelo y su licencia (p. ej. Flux schnell se distribuye con licencia Apache-2.0 según su autor; verificar al usar otro modelo).
6. Decir «no puedo certificar la legalidad; estos son los puntos inciertos» en vez de afirmar que todo es legal.

**Fallback.** Recurso `incierto` en una pieza para publicar → sustituir o pedir confirmación al usuario.

**Validación.** `scme.py rights <proyecto>` lista todo `incierto`/`bloqueado`; la entrega final no oculta incertidumbres.

**Prueba.** `tests/test_assets.py::test_rights`.
