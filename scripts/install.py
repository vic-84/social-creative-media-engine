#!/usr/bin/env python3
"""Instalación controlada de SCME. Sin --yes solo muestra el plan (no copia nada).

Destinos:
  codex           ~/.agents/skills/social-creative-media-engine   (Codex, alcance de usuario)
  claude          ~/.claude/skills/social-creative-media-engine   (Claude Code, alcance de usuario)
  codex-repo      <dest>/.agents/skills/social-creative-media-engine
  claude-project  <dest>/.claude/skills/social-creative-media-engine
  custom          --dest es la carpeta final
"""
import argparse
import json
import shutil
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

from scme.packager import scan, skill_files  # noqa: E402
from scme.util import SKILL_ROOT, VERSION, run, sha256  # noqa: E402

NAME = "social-creative-media-engine"


def destination(target, dest):
    home = Path.home()
    if target == "codex":
        return home / ".agents" / "skills" / NAME
    if target == "claude":
        return home / ".claude" / "skills" / NAME
    if not dest:
        sys.exit(f"--dest es obligatorio con --target {target}")
    base = Path(dest).resolve()
    return {"codex-repo": base / ".agents" / "skills" / NAME, "claude-project": base / ".claude" / "skills" / NAME, "custom": base}[target]


def verify(installed: Path) -> dict:
    files = skill_files(SKILL_ROOT)
    mismatched = [p.relative_to(SKILL_ROOT).as_posix() for p in files
                  if not (installed / p.relative_to(SKILL_ROOT)).is_file() or sha256(installed / p.relative_to(SKILL_ROOT)) != sha256(p)]
    front = (installed / "SKILL.md").read_text(encoding="utf-8").split("---")[1] if (installed / "SKILL.md").exists() else ""
    res = run([sys.executable, "-B", str(installed / "scripts" / "scme.py"), "modules", "--validate"], timeout=120)
    return {"installed": str(installed), "files_checked": len(files), "mismatched": mismatched, "name_ok": f"name: {NAME}" in front,
            "modules_validate_exit": res.returncode, "ok": not mismatched and f"name: {NAME}" in front and res.returncode == 0}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", choices=["codex", "claude", "codex-repo", "claude-project", "custom"])
    ap.add_argument("--dest")
    ap.add_argument("--yes", action="store_true", help="aplicar (sin esto es una simulación)")
    ap.add_argument("--verify", action="store_true", help="comparar una instalación existente con esta copia")
    ap.add_argument("--agents", action="store_true", help="copiar los subagentes opcionales (agents/claude/*.md) a ~/.claude/agents/")
    a = ap.parse_args()
    if a.agents:
        src = sorted((SKILL_ROOT / "agents" / "claude").glob("*.md"))
        dst = Path(a.dest) if a.dest else Path.home() / ".claude" / "agents"
        plan = {"destination": str(dst), "agents": [p.name for p in src], "applied": False}
        if a.yes:
            dst.mkdir(parents=True, exist_ok=True)
            for p in src:
                t = dst / p.name
                if t.exists() and sha256(t) != sha256(p):
                    shutil.copy2(t, t.with_suffix(f".bak-{time.strftime('%Y%m%d-%H%M%S')}"))
                shutil.copy2(p, t)
            plan.update(applied=True, verified=all((dst / p.name).is_file() and sha256(dst / p.name) == sha256(p) for p in src))
        else:
            plan["note"] = "Simulación: repite con --yes para copiar."
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    if a.verify:
        target = destination(a.target, a.dest) if a.target else Path(a.dest)
        print(json.dumps(verify(target), ensure_ascii=False, indent=2))
        return 0
    if not a.target:
        ap.error("indica --target")
    dest = destination(a.target, a.dest)
    files = skill_files(SKILL_ROOT)
    findings = scan(SKILL_ROOT, files)
    plan = {"version": VERSION, "source": str(SKILL_ROOT), "destination": str(dest), "files": len(files),
            "existing_install": dest.exists(), "privacy_findings": findings, "applied": False}
    if findings:
        plan["error"] = "El paquete tiene elementos no distribuibles; no se instala."
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 1
    if not a.yes:
        plan["note"] = "Simulación: no se copió nada. Repite con --yes para instalar."
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    if dest.exists():
        backups = dest.parent / ".scme-backups"
        backups.mkdir(parents=True, exist_ok=True)
        zpath = backups / f"{NAME}-{time.strftime('%Y%m%d-%H%M%S')}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in dest.rglob("*"):
                if p.is_file():
                    z.write(p, p.relative_to(dest).as_posix())
        plan["backup"] = str(zpath)
        shutil.rmtree(dest)
    for p in files:
        target = dest / p.relative_to(SKILL_ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, target)
    plan["applied"] = True
    plan["verification"] = verify(dest)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0 if plan["verification"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
