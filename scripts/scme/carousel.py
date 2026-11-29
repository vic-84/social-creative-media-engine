"""Carruseles reales (PNG 1080×1350) y composición gráfica de respaldo con Pillow."""
from __future__ import annotations

import os
from pathlib import Path

from .assets import Manifest
from .checkpoint import Checkpoint
from .consistency import contrast_ratio, hex_to_rgb
from .errors import ToolUnavailable
from .util import load_json, save_json

W, H = 1080, 1350
MARGIN = {"left": 76, "right": 76, "top": 122, "bottom": 108}  # 7 % lateral, 9 % superior, 8 % inferior
DEFAULT_PALETTE = ["#16191F", "#F7F4EF", "#FF9258", "#3A6EA5"]


def _pil():
    try:
        from PIL import Image, ImageDraw, ImageFont
        return Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise ToolUnavailable("Pillow no está disponible.", action="Entrega textos y layout para editar en Photoshop/Affinity.") from exc


def font_path(bold: bool) -> str | None:
    names = ["Montserrat-Bold.ttf", "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["Montserrat-Regular.ttf", "segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    dirs = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", Path.home() / "AppData/Local/Microsoft/Windows/Fonts",
            Path("/Library/Fonts"), Path.home() / "Library/Fonts", Path("/usr/share/fonts/truetype/dejavu"), Path.home() / ".fonts"]
    for n in names:
        for d in dirs:
            if (d / n).is_file():
                return str(d / n)
    return None


def _font(size, bold):
    _, _, ImageFont = _pil()
    p = font_path(bold)
    return ImageFont.truetype(p, size) if p else ImageFont.load_default(size)


def _wrap(draw, text, font, width):
    lines, line = [], ""
    for word in (text or "").split():
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=font) <= width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def _line_x(draw, line, font) -> int:
    """x de dibujo para que la caja real del glifo (no el avance) empiece en el margen.

    Algunas mayúsculas («U», «A», «J») sobresalen 1–2 px a la izquierda de su origen;
    sin compensarlo, el texto queda fuera del margen seguro que luego exige la validación.
    """
    return MARGIN["left"] - min(0, draw.textbbox((0, 0), line, font=font)[0])


def _fit(draw, text, bold, width, max_h, start, minimum):
    for size in range(start, minimum - 1, -2):
        f = _font(size, bold)
        lines = _wrap(draw, text, f, width)
        h = len(lines) * int(size * 1.22)
        if h <= max_h and all(draw.textlength(l, font=f) <= width for l in lines):
            return f, lines, size
    f = _font(minimum, bold)
    return f, _wrap(draw, text, f, width), minimum


def compose_card(out, title: str, subtitle: str = "", palette=None, size=(1080, 1920), label: str = "") -> Path:
    """Composición gráfica original (fallback de M06): fondo en degradado, formas y tipografía."""
    Image, ImageDraw, _ = _pil()
    palette = palette or DEFAULT_PALETTE
    w, h = size
    a, b = hex_to_rgb(palette[0]), hex_to_rgb(palette[-1])
    strip = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        strip.putpixel((0, y), tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)))
    img = strip.resize(size)
    d = ImageDraw.Draw(img)
    accent = hex_to_rgb(palette[2] if len(palette) > 2 else palette[-1])
    d.ellipse([w * 0.55, h * 0.12, w * 1.15, h * 0.12 + w * 0.6], fill=accent)
    d.rectangle([0, h * 0.78, w, h * 0.8], fill=accent)
    text_col = (247, 244, 239) if contrast_ratio(palette[0], "#F7F4EF") >= 4.5 else (22, 25, 31)
    mx = int(w * 0.07)
    f, lines, fs = _fit(d, title, True, w - 2 * mx, int(h * 0.3), int(w * 0.09), 36)
    y = int(h * 0.36)
    for line in lines:
        d.text((mx, y), line, font=f, fill=text_col)
        y += int(fs * 1.22)
    if subtitle:
        f2, l2, fs2 = _fit(d, subtitle, False, w - 2 * mx, int(h * 0.18), int(w * 0.045), 28)
        y += 20
        for line in l2:
            d.text((mx, y), line, font=f2, fill=text_col)
            y += int(fs2 * 1.25)
    if label:
        d.text((mx, int(h * 0.09)), label, font=_font(int(w * 0.03), False), fill=text_col)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return Path(out)


def _cover(img, w, h):
    Image, _, _ = _pil()
    r = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    left, top = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((left, top, left + w, top + h))


def render_carousel(project_dir, resume: bool = True) -> dict:
    Image, ImageDraw, _ = _pil()
    root = Path(project_dir)
    plan = load_json(root / "plan.json")
    brief = load_json(root / "brief.json", default={})
    palette = brief.get("palette") or DEFAULT_PALETTE
    manifest, ck = Manifest(root), Checkpoint(root)
    ck.stage("carousel", "running")
    total = len(plan["slides"])
    report = {"slides": [], "width": W, "height": H, "margins": MARGIN}
    for s in plan["slides"]:
        n = s["n"]
        out = root / "deliverables" / f"slide-{n:02d}.png"
        key = f"slide-{n:02d}"
        if resume and ck.is_valid(key):
            report["slides"].append({**load_json(root / "deliverables" / f".{key}.json"), "reused": True})
            continue
        bg_hex = palette[0] if s.get("role") != "cta" else palette[2 % len(palette)]
        asset = manifest.for_scene(n, roles=("scene_visual",))
        if asset and (root / asset["path"]).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            base = _cover(Image.open(root / asset["path"]).convert("RGB"), W, H)
            shade = Image.new("RGB", (W, H), hex_to_rgb(palette[0]))
            base = Image.blend(base, shade, 0.55)
        else:
            base = Image.new("RGB", (W, H), hex_to_rgb(bg_hex))
        d = ImageDraw.Draw(base)
        text_hex = "#F7F4EF" if contrast_ratio(bg_hex, "#F7F4EF") >= contrast_ratio(bg_hex, "#16191F") else "#16191F"
        tcol = hex_to_rgb(text_hex)
        width = W - MARGIN["left"] - MARGIN["right"] - 12  # holgura para el sobrante de los glifos
        y = MARGIN["top"]
        tf, tlines, tsize = _fit(d, s["title"], True, width, 420, 88, 44)
        boxes = []
        for line in tlines:
            x = _line_x(d, line, tf)
            d.text((x, y), line, font=tf, fill=tcol)
            boxes.append(d.textbbox((x, y), line, font=tf))
            y += int(tsize * 1.22)
        if s.get("body"):
            y += 36
            bf, blines, bsize = _fit(d, s["body"], False, width, H - MARGIN["bottom"] - y - 80, 50, 40)
            for line in blines:
                x = _line_x(d, line, bf)
                d.text((x, y), line, font=bf, fill=tcol)
                boxes.append(d.textbbox((x, y), line, font=bf))
                y += int(bsize * 1.3)
        counter = f"{n}/{total}"
        cf = _font(34, False)
        cbox = d.textbbox((0, 0), counter, font=cf)  # caja real del glifo, no solo el avance
        cpos = (W - MARGIN["right"] - cbox[2] - 2, H - MARGIN["bottom"] - cbox[3] - 2)
        d.text(cpos, counter, font=cf, fill=tcol)
        boxes.append(d.textbbox(cpos, counter, font=cf))
        base.save(out)
        union = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
        inside = union[0] >= MARGIN["left"] and union[1] >= MARGIN["top"] - 30 and union[2] <= W - MARGIN["right"] and union[3] <= H - MARGIN["bottom"]
        info = {"n": n, "file": f"deliverables/slide-{n:02d}.png", "text_box": union, "inside_safe_margin": inside,
                "title_font_px": tsize, "contrast": round(contrast_ratio(bg_hex, text_hex), 2), "background": "image" if asset else bg_hex}
        save_json(root / "deliverables" / f".{key}.json", info)
        ck.done(key, out)
        manifest.register(out, role="slide", scene=n, origin="compuesto", license="derivado", permission="propio", engine="pillow")
        report["slides"].append(info)
    ck.stage("carousel", "done")
    save_json(root / "carousel.json", report)
    return report
