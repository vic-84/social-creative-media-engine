# Flujo · Voz y aprendizaje de preferencias

Lee antes `core/privacy-voice.md`. Resumen operativo:

1. Pregunta si quiere que SCME aprenda su estilo. Solo con un sí explícito: `voice init --project <p>` y `voice consent --yes --scope escritura[,muestras]`.
2. Muestras: solo archivos que el usuario entregue; `voice add-sample <archivo>` (copia, no mueve).
3. Transcripción local: `transcribe <audio> --out t.json` (sin red; modelo en caché).
4. `voice analyze t.json|texto` → métricas; propone cambios y espera aprobación.
5. `voice feedback --change "habitual_words+=revisa; avoid+=checa" --reason "…" --approved` → nueva versión. Informa «perfil actualizado a vN», nunca «voz entrenada».
6. `voice diff v1 v2`, `voice rollback v1`, `voice disable`, `voice delete-samples --yes`, `voice revoke`.
7. Narración: voz propia con guía de grabación o sintética genérica; nunca imitación de una persona identificable.
