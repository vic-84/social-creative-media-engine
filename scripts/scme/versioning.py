"""Version Control (M31) y Update Manager (T08). Nada se actualiza sin orden explícita."""
from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

from .util import SKILL_ROOT, VERSION, load_json, now_iso, rel, save_json, sha256

PROJECT_SCHEMA = "1.0"
MIGRATIONS = {
    # "0.9": función que transforma un project.json 0.9 en 1.0
    "0.9": lambda p: {**{k: v for k, v in p.items() if k != "parametros"}, "params": p.get("parametros", p.get("params", {})), "schema_version": "1.0"},
}


def snapshot(project_dir, file, reason: str) -> dict:
    root, f = Path(project_dir), Path(project_dir) / file
    if not f.is_file():
        raise FileNotFoundError(file)
    vdir = root / "versions" / f.name
    vdir.mkdir(parents=True, exist_ok=True)
    n = max([int(p.stem[1:]) for p in vdir.glob("v*") if p.stem[1:].isdigit()] or [0]) + 1
    target = vdir / f"v{n}{f.suffix}"
    shutil.copy2(f, target)
    entry = {"file": rel(f, root), "version": n, "sha256": sha256(target), "reason": reason, "date": now_iso()}
    with open(root / "versions" / "history.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def versions(project_dir, file) -> list[dict]:
    hist = Path(project_dir) / "versions" / "history.jsonl"
    if not hist.exists():
        return []
    name = Path(file).as_posix()
    return [e for e in (json.loads(l) for l in hist.read_text(encoding="utf-8").splitlines() if l.strip()) if e["file"] == name]


def rollback(project_dir, file, version: int) -> dict:
    """Restaura vN creando antes una versión del estado actual (el historial nunca se pierde)."""
    root, f = Path(project_dir), Path(project_dir) / file
    src = root / "versions" / f.name / f"v{version}{f.suffix}"
    if not src.is_file():
        raise FileNotFoundError(f"No existe la versión v{version} de {file}")
    before = snapshot(root, file, f"estado previo al rollback a v{version}") if f.exists() else None
    shutil.copy2(src, f)
    return {"file": file, "restored": version, "sha256": sha256(f), "backup_of_current": before["version"] if before else None}


def migrate_project(data: dict) -> tuple[dict, list[str]]:
    steps = []
    while data.get("schema_version", PROJECT_SCHEMA) != PROJECT_SCHEMA:
        v = data.get("schema_version")
        if v not in MIGRATIONS:
            raise ValueError(f"No hay migración para schema_version {v}.")
        data = MIGRATIONS[v](data)
        steps.append(f"{v} → {data['schema_version']}")
    return data, steps


def skill_versions() -> dict:
    reg = load_json(SKILL_ROOT / "modules" / "registry.json", default={"modules": []})
    return {"skill": VERSION, "modules": {m["id"]: m["version"] for m in reg["modules"]}, "project_schema": PROJECT_SCHEMA}


IGNORED_PARTS = {"__pycache__", ".git", ".scme-private", "results", ".scme-backups"}


def _skill_files(base: Path):
    """Archivos de la skill sin metadatos de git, datos privados ni temporales (una instalación por `git clone` trae `.git`)."""
    return [p for p in Path(base).rglob("*") if p.is_file() and not (set(p.relative_to(base).parts) & IGNORED_PARTS)]


def plan_update(new_skill_dir, current_dir=SKILL_ROOT) -> dict:
    """Compara una versión nueva de la skill con la instalada, sin aplicar nada."""
    new, cur = Path(new_skill_dir), Path(current_dir)
    def files(base):
        return {p.relative_to(base).as_posix(): sha256(p) for p in _skill_files(base)}
    a, b = files(cur), files(new)
    return {"current": (cur / "VERSION").read_text(encoding="utf-8").strip() if (cur / "VERSION").exists() else None,
            "new": (new / "VERSION").read_text(encoding="utf-8").strip() if (new / "VERSION").exists() else None,
            "added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)), "changed": sorted(k for k in set(a) & set(b) if a[k] != b[k])}


def apply_update(new_skill_dir, current_dir, backup_dir) -> dict:
    """Respaldo ZIP de la versión actual y copia de la nueva. Solo con orden explícita del usuario."""
    plan = plan_update(new_skill_dir, current_dir)
    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)
    zpath = backup_dir / f"social-creative-media-engine-{plan['current']}-backup.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in _skill_files(current_dir):
            z.write(p, Path(p).relative_to(current_dir).as_posix())
    for relpath in plan["added"] + plan["changed"]:
        dst = Path(current_dir) / relpath
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(new_skill_dir) / relpath, dst)
    for relpath in plan["removed"]:
        (Path(current_dir) / relpath).unlink(missing_ok=True)
    return {**plan, "backup": str(zpath), "applied": now_iso()}


def rollback_update(backup_zip, current_dir) -> dict:
    current_dir = Path(current_dir)
    for p in _skill_files(current_dir):  # nunca toca .git ni datos privados
        p.unlink()
    with zipfile.ZipFile(backup_zip) as z:
        z.extractall(current_dir)
    return {"restored_from": str(backup_zip), "version": (current_dir / "VERSION").read_text(encoding="utf-8").strip()}
