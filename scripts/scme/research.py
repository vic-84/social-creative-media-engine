"""Validación de investigación y tendencias (M01, M20, R01, R02)."""
from __future__ import annotations

from urllib.parse import urlparse

from .plan_validate import CLAIM_STATUS

RELIABILITY = {"primaria", "institucional", "prensa", "divulgacion", "opinion", "usuario"}
OBSERVED_FROM = {"video", "descripcion", "interaccion", "fotogramas", "transcripcion"}
CONFIDENCE = {"baja", "media", "alta"}


def _url_ok(url: str) -> bool:
    p = urlparse(url or "")
    return p.scheme in ("http", "https") and bool(p.netloc)


def validate_research(r: dict) -> dict:
    errors, warnings = [], []
    E, W = errors.append, warnings.append
    sources = {}
    for s in r.get("sources") or []:
        sid = s.get("id")
        if sid in sources:
            W(f"Fuente duplicada: {sid}")
        sources[sid] = s
        if not (s.get("url") or s.get("document")):
            E(f"Fuente {sid}: falta url o document.")
        elif s.get("url") and not _url_ok(s["url"]):
            E(f"Fuente {sid}: URL inválida {s['url']}.")
        if not s.get("date_accessed"):
            E(f"Fuente {sid}: falta date_accessed.")
        if s.get("reliability") and s["reliability"] not in RELIABILITY:
            W(f"Fuente {sid}: reliability «{s['reliability']}» fuera de {sorted(RELIABILITY)}.")
    for c in r.get("claims") or []:
        st = c.get("status")
        if st not in CLAIM_STATUS:
            E(f"Afirmación con status inválido: {st}.")
        if st == "hecho":
            ids = c.get("source_ids") or []
            if not ids:
                E(f"Hecho sin fuente: «{c.get('text', '')[:60]}».")
            missing = [i for i in ids if i not in sources]
            if missing:
                E(f"Hecho cita fuentes inexistentes {missing}.")
        if st in ("estimacion", "hipotesis") and not c.get("uncertainty"):
            W(f"«{c.get('text', '')[:40]}»: indica la incertidumbre de la {st}.")
    for comp in r.get("comparables") or []:
        tag = comp.get("profile", "?")
        if not comp.get("date_checked"):
            E(f"Comparable {tag}: falta date_checked.")
        if comp.get("url") and not _url_ok(comp["url"]):
            E(f"Comparable {tag}: URL inválida.")
        med = comp.get("profile_median")
        if med is not None:
            if not isinstance(med, dict) or "value" not in med or "n" not in med:
                E(f"Comparable {tag}: profile_median requiere value y n.")
            elif med.get("excluded_pinned") is not True:
                E(f"Comparable {tag}: la mediana debe excluir fijados (excluded_pinned: true).")
        else:
            W(f"Comparable {tag}: sin mediana del perfil; no se puede comparar el desempeño.")
        of = comp.get("observed_from")
        if of not in OBSERVED_FROM:
            E(f"Comparable {tag}: observed_from debe ser uno de {sorted(OBSERVED_FROM)}.")
        if of == "descripcion" and comp.get("hook_transcript"):
            E(f"Comparable {tag}: se observó solo la descripción; no se puede presentar como transcripción del gancho.")
        for field in ("sales", "followers_gained", "private_stats"):
            if comp.get(field) not in (None, "desconocido"):
                E(f"Comparable {tag}: «{field}» de cuentas ajenas no es público; debe quedar desconocido.")
    for t in r.get("trends") or []:
        tag = t.get("name", "?")
        if not t.get("date_observed"):
            E(f"Tendencia {tag}: falta date_observed.")
        if len(t.get("evidence") or []) < 2:
            E(f"Tendencia {tag}: requiere al menos 2 evidencias independientes.")
        if t.get("confidence") not in CONFIDENCE:
            E(f"Tendencia {tag}: confidence debe ser baja, media o alta.")
        if "viral" in (t.get("name", "") + t.get("relevance", "")).lower() and t.get("metric") in (None, ""):
            E(f"Tendencia {tag}: no afirmar viralidad sin una cifra pública fechada.")
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "stats": {"sources": len(sources), "claims": len(r.get("claims") or []), "comparables": len(r.get("comparables") or []),
                      "trends": len(r.get("trends") or [])}}
