"""Memoria de resultados: analiza cada publicación, ve qué funciona en ESA cuenta y lo propone para la siguiente.

Sirve para cualquier nicho: cada publicación se compara solo con las demás de su misma cuenta, plataforma y edad.
Los datos viven en ~/.scme/resultados.json (o SCME_HOME), fuera de la skill y de los proyectos.
"""
from __future__ import annotations

import csv
import random
import shutil
import statistics
from datetime import datetime, timedelta
from pathlib import Path

from . import metrics
from .base_profile import folder
from .errors import ValidationFailed
from .util import load_json, normalize, now_iso, save_json

TRAITS = ("formato", "tema", "gancho", "estilo", "duracion")
INFO = ("cuenta", "plataforma", "pieza", "fecha", "formato", "tema", "gancho", "estilo", "objetivo", "duracion_seg", "pagada")
CORTES = ("24h", "7d", "total")
RATES = ("mensajes", "cotizaciones", "seguidores", "guardados", "compartidos", "comentarios", "likes")
SIGNALS = (*RATES, "retencion", "alcance")
LABEL = {"retencion": "tiempo de reproducción", "cotizaciones": "cotizaciones", "likes": "me gusta"}
MIN_SIDE = 3                      # publicaciones a cada lado de la comparación
SHUFFLES = 400                    # repartos al azar con los que se compara cada hallazgo
CLUE, PATTERN = 0.20, 0.05        # frecuencia máxima con la que el azar daría algo igual de fuerte

# Encabezados de exportaciones (Meta Business Suite, Metricool…) → nombre interno.
ALIASES = {
    "pieza": ("pieza", "id", "post id", "id de la publicacion", "identificador de la publicacion", "id_publicacion"),
    "fecha": ("fecha", "fecha_publicacion", "publish time", "hora de publicacion", "date"),
    "plataforma": ("plataforma", "platform", "red"), "cuenta": ("cuenta",),
    "formato": ("formato", "post type", "tipo de publicacion", "type"),
    "tema": ("tema",), "gancho": ("gancho",), "estilo": ("estilo",), "objetivo": ("objetivo",), "pagada": ("pagada",),
    "corte": ("corte",), "fuente": ("fuente",),
    "duracion_seg": ("duracion_seg", "duration (sec)", "duracion (segundos)"),
    "alcance": ("alcance", "reach"), "vistas": ("vistas", "views", "visualizaciones", "reproducciones", "plays"),
    "likes": ("likes", "me gusta", "reactions", "reacciones"), "comentarios": ("comentarios", "comments"),
    "compartidos": ("compartidos", "shares", "veces compartido", "veces que se compartio"),
    "guardados": ("guardados", "saves", "veces guardado", "veces que se guardo"),
    "seguidores": ("seguidores", "follows", "seguimientos"), "mensajes": ("mensajes", "messages"),
    "cotizaciones": ("cotizaciones",), "tiempo_medio_seg": ("tiempo_medio_seg",), "retencion": ("retencion",),
    "visitas_perfil": ("visitas_perfil",), "alcance_no_seguidores": ("alcance_no_seguidores",),
}
HEADER = {alias: key for key, names in ALIASES.items() for alias in names}


def _path() -> Path:
    return folder() / "resultados.json"


def load() -> list[dict]:
    return load_json(_path(), default={"publicaciones": []})["publicaciones"]


def _save(posts: list[dict]):
    if _path().exists():
        shutil.copy2(_path(), _path().with_name("resultados.anterior.json"))
    save_json(_path(), {"actualizado": now_iso(), "publicaciones": posts})


def _date(text) -> datetime | None:
    text = (text or "").strip()
    for value, fmt in ((text[:10], "%Y-%m-%d"), (text.split(" ")[0], "%m/%d/%Y"), (text.split(" ")[0], "%d/%m/%Y")):
        try:
            found = datetime.strptime(value, fmt)
        except ValueError:
            continue
        if found <= datetime.now() + timedelta(days=1):
            return found
    return None


def _key(p) -> tuple:
    return p["cuenta"], p["plataforma"], p["pieza"]


def _default(posts: list[dict]) -> str:
    """Si solo hay una cuenta guardada, es esa; así una pieza nueva no abre otra cuenta por olvido."""
    names = {p["cuenta"] for p in posts if "cuenta" in p}
    return names.pop() if len(names) == 1 else "principal"


def _merge(posts: list[dict], values: dict) -> dict:
    """Crea la publicación o completa la que ya existe; nunca borra lo que no se menciona."""
    unknown = sorted(set(values) - set(INFO) - set(metrics.MEASURES) - {"corte", "fuente"})
    if unknown:
        raise ValidationFailed("Datos desconocidos: " + ", ".join(unknown) + ".",
                               action="Usa: " + ", ".join((*INFO, "corte", *metrics.MEASURES)) + ".")
    values = {k: v for k, v in values.items() if v not in (None, "")}
    if str(values.get("fuente", "")).lower() == "fixture":
        raise ValidationFailed("Los datos de prueba no entran en la memoria de resultados.")
    if not values.get("pieza") or not values.get("plataforma"):
        raise ValidationFailed("Falta el nombre de la publicación o la plataforma.", action="Ejemplo: pieza=reel-01 plataforma=instagram")
    info = {k: normalize(str(values[k])) if k not in ("pieza", "fecha", "duracion_seg") else values[k] for k in INFO if k in values}
    info["pieza"], info["cuenta"] = str(info["pieza"]).strip(), info.get("cuenta") or _default(posts)
    if "fecha" in info:
        day = _date(str(info["fecha"]))
        if not day:
            raise ValidationFailed(f"Fecha no válida: {info['fecha']}.", action="Usa AAAA-MM-DD y una fecha que ya pasó.")
        info["fecha"] = day.strftime("%Y-%m-%d")
    try:
        numbers = {k: metrics._num(str(values[k])) for k in metrics.MEASURES if k in values}
        if "duracion_seg" in info:
            info["duracion_seg"] = metrics._num(str(info["duracion_seg"]))
    except ValueError as exc:
        raise ValidationFailed(f"Número no válido: {exc}") from exc
    corte = values.get("corte")
    if numbers and corte not in CORTES:
        raise ValidationFailed("Di a qué edad se tomaron los números.", action="corte=24h, corte=7d o corte=total")
    post = next((p for p in posts if _key(p) == _key(info)), None)
    if post is None:
        post = {"medidas": {}}
        posts.append(post)
    post.update(info)
    if numbers:
        post["medidas"].setdefault(corte, {}).update(numbers)
    return post


def from_project(project) -> dict:
    """Rasgos de una pieza hecha con SCME, para no preguntarlos otra vez."""
    root = Path(project)
    cfg, plan = load_json(root / "project.json", default={}), load_json(root / "plan.json", default={})
    params, topic = cfg.get("params", {}), cfg.get("topic", {})
    hooks, chosen = plan.get("hooks") or [], plan.get("chosen_hook")
    hook = hooks[chosen] if isinstance(chosen, int) and 0 <= chosen < len(hooks) else {}
    out = {"pieza": root.resolve().name, "formato": params.get("formato"), "estilo": params.get("estilo"), "objetivo": params.get("objetivo"),
           "duracion_seg": params.get("duracion"), "gancho": hook.get("type"),
           "tema": topic.get("category") if topic.get("category") != "otro" else None}
    if params.get("plataforma") not in (None, "multiple"):
        out["plataforma"] = params["plataforma"]
    return {k: v for k, v in out.items() if v not in (None, "")}


def record(values: dict, project=None) -> dict:
    posts = load()
    post = _merge(posts, {**(from_project(project) if project else {}), **values})
    _save(posts)
    return post


def import_csv(path, account: str | None = None, corte: str | None = None, platform: str | None = None) -> dict:
    """Importa una exportación. Sin columna de edad se guarda como «total» y se omiten las de menos de 7 días."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        header, rows = reader.fieldnames or [], list(reader)
    if any(h and h.endswith(("_24h", "_7d", "_24h_seg", "_7d_seg")) for h in header):
        keep = set(INFO) | set(metrics.MEASURES) | {"corte", "fuente"}
        rows = [{**{k: v for k, v in r.items() if k in keep}, "fecha": r.get("fecha_publicacion")} for r in metrics.load_csv(path)]
        ignored = metrics.unrecognized_columns(path)
    else:
        names = {h: HEADER.get(normalize(h or "").strip()) for h in header}
        ignored = [h for h, k in names.items() if h and not k]
        rows = [{names[h]: v for h, v in r.items() if names.get(h) and (v or "").strip()} for r in rows]
    posts, saved, skipped = load(), 0, []
    for i, r in enumerate(rows, 2):
        r = {k: v for k, v in r.items() if v not in (None, "", "sin_plataforma")}
        r.setdefault("corte", corte or "total")
        for key, value in (("cuenta", account), ("plataforma", platform)):
            if value:
                r[key] = value
        day = _date(str(r.get("fecha", "")))
        if r["corte"] == "total" and (not day or datetime.now() - day < timedelta(days=7)):
            skipped.append(f"{r.get('pieza', f'fila {i}')}: " + ("tiene menos de 7 días" if day else "sin fecha legible"))
            continue
        try:
            _merge(posts, r)
            saved += 1
        except ValidationFailed as exc:
            skipped.append(f"{r.get('pieza', f'fila {i}')}: {exc.message}")
    if saved:
        _save(posts)
    return {"guardadas": saved, "omitidas": skipped, "columnas_no_usadas": ignored}


def remove(piece: str, account: str | None = None) -> int:
    posts = load()
    account = account or _default(posts)
    left = [p for p in posts if not (p["pieza"] == piece and p["cuenta"] == normalize(account))]
    if len(left) != len(posts):
        _save(left)
    return len(posts) - len(left)


def _trait(p: dict, name: str):
    if name != "duracion":
        return p.get(name)
    secs = p.get("duracion_seg")
    return None if not secs else "menos de 20 s" if secs < 20 else "20 a 45 s" if secs <= 45 else "más de 45 s"


def _percentile(value, values) -> float:
    below, same = sum(v < value for v in values), sum(v == value for v in values)
    return 50.0 if len(values) < 2 else (below + (same - 1) / 2) * 100 / (len(values) - 1)


def _signals(p: dict, m: dict, base: str | None) -> dict:
    """Totales, no porcentajes: 1 me gusta de 2 personas no vale más que 60 de 1 000."""
    out = {k: m[k] for k in RATES if m.get(k) is not None}
    if m.get("retencion") is not None:
        out["retencion"] = m["retencion"]
    elif m.get("tiempo_medio_seg") and p.get("duracion_seg"):
        out["retencion"] = m["tiempo_medio_seg"] * 100 / p["duracion_seg"]
    if base:
        out["alcance"] = m[base]
    return out


def _tests(items: list[dict]) -> list[tuple]:
    """Comparaciones posibles: (rasgo, valor, posiciones con él, posiciones con otro valor)."""
    out = []
    for t in TRAITS:
        have = {i: _trait(p, t) for i, p in enumerate(items)}
        for value in sorted({v for v in have.values() if v}):
            a, b = [i for i, v in have.items() if v == value], [i for i, v in have.items() if v and v != value]
            if min(len(a), len(b)) >= MIN_SIDE:
                out.append((t, value, a, b))
    return out


def _strength(scores: list[float], a: list[int], b: list[int]) -> tuple[float, float]:
    """(parte de los duelos que gana «a», fuerza corregida por cantidad de publicaciones)."""
    wins = sum(1.0 if scores[x] > scores[y] else 0.5 if scores[x] == scores[y] else 0.0 for x in a for y in b) / (len(a) * len(b))
    return wins, abs(wins - .5) * (12 * len(a) * len(b) / (len(a) + len(b) + 1)) ** .5


def _findings(items: list[dict], scores: list[float]) -> list[dict]:
    """Compara cada rasgo y descarta lo que el azar también produciría al probar tantos rasgos a la vez."""
    tests = _tests(items)
    if not tests:
        return []
    rng, mixed, best = random.Random(7), list(scores), []
    for _ in range(SHUFFLES):
        rng.shuffle(mixed)
        best.append(max(_strength(mixed, a, b)[1] for *_, a, b in tests))
    out = []
    for t, value, a, b in tests:
        wins, force = _strength(scores, a, b)
        chance = (1 + sum(x >= force for x in best)) / (SHUFFLES + 1)
        if chance <= CLUE:
            out.append({"rasgo": t, "valor": value, "efecto": "mejor" if wins > .5 else "peor", "nivel": "patron" if chance <= PATTERN else "pista",
                        "gana": round(wins * 100), "azar": round(chance, 3), "n": len(a), "contra": len(b)})
    return sorted(out, key=lambda h: h["azar"])


def analyze(posts: list[dict], goal: str | None = None) -> dict:
    """Analiza publicaciones de UNA cuenta y plataforma. `goal` puntúa solo con esa señal (p. ej. mensajes)."""
    if goal and goal not in SIGNALS:
        raise ValidationFailed(f"Meta desconocida: {goal}.", action="Usa: " + ", ".join(SIGNALS) + ".")
    organic = [p for p in posts if p.get("pagada") not in ("si", "true", "1")]
    # Una sola edad y una sola base: las que más publicaciones cubran. Nunca se mezclan.
    options = [(sum(bool(p["medidas"].get(c, {}).get(b)) for p in organic), -i, c, b)
               for i, (c, b) in enumerate((c, b) for c in ("7d", "24h", "total") for b in ("alcance", "vistas"))]
    count, _, corte, base = max(options)
    used = [p for p in organic if p["medidas"].get(corte, {}).get(base)]
    if not used:
        count, _, corte, base = max((sum(bool(p["medidas"].get(c)) for p in organic), -i, c, None) for i, c in enumerate(CORTES))
        used = [p for p in organic if p["medidas"].get(corte)]
    result = {"corte": corte, "base": base, "analizadas": count, "pagadas": len(posts) - len(organic), "meta": goal, "publicaciones": [], "hallazgos": []}
    if not used:
        return result
    raw = [_signals(p, p["medidas"][corte], base) for p in used]
    pools = {k: [r[k] for r in raw if k in r] for k in SIGNALS}
    pools = {k: v for k, v in pools.items() if len(v) >= 2 and len(set(v)) > 1 and (not goal or k == goal)}
    scored = []
    for p, r in zip(used, raw):
        marks = {k: round(_percentile(r[k], pool)) for k, pool in pools.items() if k in r}
        if marks:
            scored.append((p, statistics.mean(marks.values()), marks))
    for p, score, marks in sorted(scored, key=lambda x: -x[1]):
        order = sorted(marks, key=marks.get)
        result["publicaciones"].append({"pieza": p["pieza"], "puntos": round(score), "fuerte": order[-1] if marks[order[-1]] > 60 else None,
                                        "debil": order[0] if marks[order[0]] < 40 else None, **{t: _trait(p, t) for t in TRAITS}})
    result["hallazgos"] = _findings([p for p, *_ in scored], [x for _, x, _ in scored])
    return result


def groups(posts: list[dict]) -> dict:
    out: dict = {}
    for p in posts:
        out.setdefault((p["cuenta"], p["plataforma"]), []).append(p)
    return dict(sorted(out.items()))


def _name(p: dict) -> str:
    """Cómo reconoce el usuario su publicación: un código de Instagram solo no le dice nada."""
    if not p.get("tema"):
        return p["pieza"]
    return f"{p.get('formato') or 'publicación'} de {p['tema']} del {p['fecha']} [{p['pieza']}]"


def pending(posts: list[dict]) -> list[str]:
    """Publicaciones con fecha a las que ya les tocaba medición y no la tienen."""
    out = []
    for p in posts:
        day = _date(p.get("fecha", ""))
        if not day or "total" in p["medidas"]:
            continue
        age = (datetime.now() - day).days
        if 7 <= age <= 30 and "7d" not in p["medidas"]:
            out.append(f"{_name(p)} (7 días)")
        elif 1 <= age < 7 and "24h" not in p["medidas"]:
            out.append(f"{_name(p)} (24 horas)")
    return out


def _advice(a: dict) -> list[str]:
    said = {"patron": "PATRÓN", "pista": "pista"}
    lines = [f"  {'Repetir' if h['efecto'] == 'mejor' else 'Cuidado con'}: {h['rasgo']} «{h['valor']}» [{said[h['nivel']]}: {h['n']} publicaciones contra "
             f"{h['contra']}; gana {h['gana']} de cada 100 comparaciones]" for h in a["hallazgos"][:6]]
    if not lines:
        lines = [f"  Todavía no hay una diferencia clara ({a['analizadas']} publicaciones con datos). No inventar conclusiones; seguir probando."]
    return lines


def text(posts: list[dict], goal: str | None = None, detail: bool = True) -> str:
    if not posts:
        return "Aún no hay publicaciones guardadas. Usa: resultados registrar pieza=… plataforma=… corte=7d alcance=… guardados=…"
    out = []
    for (account, platform), group in groups(posts).items():
        a = analyze(group, goal)
        out.append(f"RESULTADOS · cuenta {account} · {platform} · {a['analizadas']} de {len(group)} publicaciones con datos comparables ({a['corte']})")
        if detail:
            for p in a["publicaciones"]:
                why = [f"fuerte en {LABEL.get(p['fuerte'], p['fuerte'])}" if p["fuerte"] else "", f"débil en {LABEL.get(p['debil'], p['debil'])}" if p["debil"] else ""]
                traits = " · ".join(str(p[t]) for t in TRAITS if p[t])
                out.append(f"  {p['puntos']:>3}/100  {p['pieza']}  ({traits or 'sin rasgos anotados'})  {'; '.join(w for w in why if w)}")
        elif a["publicaciones"]:
            out.append(f"  Mejor publicación: {a['publicaciones'][0]['pieza']}")
        out += _advice(a)
        if a["analizadas"] and not a["base"]:
            out.append("  Medido sin alcance ni vistas: solo conteos públicos. Pide los Insights para una conclusión seria.")
        if a["pagadas"]:
            out.append(f"  {a['pagadas']} con publicidad pagada quedaron fuera de la comparación.")
    late = pending(posts)
    if late:
        out.append("Pide al usuario los números de: " + ", ".join(late[:5]) + (f" y {len(late) - 5} más" if len(late) > 5 else ""))
    out.append("Los puntos comparan solo dentro de la misma cuenta. Son coincidencias, no prueba de causa: repite lo que funciona y cambia UNA cosa por pieza.")
    return "\n".join(out)


def notice() -> str:
    """Resumen corto para el inicio de cada pieza."""
    posts = load()
    return "" if not posts else text(posts, detail=False) + "\nLo que pida el usuario manda. Si el tema es otro, usa formato, gancho y duración, no el tema ganador."
