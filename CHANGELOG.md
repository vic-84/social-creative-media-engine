# Cambios

## En evaluación · Perfil base · 2026-12-23

- El radar se detiene y pregunta lo esencial si no conoce la cuenta, incluida cuál revisar y cómo verla: en una prueba supuso el negocio y el país. `perfil tarjeta` da una línea para llevar el perfil al chat.
- `scme.py radar`: ideas con fuente y fecha para cualquier nicho; recuerda las dadas y las publicadas para no repetir. Se ejecuta a petición, no se programa solo.
- `scme.py inkwave --autonomo`: JSON que InkWave genera completo, sin pedir imágenes, videos ni modelos. Se detiene ante material real o diagramas sin etiquetas. El adaptador acepta las voces cdmx, serena y aiden y los subtítulos box, light_box y xlarge de la app.
- `scme.py resultados`: memoria de resultados por cuenta, para cualquier nicho. Analiza cada publicación, separa lo que funciona del azar y lo muestra al crear la siguiente. Nueva métrica `mensajes`.
- `scme.py perfil`: ocho datos base que se preguntan una sola vez (nicho, qué ofrece, zona e idioma, cliente, condiciones, redes, cuentas, tono). Se guardan en `~/.scme/`, sirven en todos los proyectos y no limitan los temas.

## En evaluación · Voice Engine V2 · 2026-12-03

- 2026-12-06: motor opcional Qwen3-TTS en GPU (`engine qwen`) con cinco voces aprobadas a oído: qwen-serena, qwen-aiden, qwen-vd-cdmx, qwen-vd-guadalajara y qwen-vd-narrador. Proceso aislado `adapters/qwen_worker.py`; sin caída a CPU; nunca entra solo en auto. Aviso «revisar a oído» para palabras conocidas (panel). Pendiente: prueba de pronunciación con el vocabulario de serigrafía.

- Base 1.0.0-rc.3 sin promoción estable. Síntesis local opcional Piper y Kokoro en CPU, perfiles aprobados, pronunciación, tomas propias, limpieza, mezcla y medición WAV/MP3. Ver core/voice-v2.md.
- Producciones privadas versionadas, reanudación por firma, sugerencias optativas y eliminación de perfil. El ZIP genérico omite audio independiente y logs por defecto. Revisar videos y metadatos antes de compartir.
- Exportación independiente del JSON visual, SRT por escena y sustitución opcional de pista. El montaje comprueba entradas para reutilizar clips y valida duración por escena.
- Pendientes escucha mexicana, revisión de permisos y fallo heredado de SAPI. Sin clonación.

## 1.0.0-rc.3 · 2026-11-29

- Revisores independientes opcionales: `scme-investigador`, `scme-revisor-guion` y `scme-revisor-visual` (`agents/claude/`, instalables con `install.py --agents`). En plataformas sin subagentes, el agente principal aplica las mismas listas.
- Revisión visual: `scme.py review-visual` prepara imágenes y fotogramas; `scme.py review-check` valida el dictamen; `validate-deliverables` bloquea la entrega si una escena queda en `regenerar`.
- Revisión de guion: un dictamen `cambios` bloquea `validate-deliverables`; `validate-plan` imprime `script_fingerprint` y el dictamen queda ligado a esa versión (ajustar segundos no lo invalida). `review-check --kind guion` lo valida.
- `package-project`: con `.` el ZIP toma el nombre de la carpeta; incluye `research/research.json` si no está en la raíz; `--out` puede apuntar fuera del proyecto.
- M11: `metrics` leía mal el calendario ancho: perdía `tiempo_medio_24h_seg`, likes, retención y alcance de no seguidores, ignoraba `id` y descartaba filas sin alcance. Corregido; avisa columnas no leídas, filas sin plataforma y objetivos sin datos.
- Adaptador InkWave: `language`, escenas FLUX/continuidad, `ai_video`, diagramas y biblioteca de la app; `--production`, `--output`, `--language`, `--generate-missing flux`.
- Eval nueva: `revision-visual-independiente`.
- T08: el gestor de actualizaciones ignora `.git` y las carpetas privadas o temporales; antes, una instalación por `git clone` fallaba al revertir una actualización (objetos de git de solo lectura).

## 1.0.0-rc.2 · 2026-11-28

Correcciones encontradas por las pruebas reales con ComfyUI y por las evaluaciones de comportamiento (skill-creator, con y sin la skill).

- M22: prompts para Flux sin descriptores que invitan rótulos, restricciones en positivo («textless wordless») y `visual.prompt` en inglés con prioridad sobre la descripción. La primera prueba real generó letras ilegibles; tras el cambio desaparecieron.
- M06/M17: los diagramas científicos no se generan con IA (Flux produce imágenes plausibles pero inexactas); `validate-deliverables` lista cada imagen generada para revisión humana.
- M10: la aprobación de publicación exige `--file` y queda ligada al hash de la versión que el usuario revisó; si el archivo cambia, `publish` lo detecta.
- M27: en video, Blender solo cuenta como fallback si hay una escena aplicable (`--blender-scene`); si no, el fallback honesto es `camera_move_on_still`.
- `status` ya no falla cuando aún no existe `qa.json` (`load_json` con centinela).
- M12: léxico de ciencia ampliado (escarcha, hielo, nieve, vapor, tormenta…).
- Carrusel: cada línea se coloca según la caja real del glifo, de modo que mayúsculas como «U», «A» o «J», que sobresalen 1–2 px de su origen, no salgan del margen seguro; prueba `AT07.test_carousel_glyph_overhang`.
- T03/T04: la escritura atómica de JSON reintenta hasta 12 veces si Windows retiene el destino un instante (WinError 5 por antivirus o indexador); el archivo previo queda intacto.
- Pruebas: regresiones para cada hallazgo; cada archivo de prueba funciona también por separado; prueba real de Reel con 5 imágenes de ComfyUI.

## 1.0.0-rc.1 · 2026-11-28

Primera candidata construida a partir de `SCME-MAESTRO-v1.0.0.md` y de las skills originales `guiones-con-mi-voz` y `reels-personalizados` (no incluidas en la versión pública).

- 42 módulos con contrato completo (propósito, entradas, salidas, dependencias, activación, fallback, validación, prueba) y registro versionado.
- 10 mejoras técnicas (T01–T10) implementadas en `scripts/scme/`.
- Reglas R01–R18 y RV1–RV8 con su punto de control.
- Catálogos: 38 estilos visuales en 6 familias (con alias deduplicados), 22 técnicas de animación con tipo de movimiento real y estado, 16 estilos vocales y 5 modos de voz.
- Invocación vacía (diálogo textual), directa, inteligente e híbrida, con modo completo por defecto y carga selectiva de módulos.
- Adaptadores reales: FFmpeg, Blender (4 escenas originales), ComfyUI local, Pillow, Windows SAPI, faster-whisper (decodificación propia para evitar la incompatibilidad de PyAV), InkWave `inkwave-1` con verificación de importación en solo lectura.
- Contratos sin motor: video IA, publicación (bloqueada por diseño), herramientas manuales.
- `fit-audio`: ajusta los segundos de escena a la narración medida; nunca recorta la voz.
- Validadores de guion, investigación, consistencia, descripciones, entregables; checkpoints por escena con hash; logger sin secretos; presupuesto 0 por defecto; aprobaciones de publicación.
- Voz: consentimiento opt-in, muestras copiadas al directorio privado, feedback aprobado con versiones, diff y rollback.
- Empaquetado con escaneo de privacidad; instalador con simulación por defecto y respaldo.
- Pruebas unitarias y de aceptación AT01–AT15 con evidencia.

Pendiente para declarar 1.0.0 estable: pruebas con métricas reales de Insights y verificación de límites de plataforma marcados `por_verificar`.
