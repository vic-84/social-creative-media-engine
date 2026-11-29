"""Métricas (M11) y aprendizaje de contenido (M30). Solo datos reales alimentan el aprendizaje."""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

from .util import load_json, now_iso, save_json

NUM = ("alcance", "vistas", "tiempo_medio_seg", "duracion_seg", "compartidos", "guardados", "comentarios", "seguidores",
       "visitas_perfil", "cotizaciones")
RATES = ("seguidores", "guardados", "compartidos", "comentarios")
CORTES = ("24h", "7d")


def _num(v):
    v = (v or "").strip().replace(",", "")
    if v == "":
        return None
    n = float(v)
    if n < 0:
        raise ValueError(f"Valor negativo en métricas: {v}")
    return n


def load_csv(path) -> list[dict]:
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
    out = []
    for r in rows:
        wide = any(k.endswith("_24h") for k in r)
        if wide:  # formato del calendario de referencia: alcance_24h … cotizaciones_7d
            for corte in CORTES:
                rec = {"pieza": r.get("dia") or r.get("pieza"), "plataforma": (r.get("plataforma") or "").lower(), "formato": r.get("formato"),
                       "objetivo": (r.get("objetivo") or "").lower(), "corte": corte, "fuente": r.get("fuente", "insights"),
                       "duracion_seg": _num(r.get("duracion_seg")), "variable_prueba": r.get("variable_prueba", r.get("franja", "")),
                       "variante": r.get("variante", r.get("franja", ""))}
                for k in NUM:
                    if f"{k}_{corte}" in r:
                        rec[k] = _num(r[f"{k}_{corte}"])
                if rec.get("alcance") is not None:
                    out.append(rec)
        else:
            rec = {k: r.get(k) for k in r}
            rec["plataforma"] = (r.get("plataforma") or "").lower()
            rec["objetivo"] = (r.get("objetivo") or "").lower()
            for k in NUM:
                rec[k] = _num(r.get(k))
            if rec.get("alcance") is not None:
                out.append(rec)
    return out


def enrich(r: dict) -> dict:
    r = dict(r)
    reach = r.get("alcance") or 0
    for k in RATES:
        r[f"{k}_por_mil"] = round(r[k] * 1000 / reach, 2) if reach and r.get(k) is not None else None
    if r.get("tiempo_medio_seg") and r.get("duracion_seg"):
        r["retencion_media"] = round(r["tiempo_medio_seg"] / r["duracion_seg"], 3)
    return r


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
            metric = {"seguidores": "seguidores_por_mil", "guardados": "guardados_por_mil", "compartidos": "compartidos_por_mil",
                      "comentarios": "comentarios_por_mil", "tiempo medio": "retencion_media", "tiempo_medio": "retencion_media",
                      "cotizaciones": "cotizaciones"}.get(obj, "seguidores_por_mil")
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
