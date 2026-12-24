"""Métricas (M11) y aprendizaje de contenido (M30). Solo datos reales alimentan el aprendizaje."""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

from .util import load_json, now_iso, save_json

NUM = ("alcance", "vistas", "tiempo_medio_seg", "duracion_seg", "compartidos", "guardados", "comentarios", "seguidores",
       "visitas_perfil", "cotizaciones", "likes", "alcance_no_seguidores", "retencion", "mensajes")
MEASURES = tuple(k for k in NUM if k != "duracion_seg")
RATES = ("seguidores", "guardados", "compartidos", "comentarios", "likes", "mensajes")
CORTES = ("24h", "7d")


def _num(v):
    v = (v or "").strip().replace(",", "").rstrip("%").strip()
    if v == "":
        return None
    n = float(v)
    if n < 0:
        raise ValueError(f"Valor negativo en métricas: {v}")
    return n


def _wide(r: dict, k: str, corte: str):
    """Valor de una métrica con corte; admite `tiempo_medio_seg_24h` y `tiempo_medio_24h_seg` (la unidad al final)."""
    names = [f"{k}_{corte}"] + ([f"{k[:-4]}_{corte}_seg"] if k.endswith("_seg") else [])
    return next((_num(r[n]) for n in names if (r.get(n) or "").strip()), None)


def unrecognized_columns(path) -> list[str]:
    """Columnas con corte que parecen métricas y este módulo no lee: se avisa en vez de perderlas en silencio."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        header = next(csv.reader(fh), [])
    known = {f"{k}_{c}" for k in NUM for c in CORTES} | {f"{k[:-4]}_{c}_seg" for k in NUM if k.endswith("_seg") for c in CORTES}
    return [h for h in header if any(f"_{c}" in h for c in CORTES) and h not in known]


def load_csv(path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        wide = any(k and k.endswith("_24h") for k in r)
        platform = (r.get("plataforma") or "").strip().lower() or "sin_plataforma"
        if wide:  # formato del calendario de referencia: alcance_24h … cotizaciones_7d
            for corte in CORTES:
                rec = {"pieza": r.get("pieza") or r.get("id") or r.get("dia"), "plataforma": platform, "formato": r.get("formato"),
                       "objetivo": (r.get("objetivo") or "").lower(), "corte": corte, "fuente": r.get("fuente") or "insights",
                       "duracion_seg": _num(r.get("duracion_seg")), "variable_prueba": r.get("variable_prueba", r.get("franja", "")),
                       "variante": r.get("variante", r.get("franja", ""))}
                for k in ("id_publicacion", "fecha_publicacion", "hipotesis", "version", "cuenta", "tema", "gancho", "estilo", "pagada"):
                    if r.get(k):
                        rec[k] = r[k]
                for k in MEASURES:
                    rec[k] = _wide(r, k, corte)
                    if rec[k] is None and (r.get("corte") or "").strip().lower() == corte:
                        rec[k] = _num(r.get(k))  # columnas sin sufijo: solo con su corte explícito
                if any(rec[k] is not None for k in MEASURES):
                    out.append(rec)
        else:
            rec = {k: r.get(k) for k in r}
            rec["plataforma"] = platform
            rec["objetivo"] = (r.get("objetivo") or "").lower()
            for k in NUM:
                rec[k] = _num(r.get(k))
            if any(rec[k] is not None for k in MEASURES):
                out.append(rec)
    return out


def enrich(r: dict) -> dict:
    r = dict(r)
    reach = r.get("alcance") or 0
    for k in RATES:
        r[f"{k}_por_mil"] = round(r[k] * 1000 / reach, 2) if reach and r.get(k) is not None else None
    if r.get("tiempo_medio_seg") and r.get("duracion_seg"):
        r["retencion_media"] = round(r["tiempo_medio_seg"] / r["duracion_seg"], 3)
    if reach and r.get("alcance_no_seguidores") is not None:
        r["no_seguidores_pct"] = round(r["alcance_no_seguidores"] * 100 / reach, 1)
    return r


OBJECTIVES = {"seguidores": "seguidores_por_mil", "guardados": "guardados_por_mil", "compartidos": "compartidos_por_mil",
              "comentarios": "comentarios_por_mil", "likes": "likes_por_mil", "tiempo medio": "retencion_media",
              "tiempo_medio": "retencion_media", "cotizaciones": "cotizaciones", "mensajes": "mensajes_por_mil"}


def _metric_for(objective) -> str:
    """Métrica del objetivo; si es compuesto («compartidos y guardados») manda el que se nombra primero."""
    text = objective or ""
    hits = sorted((text.find(k), m) for k, m in OBJECTIVES.items() if k in text)
    return hits[0][1] if hits else "seguidores_por_mil"


def report(rows: list[dict], corte: str | None = None) -> dict:
    rows = [enrich(r) for r in rows if not corte or r.get("corte") == corte]
    fixture = any((r.get("fuente") or "").lower() == "fixture" for r in rows)
    platforms = sorted({r["plataforma"] for r in rows})
    by_platform = {}
    for p in platforms:
        prow = [r for r in rows if r["plataforma"] == p]
        groups = defaultdict(list)
        for r in prow:
            groups[(r.get("corte"), r.get("objetivo"))].append(r)
        comparisons = []
        for (c, obj), g in sorted(groups.items(), key=lambda x: (str(x[0][0]), str(x[0][1]))):
            metric = _metric_for(obj)
            variants = defaultdict(list)
            for r in g:
                variants[r.get("variante") or "-"].append(r.get(metric))
            summary = {v: {"n": len([x for x in vals if x is not None]),
                           "mediana": statistics.median([x for x in vals if x is not None]) if any(x is not None for x in vals) else None}
                       for v, vals in variants.items()}
            level = "tendencia_posible" if all(s["n"] >= 3 for s in summary.values()) and len(summary) > 1 else "observacion"
            comparisons.append({"corte": c, "objetivo": obj, "metrica": metric, "piezas": len(g), "variantes": summary, "nivel": level})
        by_platform[p] = {"piezas": len(prow), "comparaciones": comparisons, "filas": prow}
    notes = ["Instagram y Facebook se analizan por separado; no se suman.",
             "Solo se comparan piezas con el mismo corte (24h con 24h, 7d con 7d) y objetivo."]
    if "sin_plataforma" in by_platform:
        notes.append("Hay filas sin plataforma declarada: decláralas antes de comparar.")
    empty = sorted({f"{c['objetivo']} ({c['metrica']})" for d in by_platform.values() for c in d["comparaciones"]
                    if all(s["n"] == 0 for s in c["variantes"].values())})
    if empty:
        notes.append("Sin datos para medir el objetivo: " + ", ".join(empty) + ".")
    if fixture:
        notes.insert(0, "DATOS DE PRUEBA (fixture): no son resultados reales y no alimentan el aprendizaje.")
    return {"generated": now_iso(), "fixture": fixture, "corte": corte, "platforms": by_platform, "notes": notes}


def to_markdown(rep: dict) -> str:
    out = ["# Informe de métricas", ""] + [f"> {n}" for n in rep["notes"]] + [""]
    for p, data in rep["platforms"].items():
        out += [f"## {p} · {data['piezas']} filas", "", "| Corte | Objetivo | Métrica | Variantes (n · mediana) | Nivel |", "|---|---|---|---|---|"]
        for c in data["comparaciones"]:
            v = "; ".join(f"{k}: {s['n']} · {s['mediana']}" for k, s in c["variantes"].items())
            out.append(f"| {c['corte']} | {c['objetivo']} | {c['metrica']} | {v} | {c['nivel']} |")
        detail = [r for r in data["filas"] if any(r.get(k) is not None for k in MEASURES)]
        if detail:
            cols = [k for k in (*MEASURES, "retencion_media", "no_seguidores_pct") if any(r.get(k) is not None for r in detail)]
            out += ["", "| Pieza | Corte | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
            for r in detail:
                cells = ["—" if r.get(k) is None else str(round(r[k], 3)).removesuffix(".0") for k in cols]
                out.append(f"| {r.get('pieza') or '—'} | {r.get('corte') or '—'} | " + " | ".join(cells) + " |")
        out.append("")
    return "\n".join(out)


def learn(rep: dict, store_dir) -> dict:
    """Propone reglas (estado observacion/patron); no las aplica sin aprobación del usuario."""
    if rep.get("fixture"):
        return {"accepted": False, "reason": "Los datos fixture no alimentan el aprendizaje (R17).", "proposals": []}
    proposals = []
    for p, data in rep["platforms"].items():
        for c in data["comparaciones"]:
            vs = {k: s for k, s in c["variantes"].items() if s["mediana"] is not None}
            if len(vs) < 2:
                continue
            best = max(vs, key=lambda k: vs[k]["mediana"])
            proposals.append({"platform": p, "statement": f"En {p}, variante «{best}» supera en {c['metrica']} ({c['corte']}, objetivo {c['objetivo']}).",
                              "evidence": vs, "n": sum(s["n"] for s in vs.values()),
                              "status": "patron" if c["nivel"] == "tendencia_posible" else "observacion", "approved": False, "created": now_iso()})
    path = Path(store_dir) / "learning" / "proposals.json"
    existing = load_json(path, default={"proposals": []})
    existing["proposals"].extend(proposals)
    save_json(path, existing)
    return {"accepted": True, "proposals": proposals, "file": str(path)}
