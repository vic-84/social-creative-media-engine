# Flujo · Radar de nicho

Para «dame ideas», «¿qué está funcionando?» o «investiga mi nicho». Sirve para cualquier nicho: sin `--nicho` usa el del perfil. No publica, no comenta y no entra a cuentas.

1. `python scripts/scme.py radar`. Si dice «ALTO», haz esas preguntas, termina el mensaje y espera: no busques, no supongas y no des ideas «mientras tanto». Si hay ideas sin usar y vigentes, ofrécelas antes de buscar otra vez. Si dice «TOCA INVESTIGAR», sigue.
   **Cuentas.** Confirma qué cuentas revisar y cómo verlas: navegador del usuario con su permiso, capturas o estadísticas exportadas, o solo lo público. Revísalas antes de recomendar (`workflows/analisis.md`, parte A). Una cuenta ajena se evalúa solo con lo público. Nunca pidas contraseñas. Si no pudiste ver una, dilo en la primera línea y pide capturas.
2. **Busca** con las herramientas web disponibles (o delega en `scme-investigador`). Cubre los cuatro frentes que indica el comando, en la zona e idioma del perfil. Abre cada página antes de citarla.
   - Preguntas y quejas de la gente: foros, comentarios públicos, buscadores.
   - Formatos: compara cada pieza con la mediana de su propio perfil, no con el máximo.
   - Fechas y temporada: solo las próximas seis semanas, con margen para producir.
   - Temas ajenos al nicho que llamen la atención y se puedan conectar con lo que hace la cuenta. Si el usuario busca seguidores, este frente pesa más.
3. **Escribe** `investigacion.json`: el formato de `templates/research.template.json` más `ideas` (de 3 a 5):

```json
{"sources": [{"id": "S1", "title": "…", "url": "https://…", "date_accessed": "AAAA-MM-DD"}],
 "ideas": [{"titulo": "…", "tema": "grupo corto", "gancho": "…", "formato": "reel", "por_que": "qué se vio y dónde",
            "conexion": "cómo se une con la cuenta", "fuentes": ["S1"], "caduca": "AAAA-MM-DD"}]}
```

   `conexion` y `caduca` son opcionales; usa `caduca` en temporadas y tendencias.
4. `python scripts/scme.py radar guardar investigacion.json`. Rechaza ideas sin fuente y fuentes consultadas hace más de siete días; omite las parecidas a otras ya dadas o publicadas.
5. **Entrega** corta: las ideas, su enlace y UNA recomendada con el motivo. Cruza con `resultados`: si la cuenta ya tiene un patrón, aplícalo al formato o al gancho.
6. Al producir una: `radar usar N`. Si no le gusta: `radar descartar N` (se deshace con `radar recuperar N`).

**Honestidad.** Las vistas ajenas son públicas; ventas, alcance y guardados ajenos, desconocidos. Que un tema funcione en otra cuenta es una hipótesis, no una promesa. Adapta la estructura; no copies la pieza. Sin acceso web no hay radar: dilo y ofrece ideas marcadas como hipótesis, sin guardarlas.

**Frecuencia.** Se ejecuta cuando el usuario lo pide. Programarlo cada semana depende de la plataforma y requiere que el usuario lo autorice.

Datos: `~/.scme/radar.json`; copia previa en `radar.anterior.json`. Implementación: `scripts/scme/radar.py`; prueba: `tests/test_radar.py`.
