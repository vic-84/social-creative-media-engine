"""Deliverable Validator (T10) y control de calidad de archivos (M09)."""
from __future__ import annotations

import re
from pathlib import Path

from .assets import Manifest
from .errors import ToolUnavailable
from .platforms import spec
from .render import clean_text
from .util import load_json, save_json


def _check(area, check, status, evidence=""):
    return {"area": area, "check": check, "status": status, "evidence": evidence}


def validate_deliverables(project_dir) -> dict:
    root = Path(project_dir)
    project = load_json(root / "project.json", default={})
    plan = load_json(root / "plan.json", default={})
    manifest = Manifest(root)
    checks = []
    C = checks.append
    for issue in manifest.verify():
        C(_check("archivos", f"{issue['asset']}: {issue['issue']}", "error", issue.get("path", "")))
    if not manifest.assets:
        C(_check("archivos", "manifest vacío", "error", "No hay recursos registrados."))
    fmt = plan.get("format", project.get("params", {}).get("formato", "reel"))
    platform = project.get("params", {}).get("plataforma", "instagram")
    s = spec(platform if platform != "multiple" else "instagram", fmt)
    if fmt in ("carrusel", "post"):
        slides = [a for a in manifest.assets if a["role"] == "slide"]
        expected = project.get("params", {}).get("diapositivas") or len(plan.get("slides", [])) or 7
        C(_check("formato", f"{len(slides)} láminas (esperadas {expected})", "ok" if len(slides) == expected else "error"))
        for a in slides:
            dims_ok = (a.get("width"), a.get("height")) == (s["width"], s["height"])
            C(_check("formato", f"{a['path']} {a.get('width')}×{a.get('height')}", "ok" if dims_ok else "error", f"esperado {s['width']}×{s['height']}"))
        rep = load_json(root / "carousel.json", default={"slides": []})
        for sl in rep["slides"]:
            C(_check("visual", f"lámina {sl['n']}: texto dentro del margen seguro", "ok" if sl["inside_safe_margin"] else "error", str(sl["text_box"])))
            C(_check("visual", f"lámina {sl['n']}: contraste {sl['contrast']}", "ok" if sl["contrast"] >= 4.5 else "error"))
    else:
        final = next((a for a in reversed(manifest.assets) if a["role"] == "final"), None)
        if not final:
            status = "error" if project.get("status") != "paquete_parcial" else "aviso"
            C(_check("archivos", "MP4 final", status, "No existe; " + ("paquete parcial declarado." if status == "aviso" else "ejecuta render-reel.")))
        else:
            try:
                from .adapters.ffmpeg import media_info
                info = media_info(root / final["path"])
                C(_check("tecnico", f"dimensiones {info['width']}×{info['height']}", "ok" if (info["width"], info["height"]) == (s["width"], s["height"]) else "error",
                         f"esperado {s['width']}×{s['height']}"))
                target = plan.get("duration")
                if target:
                    ok = abs(info["duration"] - target) <= 0.25
                    C(_check("tecnico", f"duración {info['duration']:.2f} s", "ok" if ok else "error", f"plan: {target} s"))
                narrated = any(clean_text(x.get("narration", "")) for x in plan.get("scenes", []))
                C(_check("tecnico", "pista de audio", "ok" if info["has_audio"] or not narrated else "error", info.get("acodec") or "sin audio"))
                C(_check("tecnico", f"códec {info['vcodec']} / {info['acodec']}", "ok" if info["vcodec"] == "h264" and info["acodec"] in ("aac", None) else "aviso"))
            except ToolUnavailable as exc:
                C(_check("tecnico", "análisis del MP4", "revision_humana", str(exc)))
        srt = next((a for a in reversed(manifest.assets) if a["role"] == "subtitles"), None)
        if srt:
            blocks = len(re.findall(r"-->", (root / srt["path"]).read_text(encoding="utf-8")))
            narrated_n = sum(1 for x in plan.get("scenes", []) if clean_text(x.get("narration", "")))
            C(_check("tecnico", f"SRT con {blocks} bloques", "ok" if blocks == narrated_n else "error", f"escenas narradas: {narrated_n}"))
        for sc in plan.get("scenes", []):
            clip = root/"renders"/f"scene-{sc['n']:02d}.mp4"
            if clip.is_file():
                from .adapters.ffmpeg import media_info
                try:
                    actual = media_info(clip)["duration"]
                    C(_check("tecnico",f"Escena {sc['n']} de {actual:.3f} s",
                             "ok" if abs(actual-sc["seconds"])<=.1 else "error",f"plan {sc['seconds']} s"))
                except ToolUnavailable as exc:
                    C(_check("tecnico","duración por escena","revision_humana",str(exc)))
                except Exception as exc:
                    C(_check("tecnico","clip ilegible","error",str(exc)))
            has = manifest.for_scene(sc["n"], roles=("scene_clip", "render", "scene_visual"))
            C(_check("correspondencia", f"escena {sc['n']} ↔ recurso", "ok" if has else "error", has["path"] if has else "sin recurso"))
    for r in manifest.rights():
        if r["status"] != "ok" and r["origin"] not in ("render",):
            C(_check("derechos", f"{r['path']}: {r['status']}", "error" if r["status"] == "bloqueado" else "aviso", r["note"]))
    from .review import checks_for_validator, script_checks_for_validator
    checks.extend(script_checks_for_validator(root) or [])  # dictamen de guion: opcional; si existe y pide cambios, bloquea
    visual = checks_for_validator(root)
    if visual is not None:  # dictamen del revisor visual (subagente o persona)
        checks.extend(visual)
    else:
        for a in manifest.assets:
            if a.get("origin") == "generado":
                C(_check("revision_humana", f"Imagen generada {a['path']}: revisar texto ilegible, anatomía, logos y que ilustre la escena; regenerar con otra semilla si falla (M06). Sugerido: `scme.py review-visual` y el revisor visual.", "revision_humana"))
    for d in project.get("degradations", []):
        C(_check("degradacion", f"{d.get('capability')}: {d.get('requested')} → {d.get('delivered')}", "aviso", d.get("reason", "")))
    for item in ("Mirar en el teléfono el primer cuadro, el punto de giro y el resultado.", "Escuchar la narración completa a volumen moderado.",
                 "Confirmar que recreaciones, maquetas e ilustraciones están etiquetadas.", "Confirmar permisos de personas, clientes y marcas visibles."):
        C(_check("revision_humana", item, "revision_humana"))
    errors = [c for c in checks if c["status"] == "error"]
    report = {"ok": not errors, "errors": len(errors), "warnings": sum(c["status"] == "aviso" for c in checks),
              "human_review": sum(c["status"] == "revision_humana" for c in checks), "checks": checks}
    save_json(root / "qa.json", report)
    return report
