"""Utilidades de prueba. Los proyectos de prueba se crean fuera de la skill (directorio temporal o SCME_EVIDENCE_DIR)."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
sys.dont_write_bytecode = True

from scme.detect import comfyui_url, find_blender, find_inkwave_dir, inkwave_python, whisper_models  # noqa: E402
from scme.util import which  # noqa: E402

FIXTURES = SKILL / "tests" / "fixtures"
TEMPLATES = SKILL / "templates"
REAL = os.environ.get("SCME_TEST_REAL", "1") != "0"

HAS_PIL = importlib.util.find_spec("PIL") is not None
HAS_FFMPEG = bool(which("ffmpeg") and which("ffprobe"))
HAS_BLENDER = REAL and bool(find_blender())
HAS_SAPI = REAL and os.name == "nt"
HAS_WHISPER = REAL and importlib.util.find_spec("faster_whisper") is not None and any(m.endswith("small") for m in whisper_models())
HAS_INKWAVE = REAL and bool(find_inkwave_dir()) and bool(inkwave_python())


def comfy_up() -> bool:
    import urllib.request
    try:
        with urllib.request.urlopen(comfyui_url() + "/system_stats", timeout=2):
            return True
    except Exception:
        return False


def load(name):
    base = FIXTURES if (FIXTURES / name).exists() else TEMPLATES
    return json.loads((base / name).read_text(encoding="utf-8"))


def workdir(name: str) -> Path:
    """Carpeta de evidencia persistente si SCME_EVIDENCE_DIR está definido; si no, temporal."""
    root = os.environ.get("SCME_EVIDENCE_DIR")
    if root:
        d = Path(root) / name
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        return d
    return Path(tempfile.mkdtemp(prefix=f"scme-{name}-"))


def evidence(folder: Path, name: str, data):
    (Path(folder) / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def make_project(name: str, plan: dict, tokens=None, brief: dict | None = None) -> Path:
    from scme.invocation import resolve
    from scme.project import init_project
    root = workdir(name)
    cfg = resolve(tokens or [f"tema={plan.get('topic') or plan['title']}"])
    init_project(root, cfg)
    (root / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    if brief:
        (root / "brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
    return root


def add_composed_images(root: Path, plan: dict, palette=None):
    """Recursos reales compuestos con Pillow (origen 'compuesto'), uno por escena."""
    from scme.assets import Manifest
    from scme.carousel import compose_card
    man = Manifest(root)
    for s in plan["scenes"]:
        out = root / "assets" / "originals" / f"{s['n']:02d}-{s['role']}.png"
        compose_card(out, s.get("on_screen_text") or s.get("title") or plan["title"], (s.get("visual") or {}).get("description", "")[:80],
                     palette=palette, size=(1080, 1920), label=s.get("label") or "Ilustración")
        man.register(out, role="scene_visual", scene=s["n"], origin="compuesto", engine="pillow", license="propia (composición SCME)", permission="propio")
    return man
