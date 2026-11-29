"""Adaptador opcional InkWave Reel Studio, formato exacto `inkwave-1`.

SCME no depende de InkWave: este módulo solo exporta un paquete y, si la app está instalada,
verifica la importación llamando a su propio validador en solo lectura (sin escribir bytecode).
Contrato leído de src/inkwave_studio/creator/prompt_import.py (ver adapters/inkwave.md).
"""
from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path

from ..detect import find_inkwave_dir, inkwave_python
from ..errors import ToolUnavailable
from ..util import load_json, run, save_json, word_count

STYLES = ("brand", "warm", "tech")  # estilos del adaptador, no del catálogo artístico
MOTIONS_MASTER = ("zoom_in", "zoom_out", "still")
MOTIONS_APP = MOTIONS_MASTER + ("pan_left", "pan_right")
PRODUCTIONS = ("cinematic", "explainer", "cartoon", "ai_video", "product", "carousel", "classic")
OUTPUTS = ("vertical", "portrait", "square", "landscape")
EXTENSIONS = (".jpg", ".jpeg", ".png", ".mp4")
BAD_NAME = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def _clean_narration(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", text or "").replace("/", " ")).strip()


def _motion(scene: dict) -> str:
    m = scene.get("motion") or {}
    param = (m.get("params") or {}).get("motion") or m.get("ffmpeg")
    if m.get("technique") == "sin_animacion":
        return "still"
    if param in MOTIONS_APP:
        return param
    return "still" if (scene.get("visual") or {}).get("kind") in ("clip_real", "render_3d") else "zoom_in"


def build_package(plan: dict, project_dir, style: str = "tech", music: bool = False, production: str = "cinematic",
                  output: str = "vertical", motions=MOTIONS_MASTER) -> tuple[dict, Path]:
    """Crea <proyecto>/inkwave/ con el JSON y copias de los recursos con nombre sin ruta."""
    project_dir = Path(project_dir)
    manifest = load_json(project_dir / "manifest.json", default={"assets": []})
    by_scene = {}
    for a in manifest["assets"]:
        if a.get("scene") and a.get("role") in ("scene_visual", "render") and Path(a["path"]).suffix.lower() in EXTENSIONS:
            by_scene[a["scene"]] = a
    folder = project_dir / "inkwave"
    folder.mkdir(exist_ok=True)
    scenes = []
    for s in plan["scenes"]:
        asset = by_scene.get(s["n"])
        image = ""
        if asset:
            src = project_dir / asset["path"]
            image = f"{s['n']:02d}-{(s.get('role') or 'escena')}{src.suffix.lower()}"
            shutil.copy2(src, folder / image)
        motion = _motion(s)
        if motion not in motions:
            motion = "zoom_in" if motion.startswith("pan") else "still"
        scenes.append({"title": (s.get("title") or s.get("on_screen_text") or s.get("role", "Escena")).strip()[:75],
                       "seconds": s["seconds"], "narration": _clean_narration(s.get("narration", "")), "image": image,
                       "visual_description": ((s.get("visual") or {}).get("description") or "")[:2000], "motion": motion})
    pkg = {"format": "inkwave-1", "title": plan["title"][:75], "duration": sum(x["seconds"] for x in scenes), "style": style,
           "music": bool(music), "production": production, "output": output, "scenes": scenes,
           "sources": [{"title": x.get("title"), "url": x.get("url")} for x in plan.get("sources", [])]}
    path = save_json(folder / "inkwave-1.json", pkg)
    return pkg, path


def validate_package(pkg: dict, folder=None, motions=MOTIONS_APP) -> list[str]:
    """Réplica del contrato de la app (versión revisada el 28/11/2026) para validar sin InkWave instalado."""
    e = []
    if not isinstance(pkg, dict) or pkg.get("format") != "inkwave-1":
        return ["format debe ser exactamente «inkwave-1»."]
    title, duration = pkg.get("title"), pkg.get("duration")
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 75:
        e.append("title de 1 a 75 caracteres.")
    if type(duration) is not int or duration < 4:
        e.append("duration entero ≥ 4.")
    if pkg.get("style", "brand") not in STYLES:
        e.append("style debe ser brand, warm o tech.")
    if type(pkg.get("music", False)) is not bool:
        e.append("music debe ser true o false.")
    if pkg.get("production", "cinematic") not in PRODUCTIONS:
        e.append("production no admitida.")
    if pkg.get("output", "vertical") not in OUTPUTS:
        e.append("output no admitido.")
    scenes = pkg.get("scenes")
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 40:
        return e + ["Entre 1 y 40 escenas."]
    carousel = pkg.get("production") == "carousel"
    for i, s in enumerate(scenes, 1):
        sec, name, narr = s.get("seconds"), s.get("image", ""), s.get("narration", "")
        if type(sec) is not int or not 4 <= sec <= 30:
            e.append(f"Escena {i}: seconds entero de 4 a 30.")
            continue
        if not isinstance(s.get("title"), str) or not s["title"].strip() or len(s["title"].strip()) > 75:
            e.append(f"Escena {i}: título de 1 a 75 caracteres.")
        if s.get("motion", "zoom_in") not in motions:
            e.append(f"Escena {i}: motion debe ser {', '.join(motions)}.")
        if len(s.get("visual_description", "")) > 2000:
            e.append(f"Escena {i}: visual_description ≤ 2000 caracteres.")
        if not carousel:
            if not narr.split():
                e.append(f"Escena {i}: falta narración.")
            elif word_count(narr) > sec * 3 or len(" ".join(narr.split())) > sec * 24:
                e.append(f"Escena {i}: narración demasiado larga para {sec} s.")
        if name:
            if BAD_NAME.search(name) or Path(name).name != name:
                e.append(f"Escena {i}: image debe ser un nombre de archivo sin ruta.")
            elif Path(name).suffix.lower() not in EXTENSIONS:
                e.append(f"Escena {i}: image debe ser JPG, JPEG, PNG o MP4.")
            elif folder is not None and not (Path(folder) / name).is_file():
                e.append(f"Escena {i}: no existe {name} en la carpeta.")
        else:
            e.append(f"Escena {i}: falta image (la producción cinematic usa un recurso por escena).")
    if type(duration) is int and sum(s.get("seconds", 0) for s in scenes if type(s.get("seconds")) is int) != duration:
        e.append("La suma de seconds debe ser exactamente duration.")
    return e


VERIFY_CODE = r"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from inkwave_studio.creator.prompt_import import import_prompt
text = open(sys.argv[2], encoding='utf-8').read()
try:
    r = import_prompt(text, sys.argv[3])
    print(json.dumps({"ok": True, "title": r["title"], "scenes": len(r["scenes"]), "duration": sum(s["seconds"] for s in r["scenes"]),
                      "motions": [s["motion"] for s in r["scenes"]], "production": r["production"], "output": r["output"]}))
except ValueError as exc:
    print(json.dumps({"ok": False, "error": str(exc)}))
"""


def verify_import(package_path, folder, app_dir=None) -> dict:
    """Llama al validador real de InkWave sin modificar la app (no escribe bytecode ni archivos)."""
    app_dir = Path(app_dir) if app_dir else find_inkwave_dir()
    py = inkwave_python()
    if not app_dir or not py:
        raise ToolUnavailable("InkWave o su Python 3.13 no están disponibles.", action="La validación queda con la réplica del contrato (validate_package).")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "QT_QPA_PLATFORM": "offscreen"}
    res = run([*py, "-B", "-c", VERIFY_CODE, str(app_dir / "src"), str(package_path), str(Path(folder).resolve())], timeout=180, env=env)
    line = (res.stdout or "").strip().splitlines()[-1] if res.stdout.strip() else ""
    try:
        data = json.loads(line)
    except json.JSONDecodeError:
        data = {"ok": False, "error": (res.stderr or res.stdout)[-600:]}
    data["app_dir"] = app_dir.name
    return data
