---
id: M23
name: Brand Memory
version: 1.0.0
depends: [M31]
modes: [completo, estrategia, guion, imagenes, carrusel, video, calendario]
implementation: scripts/scme/brand.py
test: tests/test_brand.py
---
# M23 · Brand Memory

**Propósito.** Guardar perfiles de marca separados y versionados —paleta, tono, identidad, permisos— para reutilizarlos sin mezclar marcas.

**Entradas.** Datos que el usuario aprueba: nombre, público, tono, palabras a usar y evitar, paleta, tipografías, logotipo (ruta local), canales de contacto confirmados, técnicas y productos que ofrece, permisos (qué clientes/marcas se pueden mostrar).

**Salidas.** `<private_dir>/brands/<id>/brand.json` y `versions/brand-vN.json`; cada versión con `changed`, `reason`, `approved_by`, `date`.

**Dependencias.** M31 (versionado). Lo usan M02, M03, M05, M18.

**Activación.** Cuando el usuario indica `marca=<id>` o crea una.

**Procedimiento.**
1. `scme.py brand create <id> --from brand.json` (valida el esquema y guarda v1).
2. `scme.py brand update <id> --set clave=valor --reason "…"` crea vN+1; nunca sobrescribe.
3. `scme.py brand rollback <id> vN` restaura una versión anterior como nueva versión.
4. Nunca suponer técnicas, precios, plazos o canales: lo no confirmado queda `por_confirmar`.
5. Los perfiles viven en el directorio privado, fuera de la skill.

**Fallback.** Sin marca: perfil `generico` con tono neutro y paleta del estilo elegido, marcado provisional.

**Validación.** Esquema (`schemas`) con paleta hex válida, canales con `confirmed: true/false`, permisos explícitos.

**Prueba.** `tests/test_brand.py` (crear, actualizar, rollback, aislamiento entre marcas).
