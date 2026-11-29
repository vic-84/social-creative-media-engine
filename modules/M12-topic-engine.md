---
id: M12
name: Topic Engine
version: 1.0.0
depends: []
modes: [completo, investigar, estrategia, guion, imagenes, animaciones, video, carrusel, calendario]
implementation: scripts/scme/invocation.py
test: tests/test_invocation.py
---
# M12 · Topic Engine

**Propósito.** Clasificar el tema para que todo lo demás se adapte: categoría, pregunta central, audiencia, complejidad y alcance.

**Entradas.** Tema en lenguaje natural, objetivo, público, formato.

**Salidas.** `project.json → topic`: `category` (ciencia, ciencia_hipotetica, historia, tecnologia, producto, negocio_propio, tutorial, salud, emocion, ficcion, curiosidad, cultura, deporte, otro), `central_question`, `audience`, `complexity` (baja/media/alta), `scope` (qué entra y qué no), `has_problem` (si el tema tiene un problema real que resolver), `requires_research`, `sensitive` (salud, finanzas, menores, política).

**Dependencias.** Ninguna; la usan M01, M02, M13–M15, M33, M34.

**Activación.** Siempre, al configurar.

**Procedimiento.**
1. `scme.py config` da una clasificación base por palabras clave (reproducible); el agente la corrige si el tema lo exige y lo declara.
2. Formular la pregunta central en una frase que el video debe responder.
3. Decidir `has_problem`: un tutorial o un error tienen problema; una curiosidad o una historia pueden no tenerlo (M15 responde entonces la pregunta central).
4. Si el tema es sensible (salud, finanzas, menores), activar investigación obligatoria y tono prudente; sin consejos personalizados.
5. Delimitar el alcance a lo que cabe en la duración.

**Fallback.** Tema ambiguo → proponer dos lecturas y pedir elección, o elegir la más probable y declararla.

**Validación.** `category` válida, pregunta central no vacía y terminada en signo de interrogación o enunciado claro.

**Prueba.** `tests/test_invocation.py::test_topic_classification`.
