"""Prompt Engine (M22) con cinematografía (M35) y biblia visual (M36)."""
from __future__ import annotations

from . import styles

RESTRICTIONS = ["no text, no letters, no watermark", "no logos or trademarks", "no real identifiable people",
                "original design, no official game or franchise assets"]
# Flux casi no respeta negaciones ni tiene prompt negativo: las restricciones se expresan en positivo.
RESTRICTIONS_FLUX = ["textless wordless clean illustration", "generic unbranded objects", "anonymous non-identifiable figures",
                     "original design, no official game or franchise assets"]
# Descriptores de catálogo que invitan a rótulos o texto: se omiten en prompts de imagen (el texto se añade en montaje).
TEXT_INVITING = ("label", "annotation", "typography", "lettering", "caption")
NEGATIVE_SD = "text, watermark, logo, signature, deformed hands, extra fingers, blurry, lowres, jpeg artifacts"
DIMS = {"9:16": (864, 1536), "4:5": (1088, 1360), "1:1": (1024, 1024), "16:9": (1536, 864)}


def _camera(cam: dict) -> str:
    if not cam:
        return ""
    bits = [cam.get("shot"), f"{cam['lens_mm']}mm lens" if cam.get("lens_mm") else None, cam.get("angle"),
            f"{cam['lighting'].replace('_', ' ')} lighting" if cam.get("lighting") else None,
            f"{cam['composition'].replace('_', ' ')} composition" if cam.get("composition") else None]
    return ", ".join(b.replace("_", " ") for b in bits if b)


def build(brief: dict, plan: dict, engine: str = "flux", aspect: str = "9:16") -> dict:
    style = brief.get("style") or {}
    cat = styles.find_style(style.get("id", "")) if style.get("id") else None
    descriptors = [d for d in (style.get("descriptors") or (cat or {}).get("descriptors", [])) if not any(t in d.lower() for t in TEXT_INVITING)]
    bible = (brief.get("continuity_bible") or {}).get("subjects") or {}
    palette = brief.get("palette") or []
    w, h = DIMS.get(aspect, DIMS["9:16"])
    restrictions = (RESTRICTIONS_FLUX if engine == "flux" else RESTRICTIONS) + [r for r in (cat or {}).get("restrictions", [])]
    out = {"engine": engine, "aspect": aspect, "width": w - w % 8, "height": h - h % 8, "scenes": []}
    for s in plan.get("scenes") or plan.get("slides") or []:
        visual = s.get("visual") or {}
        if visual.get("kind") not in (None, "generada"):
            continue
        subj = [f"{sid}: " + ", ".join(bible[sid]["descriptors"]) for sid in s.get("subjects", []) if sid in bible]
        # `visual.prompt` (en inglés, escrito por el agente) tiene prioridad: los modelos de imagen siguen mejor el inglés.
        parts = [visual.get("prompt") or visual.get("description", ""), *subj, ", ".join(descriptors), _camera(s.get("camera") or {}),
                 f"color palette {' '.join(palette)}" if palette else "", ", ".join(restrictions[:4])]
        positive = ". ".join(p for p in parts if p)
        seed = next((bible[sid].get("seed") for sid in s.get("subjects", []) if sid in bible and bible[sid].get("seed")), None)
        out["scenes"].append({"scene": s["n"], "positive": positive, "negative": "" if engine == "flux" else NEGATIVE_SD,
                              "seed": seed or 1000 + s["n"], "subjects": s.get("subjects", []),
                              "notes": "Flux: lenguaje natural, sin prompt negativo, 4 pasos (schnell)." if engine == "flux" else "no_optimizado" if engine not in ("sd", "sdxl") else ""})
    return out
