"""Revisión visual (M06, M09, M36) y de guion (M09, M19): prepara qué mirar y valida el dictamen del revisor.

La revisión la hace un agente con visión (subagente `scme-revisor-visual` si la plataforma lo admite)
o el propio agente/persona. El script no juzga imágenes: arma la lista, extrae fotogramas y
comprueba que el dictamen esté completo y bien formado.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .assets import Manifest
from .util import load_json, now_iso, save_json

VERDICTS = ("ok", "regenerar", "revision_humana")
CHECKS = ["texto ilegible o inventado", "ilustra lo que describe la escena", "anatomía y objetos deformes",
          "logos, marcas o assets de terceros", "personas reales identificables", "continuidad con la biblia visual",
          "texto legible y dentro del margen seguro (láminas)"]
SCRIPT_VERDICTS = ("aprobado", "cambios")
SEVERITIES = ("alta", "media", "baja")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".m4v"}


def prepare(project_dir) -> dict:
    root = Path(project_dir)
    plan = load_json(root / "plan.json", default={})
    brief = load_json(root / "brief.json", default={})
    units = {u["n"]: u for u in (plan.get("scenes") or plan.get("slides") or [])}
    man = Manifest(root)
    frames_dir = root / "review" / "frames"
    items = []
    for n, unit in sorted(units.items()):
        asset = man.for_scene(n, roles=("slide", "scene_visual", "render", "scene_clip"))
        if not asset:
            continue
        src = root / asset["path"]
        target = asset["path"]
        if src.suffix.lower() in VIDEO_EXT:
            from .adapters import ffmpeg as ff
            frames_dir.mkdir(parents=True, exist_ok=True)
            mid = max(0.5, (asset.get("duration") or unit.get("seconds", 4)) / 2)
            out = frames_dir / f"scene-{n:02d}.png"
            ff.extract_frame(src, mid, out)
            target = out.relative_to(root).as_posix()
        elif src.suffix.lower() not in IMAGE_EXT:
            continue
        visual = unit.get("visual") or {}
        items.append({"scene": n, "file": target, "source": asset["path"], "origin": asset.get("origin"),
                      "expected": visual.get("description") or unit.get("title", ""), "kind": visual.get("kind"),
                      "on_screen_text": unit.get("on_screen_text") or unit.get("title", ""), "label": unit.get("label")})
    todo = {"schema_version": "1.0", "created": now_iso(), "checks": CHECKS,
            "palette": brief.get("palette"), "subjects": (brief.get("continuity_bible") or {}).get("subjects", {}),
            "items": items, "output": "visual-review.json",
            "instructions": "Abre cada imagen, aplica los checks y escribe visual-review.json con un dictamen por escena (ok | regenerar | revision_humana) y la evidencia observada."}
    save_json(root / "review" / "visual-review.todo.json", todo)
    return todo


def validate_review(project_dir) -> dict:
    """Comprueba que visual-review.json cubra todos los ítems con dictamen válido y evidencia."""
    root = Path(project_dir)
    todo = load_json(root / "review" / "visual-review.todo.json", default=None)
    review = load_json(root / "review" / "visual-review.json", default=None)
    errors = []
    if todo is None:
        return {"ok": False, "errors": ["Falta review/visual-review.todo.json: ejecuta `scme.py review-visual <proyecto>`."]}
    if review is None:
        return {"ok": False, "errors": ["Falta review/visual-review.json (dictamen del revisor)."]}
    got = {i.get("scene"): i for i in review.get("items", [])}
    for item in todo["items"]:
        r = got.get(item["scene"])
        if not r:
            errors.append(f"Escena {item['scene']}: sin dictamen.")
            continue
        if r.get("verdict") not in VERDICTS:
            errors.append(f"Escena {item['scene']}: dictamen inválido {r.get('verdict')}.")
        if not r.get("evidence"):
            errors.append(f"Escena {item['scene']}: falta evidence (qué se observó).")
        if r.get("verdict") != "ok" and not r.get("issues"):
            errors.append(f"Escena {item['scene']}: dictamen {r.get('verdict')} sin issues.")
    summary = {v: sum(1 for r in got.values() if r.get("verdict") == v) for v in VERDICTS}
    return {"ok": not errors, "errors": errors, "summary": summary, "reviewer": review.get("reviewer")}


def checks_for_validator(project_dir) -> list[dict] | None:
    """Convierte un dictamen válido en checks de validate-deliverables; None si no hay revisión."""
    root = Path(project_dir)
    if not (root / "review" / "visual-review.json").exists():
        return None
    res = validate_review(root)
    if not res["ok"]:
        return [{"area": "visual", "check": f"revisión visual incompleta: {e}", "status": "error", "evidence": ""} for e in res["errors"]]
    out = []
    for r in load_json(root / "review" / "visual-review.json")["items"]:
        status = {"ok": "ok", "regenerar": "error", "revision_humana": "revision_humana"}[r["verdict"]]
        issues = "; ".join(r.get("issues") or [])
        out.append({"area": "visual", "check": f"escena {r['scene']}: revisión visual {r['verdict']}" + (f" ({issues})" if issues else ""),
                    "status": status, "evidence": r.get("evidence", "")})
    return out


def script_fingerprint(plan: dict) -> str:
    """Huella del contenido del guion. Ignora `duration` y `seconds`: `fit-audio` los ajusta sin cambiar lo que se revisó."""
    content = {k: v for k, v in plan.items() if k != "duration"}
    if isinstance(content.get("scenes"), list):
        content["scenes"] = [{k: v for k, v in s.items() if k != "seconds"} if isinstance(s, dict) else s for s in content["scenes"]]
    return hashlib.sha256(json.dumps(content, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def validate_script_review(project_dir) -> dict:
    """Comprueba que script-review.json esté bien formado, sea coherente y corresponda al guion actual."""
    root = Path(project_dir)
    path = root / "review" / "script-review.json"
    if not path.is_file():
        return {"ok": False, "blocks_delivery": False, "errors": ["Falta review/script-review.json (dictamen del revisor de guion)."]}
    try:
        review = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        return {"ok": False, "blocks_delivery": True, "errors": [f"review/script-review.json no es JSON válido: {exc}"]}
    if not isinstance(review, dict) or not isinstance(review.get("findings"), list):
        return {"ok": False, "blocks_delivery": True, "errors": ["script-review.json: se espera un objeto con la lista findings."]}
    errors, findings, verdict = [], review["findings"], review.get("verdict")
    if verdict not in SCRIPT_VERDICTS:
        errors.append(f"Dictamen inválido: {verdict}.")
    for i, f in enumerate(findings, 1):
        if not isinstance(f, dict):
            errors.append(f"Hallazgo {i}: se espera un objeto.")
            continue
        if f.get("severity") not in SEVERITIES:
            errors.append(f"Hallazgo {i}: severidad inválida {f.get('severity')}.")
        if not f.get("issue"):
            errors.append(f"Hallazgo {i}: falta issue.")
    summary = {s: sum(1 for f in findings if isinstance(f, dict) and f.get("severity") == s) for s in SEVERITIES}
    if verdict == "aprobado" and summary["alta"]:
        errors.append(f"Dictamen incoherente: aprobado con {summary['alta']} hallazgo(s) de severidad alta.")
    if verdict == "cambios" and not summary["alta"]:
        errors.append("Dictamen incoherente: cambios sin hallazgos de severidad alta.")
    current = script_fingerprint(load_json(root / "plan.json", default={}))
    if not review.get("script_fingerprint"):
        errors.append("Falta script_fingerprint (lo imprime validate-plan): no se sabe qué versión del guion se revisó.")
    elif review["script_fingerprint"] != current:
        errors.append("El guion cambió después del dictamen: vuelve a pasar el revisor de guion.")
    return {"ok": not errors, "errors": errors, "verdict": verdict, "blocks_delivery": bool(errors) or verdict == "cambios",
            "summary": summary, "reviewer": review.get("reviewer"), "script_fingerprint": current}


def script_checks_for_validator(project_dir) -> list[dict] | None:
    """Convierte el dictamen de guion en checks de validate-deliverables; None si no hay dictamen (es opcional)."""
    path = Path(project_dir) / "review" / "script-review.json"
    if not path.exists():
        return None
    res = validate_script_review(project_dir)
    if not res["ok"]:
        return [{"area": "narrativo", "check": f"revisión de guion no válida: {e}", "status": "error", "evidence": "review/script-review.json"} for e in res["errors"]]
    out = [{"area": "narrativo", "check": f"revisión de guion: {res['verdict']}", "status": "error" if res["verdict"] == "cambios" else "ok",
            "evidence": f"{res['summary']['alta']} alta, {res['summary']['media']} media, {res['summary']['baja']} baja"}]
    for f in json.loads(path.read_text(encoding="utf-8-sig"))["findings"]:
        if f["severity"] != "baja":
            out.append({"area": "narrativo", "check": f"guion, escena {f.get('scene', '-')}, {f.get('area', '')}: {f['issue']}",
                        "status": "error" if f["severity"] == "alta" else "aviso", "evidence": f.get("suggestion", "")})
    return out
