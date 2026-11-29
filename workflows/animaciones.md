# Flujo · Animaciones

1. Por escena, decide qué debe moverse y por qué (M34). Consulta `styles/animations.md` → `kind` y `status_v1`.
2. `camera_move` (Ken Burns, paneo, órbita de cámara) ≠ `real_animation` (objetos que se mueven). Decláralo en `scenes[].motion.kind`.
3. Blender (animación real): `python scripts/scme.py blender --scene voxel_build|orbit_object|exploded_view|planet_system --frames 72 --engine eevee --out <p>/renders/blender-N`. El resultado indica `motion_kind` real según los objetos animados.
4. IA de video (I2V/T2V): contrato sin motor en v1.0.0 → fallback `camera_move_on_still` registrado.
5. Stop motion con fotos del usuario: `python scripts/scme.py sequence "fotos/%03d.jpg" out.mp4 --fps 8`.
6. Valida continuidad y claridad en el clip (revisión humana) antes del montaje.
