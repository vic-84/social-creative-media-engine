"""Multi-Platform Engine (M32) y Content Repurposing (M24).

Cada especificación declara su verificación. Las dimensiones 1080×1920 y 1080×1350 provienen del maestro SCME (§9);
el resto queda `por_verificar` hasta consultarse en la documentación oficial con fecha.
"""
from __future__ import annotations

from pathlib import Path

MASTER = {"source": "SCME-MAESTRO-v1.0.0 §9", "date": "2026-11-24"}
TODO = "por_verificar"
SAFE_9_16 = {"left": 0.07, "right": 0.07, "top": 0.09, "bottom": 0.22}
SAFE_4_5 = {"left": 0.07, "right": 0.07, "top": 0.09, "bottom": 0.08}

SPECS = {
    ("instagram", "reel"): {"width": 1080, "height": 1920, "aspect": "9:16", "safe": SAFE_9_16, "max_duration": None, "caption_limit": 2200, "hashtag_limit": 30,
                            "verified": {"dimensions": MASTER, "caption_limit": TODO, "hashtag_limit": TODO, "max_duration": TODO},
                            "official_doc": "https://help.instagram.com/"},
    ("instagram", "carrusel"): {"width": 1080, "height": 1350, "aspect": "4:5", "safe": SAFE_4_5, "slides_default": 7, "caption_limit": 2200, "hashtag_limit": 30,
                                "verified": {"dimensions": MASTER, "caption_limit": TODO, "hashtag_limit": TODO, "max_slides": TODO}, "official_doc": "https://help.instagram.com/"},
    ("instagram", "story"): {"width": 1080, "height": 1920, "aspect": "9:16", "safe": {"left": 0.07, "right": 0.07, "top": 0.14, "bottom": 0.2}, "max_duration": None,
                             "verified": {"dimensions": TODO, "max_duration": TODO}, "official_doc": "https://help.instagram.com/"},
    ("facebook", "reel"): {"width": 1080, "height": 1920, "aspect": "9:16", "safe": SAFE_9_16, "max_duration": None, "caption_limit": None,
                           "verified": {"dimensions": TODO, "max_duration": TODO}, "official_doc": "https://www.facebook.com/business/help"},
    ("tiktok", "reel"): {"width": 1080, "height": 1920, "aspect": "9:16", "safe": {"left": 0.07, "right": 0.15, "top": 0.09, "bottom": 0.25}, "max_duration": None, "caption_limit": None,
                         "verified": {"dimensions": TODO, "max_duration": TODO, "caption_limit": TODO}, "official_doc": "https://support.tiktok.com/"},
    ("youtube", "short"): {"width": 1080, "height": 1920, "aspect": "9:16", "safe": SAFE_9_16, "max_duration": None,
                           "verified": {"dimensions": TODO, "max_duration": TODO}, "official_doc": "https://support.google.com/youtube/"},
    ("youtube", "video"): {"width": 1920, "height": 1080, "aspect": "16:9", "safe": {"left": 0.05, "right": 0.05, "top": 0.05, "bottom": 0.1},
                           "verified": {"dimensions": TODO}, "official_doc": "https://support.google.com/youtube/"},
    ("linkedin", "post"): {"width": 1080, "height": 1350, "aspect": "4:5", "safe": SAFE_4_5, "verified": {"dimensions": TODO}, "official_doc": "https://www.linkedin.com/help/"},
}
FORMAT_ALIASES = {"video": "reel", "short": "reel", "tiktok": "reel", "post": "carrusel"}


def spec(platform: str, fmt: str) -> dict:
    platform, fmt = platform.lower(), fmt.lower()
    key = (platform, fmt)
    if key not in SPECS:
        alt = (platform, FORMAT_ALIASES.get(fmt, fmt))
        if platform == "youtube" and fmt in ("reel", "short", "tiktok"):
            alt = ("youtube", "short")
        key = alt if alt in SPECS else None
    if key is None:
        is_image = fmt in ("carrusel", "post")
        return {"width": 1080, "height": 1350 if is_image else 1920, "aspect": "4:5" if is_image else "9:16",
                "safe": SAFE_4_5 if is_image else SAFE_9_16, "verified": {"dimensions": TODO},
                "warning": f"Plataforma/formato {platform}/{fmt} sin especificación; se usa el valor por defecto del maestro."}
    s = dict(SPECS[key])
    s["platform"], s["format"] = key
    s["safe_px"] = safe_px(s)
    return s


def safe_px(s: dict) -> dict:
    w, h, m = s["width"], s["height"], s["safe"]
    return {"x0": round(w * m["left"]), "y0": round(h * m["top"]), "x1": round(w * (1 - m["right"])), "y1": round(h * (1 - m["bottom"]))}


def reframe(src, dst, width: int, height: int, mode: str = "cover") -> Path:
    """cover: recorte centrado; fit_blur: imagen completa sobre fondo desenfocado (no corta información)."""
    from PIL import Image, ImageFilter
    with Image.open(src) as im:
        im = im.convert("RGB")
        if mode == "cover":
            r = max(width / im.width, height / im.height)
            big = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
            l, t = (big.width - width) // 2, (big.height - height) // 2
            out = big.crop((l, t, l + width, t + height))
        else:
            r_bg = max(width / im.width, height / im.height)
            bg = im.resize((round(im.width * r_bg), round(im.height * r_bg))).filter(ImageFilter.GaussianBlur(40))
            l, t = (bg.width - width) // 2, (bg.height - height) // 2
            out = bg.crop((l, t, l + width, t + height))
            r = min(width / im.width, height / im.height)
            fg = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
            out.paste(fg, ((width - fg.width) // 2, (height - fg.height) // 2))
        Path(dst).parent.mkdir(parents=True, exist_ok=True)
        out.save(dst)
    return Path(dst)
