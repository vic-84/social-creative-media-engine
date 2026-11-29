"""Adaptador Blender (headless): renders y animación 3D real con escenas originales."""
from __future__ import annotations

import json
from pathlib import Path

from ..detect import find_blender
from ..errors import SCMEError, ToolUnavailable
from ..util import run, save_json
from . import ffmpeg as ff

SCENES = ("voxel_build", "orbit_object", "exploded_view", "planet_system")
SCRIPT = Path(__file__).with_name("blender_scenes.py")


def render(spec: dict, out_dir, timeout: int = 1800) -> dict:
    blender = find_blender()
    if not blender:
        raise ToolUnavailable("Blender no está disponible.", action="Usa composición 2D (Pillow) o movimiento de cámara sobre imagen y decláralo.")
    if spec.get("scene") not in SCENES:
        raise SCMEError(f"Escena desconocida {spec.get('scene')}. Opciones: {', '.join(SCENES)}", code="bad_scene")
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = {**spec, "out_dir": str(out_dir)}
    spec_path = save_json(out_dir / "spec.json", spec)
    res = run([blender, "-b", "--factory-startup", "-noaudio", "-P", str(SCRIPT), "--", str(spec_path)], timeout=timeout)
    result_file = out_dir / "result.json"
    if res.returncode != 0 or not result_file.exists():
        tail = "\n".join((res.stdout + res.stderr).strip().splitlines()[-12:])
        raise SCMEError(f"Blender no terminó el render: {tail}", code="blender_failed", action="Revisa spec.json y prueba engine=workbench.")
    result = json.loads(result_file.read_text(encoding="utf-8"))
    frames = sorted(out_dir.glob("frame_*.png"))
    result["frame_files"] = len(frames)
    if result["frames"] > 1:
        if len(frames) != result["frames"]:
            raise SCMEError(f"Se esperaban {result['frames']} fotogramas y hay {len(frames)}.", code="blender_frames")
        clip = ff.image_sequence(out_dir / "frame_%04d.png", out_dir / "clip.mp4", fps=result["fps"], w=result["width"], h=result["height"])
        result["clip"] = clip.name
        # Animación real solo si un motor movió objetos; si solo se movió la cámara es camera_move.
        result["motion_kind"] = "real_animation" if result["animated_mesh_objects"] > 0 else ("camera_move" if result["camera_animated"] else "none")
    else:
        result["still"] = "still.png"
        result["motion_kind"] = "render_estatico"
    save_json(result_file, result)
    return result
