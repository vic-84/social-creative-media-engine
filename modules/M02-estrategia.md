---
id: M02
name: Estrategia de contenido
version: 1.0.0
depends: [M01, M12]
modes: [completo, estrategia, calendario]
implementation: scripts/scme/content_calendar.py
test: tests/test_calendar.py
---
# M02 · Estrategia de contenido

**Propósito.** Convertir el tema y la marca en un plan medible: a quién se habla, qué se quiere lograr, con qué formatos y series, y cómo se probará.

**Entradas.** `project.json` (público, objetivo, plataforma), `research.json`, perfil de marca (M23), métricas previas (M11) si existen.

**Salidas.** `strategy.json`: `audience` (quién, qué sabe, qué le importa), `goal` medible (métrica + umbral + ventana de 24 h / 7 d), `formats[]` con su papel (Reel descubre, carrusel se guarda, Stories muestran avance y responden dudas), `series[]`, `tests[]` A/B (una variable cada una), `calendar` experimental (`scme.py calendar`).

**Dependencias.** M01 (evidencia), M12 (tema). Alimenta M03, M10, M11.

**Activación.** Modo completo cuando se piden varias piezas o una serie; modos estrategia y calendario.

**Procedimiento.**
1. Un objetivo por pieza: seguidores (por 1 000 alcanzados), guardados y compartidos (por 1 000), comentarios, tiempo medio, cotizaciones reales.
2. Definir series repetibles con estructura fija y contenido variable (ej. caso de referencia «Así quedó el pedido»: detalle → decisión → revelación).
3. Diseñar pruebas de una variable a la vez (plano inicial, frase, duración u horario) entre piezas de tema, objetivo y duración similares; comparar a 24 h y 7 días a edades equivalentes.
4. Calendario: si no hay Insights, franjas de prueba etiquetadas `Prueba sin Insights`, alternadas para que cada día de la semana aparezca en ambas; con Insights, registrar período y zona horaria y usar los bloques más activos. Instagram y Facebook con datos separados. Marcar temporadas atípicas (ej. semana navideña).
5. Duraciones de referencia: revelación 12–18 s, explicación 25–40 s; piezas largas solo si cada segmento entrega información.

**Fallback.** Sin métricas: plan experimental explícito y lista de qué medir. Sin marca definida: perfil provisional marcado como tal.

**Validación.** `scme.py calendar --validate`: fechas válidas, zona horaria declarada, `base_horario` presente, franjas equilibradas, ninguna métrica rellenada.

**Prueba.** `tests/test_calendar.py` (genera 30 días A/B y comprueba equilibrio por día de la semana).
