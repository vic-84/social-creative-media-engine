# Flujo · Configuración

1. `python scripts/scme.py config <tokens…>` (o sin tokens).
   - Código 2 → mostrar el diálogo tal cual y esperar el tema; no preguntar nada más si el usuario no quiere cambiar valores.
   - Código 0 → leer las decisiones y el listado `Módulos a cargar`.
2. Si el agente tiene una herramienta de preguntas con opciones, puede ofrecer formato/estilo/voz como opciones; si no, texto.
3. Crear el proyecto fuera de la carpeta de la skill: `python scripts/scme.py config … --project <carpeta>`.
4. `python scripts/scme.py detect --out <carpeta>/tools.json`.
5. Declarar al usuario, en 3–6 líneas, las decisiones inferidas que importan (formato, duración, estilo, voz, objetivo) y seguir con el modo elegido sin pedir confirmación de cada módulo.
6. Siguiente flujo: `workflows/<modo>.md` (completo → `completo.md`).
