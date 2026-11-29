"""Registro de módulos M01–M42: lectura de encabezados, validación y activación (T05, T08)."""
from __future__ import annotations

import re
from pathlib import Path

from .util import SKILL_ROOT, VERSION, load_json, save_json

MODULES_DIR = SKILL_ROOT / "modules"
REGISTRY = MODULES_DIR / "registry.json"
SECTIONS = ("Propósito", "Entradas", "Salidas", "Dependencias", "Activación", "Fallback", "Validación", "Prueba")
FIELDS = ("id", "name", "version", "depends", "modes", "implementation", "test")

# Módulos que no aplican a cierto formato o configuración (el modo completo no ejecuta los 42 a ciegas).
FORMAT_SKIP = {
    "carrusel": {"M04", "M16", "M21", "M34", "M38", "M39", "M40", "M41", "M42"},
    "post": {"M04", "M16", "M21", "M34", "M38", "M39", "M40", "M41", "M42"},
}
VOICE_MODULES = {"M04", "M39", "M40", "M41", "M42"}
RESEARCH_MODULES = {"M01", "M20"}
ON_DEMAND = {"M11", "M30", "M23", "M24", "M39", "M40", "M42"}  # se activan por petición o datos, no por defecto


def parse_front_matter(text: str) -> dict:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            data[key.strip()] = [v.strip() for v in value[1:-1].split(",") if v.strip()]
        else:
            data[key.strip()] = value
    return data


def module_files():
    return sorted(MODULES_DIR.glob("M[0-9][0-9]-*.md"))


def build_registry() -> dict:
    modules = []
    for f in module_files():
        meta = parse_front_matter(f.read_text(encoding="utf-8"))
        meta["file"] = f"modules/{f.name}"
        modules.append(meta)
    return {"schema_version": "1.0", "skill_version": VERSION, "modules": modules}


def index_markdown(reg: dict) -> str:
    lines = ["# Índice de módulos M01–M42", "", "Generado con `python scripts/scme.py modules --rebuild`. Lee solo los módulos que lista `project.json → modules`.", "",
             "| ID | Módulo | Depende de | Modos | Archivo |", "|---|---|---|---|---|"]
    for m in reg["modules"]:
        lines.append(f"| {m['id']} | {m['name']} | {', '.join(m.get('depends', [])) or '—'} | {', '.join(m.get('modes', []))} | `{m['file'].split('/')[-1]}` |")
    return "\n".join(lines) + "\n"


def write_registry() -> Path:
    reg = build_registry()
    (MODULES_DIR / "README.md").write_text(index_markdown(reg), encoding="utf-8", newline="\n")
    return save_json(REGISTRY, reg)


def registry() -> dict:
    return load_json(REGISTRY) if REGISTRY.exists() else build_registry()


def validate_modules() -> list[str]:
    errors = []
    files = module_files()
    ids = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        meta = parse_front_matter(text)
        for field in FIELDS:
            if field not in meta or (field != "depends" and not meta.get(field)):
                errors.append(f"{f.name}: falta '{field}' en el encabezado")
        ids.append(meta.get("id"))
        for section in SECTIONS:
            if f"**{section}" not in text:
                errors.append(f"{f.name}: falta la sección {section}")
        for key in ("implementation", "test"):
            target = meta.get(key, "").split("::")[0].split("#")[0]
            if target and not (SKILL_ROOT / target).exists():
                errors.append(f"{f.name}: {key} apunta a un archivo inexistente: {target}")
        for dep in meta.get("depends", []):
            if not re.fullmatch(r"M\d\d", dep):
                errors.append(f"{f.name}: dependencia inválida {dep}")
    expected = [f"M{n:02d}" for n in range(1, 43)]
    if sorted(i for i in ids if i) != expected:
        errors.append(f"Se esperaban M01–M42; encontrados: {sorted(i for i in ids if i)}")
    if REGISTRY.exists():
        if load_json(REGISTRY).get("modules") != build_registry()["modules"]:
            errors.append("modules/registry.json desactualizado: ejecuta `scme.py modules --rebuild`")
    return errors


def activation(mode: str, fmt: str = "reel", voice: str = "sintetica", research: bool = True, extra: set | None = None) -> list[str]:
    selected = []
    for m in registry()["modules"]:
        if mode not in m.get("modes", []):
            continue
        mid = m["id"]
        if mid in FORMAT_SKIP.get(fmt, set()):
            continue
        if voice == "ninguna" and mid in VOICE_MODULES:
            continue
        if not research and mid in RESEARCH_MODULES:
            continue
        if mode == "completo" and mid in ON_DEMAND and mid not in (extra or set()):
            continue
        selected.append(mid)
    for mid in sorted(extra or set()):
        if mid not in selected:
            selected.append(mid)
    return sorted(selected)


def module_path(mid: str) -> str | None:
    return next((m["file"] for m in registry()["modules"] if m["id"] == mid), None)
