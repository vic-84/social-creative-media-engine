"""Calendario experimental (M02): franjas A/B equilibradas hasta tener Insights."""
from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

DAYS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
COLUMNS = ["dia", "fecha", "dia_semana", "zona_horaria", "hora_publicacion", "franja", "base_horario", "periodo_actividad", "plataforma",
           "formato", "producto", "tema", "objetivo", "duracion_seg", "temporada", "estado",
           "alcance_24h", "vistas_24h", "tiempo_medio_24h_seg", "compartidos_24h", "guardados_24h", "seguidores_24h", "cotizaciones_24h",
           "alcance_7d", "vistas_7d", "tiempo_medio_7d_seg", "compartidos_7d", "guardados_7d", "seguidores_7d", "cotizaciones_7d"]
METRIC_COLS = COLUMNS[16:]


def generate(start: str, days: int = 30, slots: dict | None = None, tz: str = "America/Mexico_City", platform: str = "Instagram",
             fmt: str = "Reel", items: list[dict] | None = None, base: str = "Prueba sin Insights", period: str = "",
             special: dict | None = None) -> list[dict]:
    slots = slots or {"A": "13:00", "B": "19:30"}
    names = list(slots)
    d0 = date.fromisoformat(start)
    rows = []
    for i in range(days):
        d = d0 + timedelta(days=i)
        slot = names[i % len(names)]
        item = (items or [])[i] if items and i < len(items) else {}
        rows.append({"dia": f"{i + 1:02d}", "fecha": d.isoformat(), "dia_semana": DAYS_ES[d.weekday()], "zona_horaria": tz,
                     "hora_publicacion": slots[slot], "franja": slot, "base_horario": base, "periodo_actividad": period,
                     "plataforma": platform, "formato": item.get("formato", fmt), "producto": item.get("producto", ""),
                     "tema": item.get("tema", ""), "objetivo": item.get("objetivo", ""), "duracion_seg": str(item.get("duracion_seg", "")),
                     "temporada": (special or {}).get(d.isoformat(), ""), "estado": item.get("estado", "Idea"),
                     **{c: "" for c in METRIC_COLS}})
    return rows


def validate(rows: list[dict]) -> dict:
    errors, warnings = [], []
    if not rows:
        return {"ok": False, "errors": ["Calendario vacío."], "warnings": []}
    for col in ("zona_horaria", "base_horario"):
        if any(not r.get(col) for r in rows):
            errors.append(f"Falta {col} en alguna fila.")
    dates = []
    for r in rows:
        try:
            dates.append(date.fromisoformat(r["fecha"]))
        except ValueError:
            errors.append(f"Fecha inválida: {r.get('fecha')}")
    if dates and any((b - a).days != 1 for a, b in zip(dates, dates[1:])):
        warnings.append("Las fechas no son consecutivas.")
    slots = {}
    for r in rows:
        slots.setdefault(r["franja"], []).append(r)
    counts = {k: len(v) for k, v in slots.items()}
    if len(slots) > 1 and max(counts.values()) - min(counts.values()) > 1:
        errors.append(f"Franjas desequilibradas: {counts}.")
    if len(rows) >= 14 and len(slots) > 1:
        for wd in DAYS_ES:
            present = {r["franja"] for r in rows if r["dia_semana"] == wd}
            if present and present != set(slots):
                errors.append(f"El {wd} no aparece en todas las franjas ({sorted(present)}).")
    if all(r["base_horario"] == "Prueba sin Insights" for r in rows):
        warnings.append("Horarios experimentales: falta el gráfico «Momentos de más actividad» con período y zona horaria.")
    for r in rows:
        for c in METRIC_COLS:
            v = (r.get(c) or "").strip()
            if v and not v.replace(".", "", 1).isdigit():
                errors.append(f"Día {r['dia']}: {c} no es numérico ({v}).")
    return {"ok": not errors, "errors": errors, "warnings": warnings, "slots": counts}


def write_csv(rows, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    return path


def read_csv(path) -> list[dict]:
    return list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
