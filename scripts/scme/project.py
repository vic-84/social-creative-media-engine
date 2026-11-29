"""Estructura de proyecto de producción (fuera de la carpeta de la skill)."""
from __future__ import annotations

from pathlib import Path

from .errors import PrivacyViolation
from .util import SKILL_ROOT, load_json, now_iso, save_json

SUBDIRS = ("assets/originals", "assets/derived", "audio", "renders", "deliverables", "logs", "versions")


def ensure_outside_skill(path) -> Path:
    path = Path(path).resolve()
    try:
        path.relative_to(SKILL_ROOT)
    except ValueError:
        return path
    raise PrivacyViolation("Los proyectos y datos privados no pueden vivir dentro de la carpeta de la skill.",
                           action="Elige una carpeta de trabajo fuera de social-creative-media-engine/.")


def init_project(folder, config: dict | None = None) -> Path:
    root = ensure_outside_skill(folder)
    root.mkdir(parents=True, exist_ok=True)
    for sub in SUBDIRS:
        (root / sub).mkdir(parents=True, exist_ok=True)
    project_file = root / "project.json"
    if config is not None:
        config = {**config, "initialized": now_iso()}
        save_json(project_file, config)
    elif not project_file.exists():
        save_json(project_file, {"schema_version": "1.0", "initialized": now_iso(), "params": {}, "degradations": [], "routes": []})
    for name, default in (("manifest.json", {"schema_version": "1.0", "assets": []}),
                          ("approvals.json", {"schema_version": "1.0", "approvals": []}),
                          ("budget.json", {"schema_version": "1.0", "currency": "MXN", "authorized_total": 0.0,
                                           "authorizations": [], "estimates": [], "charges": []})):
        if not (root / name).exists():
            save_json(root / name, default)
    gitignore = root / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text(".scme-private/\n*.wav\naudio/\n", encoding="utf-8")
    return root


def load(folder, name: str = "project.json", default=None):
    return load_json(Path(folder) / name, default=default)


def save(folder, name: str, data) -> Path:
    return save_json(Path(folder) / name, data)


def private_dir(folder) -> Path:
    import os
    env = os.environ.get("SCME_PRIVATE_DIR")
    project = load(folder, default={}) if Path(folder, "project.json").exists() else {}
    chosen = Path(env) if env else Path(project.get("private_dir") or Path(folder) / ".scme-private")
    return ensure_outside_skill(chosen)
