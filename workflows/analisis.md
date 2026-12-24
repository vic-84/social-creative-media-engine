# Flujo · Análisis de resultados

## A. Analizar una cuenta y recomendar la siguiente publicación

0. **Pide la cuenta y el acceso** si no los tienes: «¿Qué cuenta reviso? Pásame el enlace o @usuario». Para una propia ofrece: abrir su navegador con su sesión y solo leer, mandar capturas o estadísticas exportadas, o revisar solo lo público. Varias cuentas se guardan y comparan por separado. Nunca pidas contraseñas.
1. **Reúne los números.** En este orden: exportación de Insights (`resultados importar archivo.csv --plataforma instagram`), capturas o datos dictados (`resultados registrar pieza=… plataforma=… corte=7d alcance=… guardados=… mensajes=…`), perfil público.
2. **Perfil público.** Solo si el usuario da el enlace de su cuenta o de una pública. Solo lectura: no inicies sesión, no toques botones de interacción, no saltes bloqueos. Sin sesión normalmente se ven fecha, texto, me gusta y comentarios; no alcance, guardados ni mensajes. Con la sesión del usuario abierta y su permiso se pueden leer sus Insights.
3. **Anota los rasgos** de cada publicación: `formato`, `tema` (grupo corto y repetible, no el título), `gancho` (tipo), `estilo`, `duracion_seg`. Sin rasgos no hay nada que comparar. Marca `pagada=si` si tuvo publicidad.
4. **Lee el resultado:** `resultados ver`, o `--meta mensajes|guardados|seguidores|…` según lo que busque el usuario.
   Con la sesión de la cuenta abierta: `instagram.com/accounts/insights/` da el resumen y «Ver estadísticas» los números de cada publicación. «Espectadores» es `alcance`; mira también el porcentaje de no seguidores, que dice si la publicación llega a gente nueva. Comprueba antes que la cuenta abierta sea la que se analiza.
5. **Revisa lo que los números no dicen:** a quién le habla cada pieza, si coincide con quien compra o sigue, si pide una acción y si repite temas.
6. **Recomienda UNA publicación:** formato, tema, gancho, por qué (dato u observación, distinguiéndolos), qué único elemento cambia y con qué número se sabrá si funcionó.

Los puntos suman posiciones según **totales** (personas alcanzadas, mensajes, guardados, me gusta…), no porcentajes: con poca audiencia un porcentaje engaña. Mira también `--meta alcance`.

| Nivel | Significado | Qué hacer |
|---|---|---|
| `PATRÓN` | El azar daría algo tan fuerte 5 veces de cada 100 o menos | Repetirlo por defecto |
| `pista` | Hasta 20 de cada 100 | Probarlo otra vez |
| nada | No se distingue del azar o hay pocos datos | Decirlo; no inventar un ganador |

Nunca se mezclan cuentas, plataformas, edades (24h, 7d, total) ni publicaciones pagadas. Una coincidencia no prueba la causa. Cada tanto prueba algo nuevo aunque haya un ganador: si solo repites, dejas de aprender. Datos: `~/.scme/resultados.json`; copia previa en `resultados.anterior.json`. Implementación: `scripts/scme/results.py`; prueba: `tests/test_results.py`.

## B. Informe de una prueba A/B

1. Pide el CSV exportado (Insights, Meta Business Suite, Metricool) o llena `templates/metricas.csv`; columna `fuente` = insights/manual/fixture.
2. `python scripts/scme.py metrics datos.csv --corte 24h --out informe.json` (y luego `--corte 7d`).
3. Lee el informe: tasas por 1 000 alcanzados, retención media, comparaciones solo a la misma edad y objetivo, nivel `observacion` si n < 3.
4. Aprendizaje (M30): `python scripts/scme.py learn informe.json --project <p>` crea propuestas; ninguna se aplica sin aprobación. Datos fixture se rechazan.
5. Recomienda la siguiente prueba de una sola variable.
