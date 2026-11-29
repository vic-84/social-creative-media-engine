"""Social SEO (M25): descripciones, palabras clave y hashtags sin promesas de posicionamiento."""
from __future__ import annotations

import re

from .platforms import spec
from .util import normalize

SEO_PROMISES = ["posicionara", "posicionar en el top", "garantiza vistas", "se hara viral", "te hara viral", "millones de vistas garantizad",
                "aparecer primero", "algoritmo te premiara", "hackear el algoritmo"]


def check_caption(text: str, platform: str = "instagram", fmt: str = "reel", max_hashtags: int = 5) -> dict:
    errors, warnings = [], []
    s = spec(platform, fmt)
    limit = s.get("caption_limit")
    if limit and len(text) > limit:
        (errors if s.get("verified", {}).get("caption_limit") != "por_verificar" else warnings).append(
            f"La descripción tiene {len(text)} caracteres; el límite registrado es {limit} ({s.get('verified', {}).get('caption_limit')}).")
    tags = re.findall(r"#\w+", text)
    if len(tags) > max_hashtags:
        warnings.append(f"{len(tags)} hashtags; se recomiendan ≤ {max_hashtags} específicos.")
    if len(set(t.lower() for t in tags)) != len(tags):
        warnings.append("Hashtags repetidos.")
    n = normalize(text)
    for p in SEO_PROMISES:
        if p in n:
            errors.append(f"Promesa de posicionamiento no permitida: «{p}».")
    first = text.strip().splitlines()[0] if text.strip() else ""
    if len(first) > 150:
        warnings.append("La primera línea supera 150 caracteres; la palabra clave y la promesa deben ir al inicio.")
    return {"ok": not errors, "errors": errors, "warnings": warnings, "chars": len(text), "hashtags": len(tags)}
