# Flujo · Reel (9:16)

1. **Plan.** Escribe `plan.json` con `templates/plan.example.json` como modelo: ≥ 3 ganchos, promesa, problema o respuesta, escenas de 4–30 s, CTA. `python scripts/scme.py validate-plan <p>/plan.json --project <p>` hasta 0 errores.
2. **Brief.** `brief.json` (estilo, paleta, biblia, storyboard). `python scripts/scme.py check-consistency <p>`.
3. **Recursos por escena.**
   - Material del usuario: `python scripts/scme.py asset add <p> <archivo> --scene N --role scene_visual --origin usuario --license propia --permission propio`.
   - Imágenes generadas: `python scripts/scme.py generate-images <p>` (ComfyUI local si está encendido; si no, composición gráfica declarada).
   - 3D/voxel/vista explotada: `python scripts/scme.py blender --scene <voxel_build|orbit_object|exploded_view|planet_system> --out <p>/renders/blender-N`, luego `asset add` del `clip.mp4` con `--role render`.
4. **Voz.** Sintética: `python scripts/scme.py tts --plan <p>/plan.json --project <p> --adaptive`. Propia: genera `audio/GRABAR.md` desde el plan (frases separadas, pausas, interpretación por escena) y luego coloca `audio/scene-NN.wav`. Revisa con `python scripts/scme.py voice quality <wav> --text "…" --seconds N`. Luego `python scripts/scme.py fit-audio <p>`: mide cada narración y sube a enteros los segundos de las escenas que no alcanzan (guarda versión previa del plan y registra la decisión). La voz nunca se acelera ni se recorta.
5. **Montaje.** `python scripts/scme.py render-reel <p>` (reanuda por defecto; `--burn-subs` para subtítulos quemados).
6. **Validación.** `python scripts/scme.py validate-deliverables <p>`; corrige errores; anota la revisión humana pendiente.
7. **Opcional InkWave.** `python scripts/scme.py inkwave <p> --verify-import`. Si InkWave debe generar las escenas, añade `--autonomo`: entrega un JSON que no pide archivos (`adapters/inkwave.md`).
8. **Entrega.** `python scripts/scme.py package-project <p>` y `python scripts/scme.py status <p>`.

Guía de duración: revelación 12–18 s, explicación 25–40 s; 60–120 s solo si cada segmento aporta. El gancho vive en la escena 1.
