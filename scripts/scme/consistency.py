"""Dirección creativa, consistencia visual y dirección de arte (M05, M36, M37)."""
from __future__ import annotations

import re
from pathlib import Path

HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(rgb) -> float:
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a, b) -> float:
    la, lb = _lum(hex_to_rgb(a) if isinstance(a, str) else a), _lum(hex_to_rgb(b) if isinstance(b, str) else b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def check(brief: dict, plan: dict) -> dict:
    errors, warnings = [], []
    palette = brief.get("palette") or []
    for c in palette:
        if not HEX.match(c):
            errors.append(f"Color inválido en la paleta: {c}")
    if not 3 <= len(palette) <= 6:
        warnings.append(f"La paleta tiene {len(palette)} colores; se recomiendan 3–6.")
    bible = (brief.get("continuity_bible") or {}).get("subjects") or {}
    for sid, subj in bible.items():
        if not 4 <= len(subj.get("descriptors", [])) <= 8:
            warnings.append(f"Sujeto {sid}: usa 4–8 descriptores fijos (tiene {len(subj.get('descriptors', []))}).")
    units = plan.get("scenes") or plan.get("slides") or []
    board = {row.get("scene") for row in brief.get("storyboard") or []}
    for u in units:
        if u["n"] not in board:
            errors.append(f"Escena {u['n']} sin fila de storyboard.")
        for sid in u.get("subjects", []):
            if sid not in bible:
                errors.append(f"Escena {u['n']} cita el sujeto «{sid}» que no está en la biblia visual.")
    contrasts = []
    for pair in (brief.get("art_direction") or {}).get("contrast_pairs") or []:
        ratio = contrast_ratio(pair["text"], pair["background"])
        contrasts.append({**pair, "ratio": round(ratio, 2)})
        if ratio < 4.5:
            errors.append(f"Contraste {pair['text']} sobre {pair['background']} = {ratio:.2f} < 4.5.")
    if brief.get("style", {}).get("id") in (None, "desconocido"):
        warnings.append("El brief no declara un estilo del catálogo.")
    return {"ok": not errors, "errors": errors, "warnings": warnings, "contrasts": contrasts}


def dominant_colors(image_path, n: int = 4) -> list[str]:
    from PIL import Image
    with Image.open(image_path) as im:
        small = im.convert("RGB").resize((96, 96))
        q = small.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()[: n * 3]
        counts = sorted(q.getcolors(), reverse=True)
    return ["#%02X%02X%02X" % tuple(pal[i * 3:i * 3 + 3]) for _, i in counts]


def palette_distance(image_path, palette: list[str]) -> float:
    """Distancia RGB media entre los colores dominantes y el color más cercano de la paleta (0–441)."""
    dom = [hex_to_rgb(c) for c in dominant_colors(image_path)]
    pal = [hex_to_rgb(c) for c in palette]
    dist = [min(sum((a - b) ** 2 for a, b in zip(d, p)) ** 0.5 for p in pal) for d in dom]
    return round(sum(dist) / len(dist), 1)


def check_images(images: list, palette: list[str], threshold: float = 90.0) -> list[dict]:
    out = []
    for img in images:
        d = palette_distance(img, palette)
        out.append({"image": Path(img).name, "palette_distance": d, "status": "ok" if d <= threshold else "aviso",
                    "note": "" if d <= threshold else "Colores dominantes lejos de la paleta del brief; revisar a ojo (M36)."})
    return out
