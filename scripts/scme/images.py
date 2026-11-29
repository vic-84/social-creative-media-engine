"""Generación de imágenes por escena (M06) con ruteo (M27), presupuesto (M28) y fallback declarado (T02)."""
from __future__ import annotations

from pathlib import Path

from . import router
from .assets import Manifest
from .budget import Budget
from .carousel import compose_card
from .checkpoint import Checkpoint
from .detect import detect_comfyui
from .errors import SCMEError
from .logger import ProductionLogger
from .prompts import build
from .util import load_json, save_json


def _resize(src, dst, w, h):
    from PIL import Image
    with Image.open(src) as im:
        im = im.convert("RGB")
        r = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        l, t = (im.width - w) // 2, (im.height - h) // 2
        im.crop((l, t, l + w, t + h)).save(dst)
    return dst


def generate_images(project_dir, scenes: list[int] | None = None, resume: bool = True, target=(1080, 1920), engine_hint: str | None = None) -> dict:
    root = Path(project_dir)
    plan, brief = load_json(root / "plan.json"), load_json(root / "brief.json", default={})
    manifest, ck, log, budget = Manifest(root), Checkpoint(root), ProductionLogger(root), Budget(root)
    tools = {"tools": {"comfyui_local": detect_comfyui(), "py_PIL": {"status": "disponible"}, "blender": {"status": "ausente"}}}
    route = router.route("image", tools)
    if engine_hint == "pillow":
        route = {**router.route("compose", tools), "capability": "image", "degraded": True, "delivered": "composed_graphic",
                 "chain": router.CHAINS["image"], "reason": "Se pidió composición gráfica explícitamente."}
    router.record(root, route)
    prompts = build(brief, plan, "flux" if route["engine"] == "comfyui_local" else "generic")
    save_json(root / "prompts.json", prompts)
    produced = []
    for p in prompts["scenes"]:
        n = p["scene"]
        if scenes and n not in scenes:
            continue
        key = f"image-{n:02d}"
        if resume and ck.is_valid(key):
            produced.append({"scene": n, "reused": True})
            continue
        scene = next(s for s in plan["scenes"] if s["n"] == n)
        out = root / "assets" / "originals" / f"{n:02d}-{scene.get('role', 'escena')}.png"
        if route["engine"] == "comfyui_local":
            from .adapters import comfyui
            budget.charge("comfyui_local", 0, f"imagen escena {n}")
            raw = root / "assets" / "derived" / f"{n:02d}-raw.png"
            meta = comfyui.generate(p["positive"], raw, prompts["width"], prompts["height"], seed=p["seed"])
            _resize(raw, out, *target)
            entry = manifest.register(out, role="scene_visual", scene=n, origin="generado", engine="comfyui_local", model=meta["model"],
                                      seed=meta["seed"], prompt=p["positive"], license=f"salida de modelo {meta['model']} (verificar licencia del modelo)",
                                      permission="modelo_generativo", resized_from=f"{meta['width']}x{meta['height']}")
        elif route["engine"] in ("pillow", "partial_package"):
            palette = brief.get("palette")
            compose_card(out, scene.get("on_screen_text") or scene.get("title") or plan["title"], (scene.get("visual") or {}).get("description", "")[:90],
                         palette=palette, size=target, label=scene.get("label") or "Ilustración")
            entry = manifest.register(out, role="scene_visual", scene=n, origin="compuesto", engine="pillow", license="propia (composición SCME)",
                                      permission="propio", note="Composición gráfica de respaldo; no es una imagen generada por IA.")
        else:
            raise SCMEError(f"Sin motor de imagen ({route['reason']}).", code="no_image_engine", action="Aporta fotos propias con `scme.py asset add`.")
        ck.done(key, out, engine=route["engine"])
        log.log("image_done", scene=n, engine=route["engine"], degraded=route["degraded"])
        produced.append({"scene": n, "file": entry["path"], "engine": route["engine"]})
    return {"route": route, "produced": produced}
