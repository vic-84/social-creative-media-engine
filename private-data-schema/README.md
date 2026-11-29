# Esquema del directorio privado (vacío a propósito)

Esta carpeta solo muestra la estructura que `scme.py voice init` y `scme.py brand create` crean **fuera** de la skill, en `<proyecto>/.scme-private/` o en `SCME_PRIVATE_DIR`. Nunca guardes aquí datos reales: el empaquetador rechaza audio, perfiles y consentimientos en el paquete distribuible.

| Carpeta | Contenido real (solo en el directorio privado) |
|---|---|
| `profiles/` | `voice-profile.json` (perfil de escritura vigente) |
| `samples/` | muestras voluntarias del usuario + `index.json` (hash, fecha, uso permitido) |
| `transcriptions/` | transcripciones locales |
| `feedback/` | `feedback.jsonl` (correcciones, aprobadas o propuestas) |
| `quality-reports/` | informes de M41 |
| `versions/` | `voice-profile-vN.json` |
| `consent/` | `consent.json` (opt-in, alcance, historial, revocación) |
| `brands/` | `<id>/brand.json` y `versions/brand-vN.json` |
| `learning/` | `proposals.json` de M30 |
