"""Radar de nicho: convierte una investigación fechada en ideas nuevas y recuerda las que ya se dieron.

La búsqueda la hace el agente con sus herramientas; aquí se decide qué buscar, se valida la evidencia y se evita repetir.
Sirve para cualquier nicho. Los datos viven en ~/.scme/radar.json (o SCME_HOME).
"""
from __future__ import annotations

import shutil
from datetime import date, datetime
from pathlib import Path

from . import base_profile, results
from .errors import ValidationFailed
from .research import validate_research
from .util import load_json, normalize, now_iso, save_json

STATES = ("nueva", "usada", "descartada")
REQUIRED = ("titulo", "tema", "gancho", "formato", "por_que")
OPTIONAL = ("conexion", "caduca")
FRESH_DAYS = 7
SAME = 0.6          # parte de palabras en común a partir de la cual dos ideas son la misma
STOP = set("a al ante con como cual cuando de del desde donde el en entre es esta este esto la las lo los mas mi no o para pero por porque que se si sin "
           "son su sus te tu un una uno y ya the of to and in is for on this that your you it".split())


def _path() -> Path:
    return base_profile.folder() / "radar.json"


def load() -> dict:
    return load_json(_path(), default={"ideas": [], "revisiones": {}})


def _save(data: dict):
    if _path().exists():
        shutil.copy2(_path(), _path().with_name("radar.anterior.json"))
    save_json(_path(), {**data, "actualizado": now_iso()})


def _niche(niche: str | None) -> tuple[str, bool]:
    """(nicho, es el del perfil). Sin nicho dado se usa el del perfil."""
    own = (base_profile.get() or {}).get("nicho", "")
    chosen = (niche or own).strip()
    if not chosen:
        raise ValidationFailed("Falta el nicho.", action='Usa --nicho "repostería casera" o guarda el perfil.')
    return chosen, normalize(chosen) == normalize(own)


def is_own(niche: str | None) -> bool:
    return _niche(niche)[1]


def _words(text: str) -> set[str]:
    clean = "".join(c if c.isalnum() else " " for c in normalize(text))
    # Raíz corta: «playera/playeras» y «ilusión/ilusiones» cuentan como la misma palabra.
    return {w[:5] for w in clean.split() if len(w) > 2 and w not in STOP}


def same(a: str, b: str) -> bool:
    x, y = _words(a), _words(b)
    if not x or not y:
        return normalize(a) == normalize(b)
    return len(x & y) / len(x | y) >= SAME


def _day(text, field: str) -> date:
    try:
        return datetime.strptime(str(text)[:10], "%Y-%m-%d").date()
    except ValueError:
        raise ValidationFailed(f"{field} debe tener formato AAAA-MM-DD: «{text}».") from None


def _of(data: dict, niche: str) -> list[dict]:
    return [i for i in data["ideas"] if normalize(i["nicho"]) == normalize(niche)]


def _expired(idea: dict) -> bool:
    return bool(idea.get("caduca")) and _day(idea["caduca"], "caduca") < date.today()


def _check(idea: dict, sources: dict) -> dict:
    name = str(idea.get("titulo") or "sin título")[:60]
    unknown = sorted(set(idea) - {*REQUIRED, *OPTIONAL, "fuentes"})
    if unknown:
        raise ValidationFailed(f"Idea «{name}»: datos desconocidos: {', '.join(unknown)}.")
    missing = [k for k in REQUIRED if not str(idea.get(k) or "").strip()]
    if missing:
        raise ValidationFailed(f"Idea «{name}»: falta {', '.join(missing)}.")
    ids = idea.get("fuentes") or []
    if not isinstance(ids, list) or not ids or any(i not in sources for i in ids):
        raise ValidationFailed(f"Idea «{name}»: fuentes debe citar ids de sources.", action="Una idea sin evidencia no es del radar; propónla aparte como hipótesis.")
    if idea.get("caduca"):
        _day(idea["caduca"], f"Idea «{name}»: caduca")
    return {**{k: str(idea[k]).strip() for k in (*REQUIRED, *OPTIONAL) if idea.get(k)},
            "evidencia": [{k: sources[i].get(k) for k in ("title", "url", "document", "date_accessed") if sources[i].get(k)} for i in ids]}


def save(research: dict, niche: str | None = None) -> dict:
    """Guarda las ideas nuevas de una investigación válida. Todo o nada; las repetidas se devuelven aparte."""
    niche, _ = _niche(niche)
    report = validate_research(research)
    if not report["ok"]:
        raise ValidationFailed("La investigación tiene errores: " + " ".join(report["errors"][:5]), action="Corrige con validate-research.")
    ideas = research.get("ideas")
    if not isinstance(ideas, list) or not ideas:
        raise ValidationFailed("Falta la lista ideas.", action="Formato en workflows/radar.md.")
    sources = {s.get("id"): s for s in research.get("sources") or []}
    stale = [i for i, s in sources.items() if (date.today() - _day(s["date_accessed"], f"Fuente {i}: date_accessed")).days > FRESH_DAYS]
    if stale:
        raise ValidationFailed(f"Fuentes consultadas hace más de {FRESH_DAYS} días: {', '.join(map(str, stale))}.", action="Vuelve a abrirlas y actualiza date_accessed.")
    checked = [_check(i, sources) for i in ideas]
    data = load()
    known = [(i["titulo"], f"ya estaba en el radar ({i['estado']})") for i in _of(data, niche)]
    known += [(p["pieza"], "ya se publicó") for p in results.load()]
    added, repeated = [], []
    number = max((i["id"] for i in data["ideas"]), default=0)
    for idea in checked:
        clash = next((why for text, why in known if same(idea["titulo"], text)), None)
        if clash:
            repeated.append({"titulo": idea["titulo"], "motivo": clash})
            continue
        number += 1
        added.append({"id": number, "nicho": niche, "estado": "nueva", "fecha": date.today().isoformat(), **idea})
        known.append((idea["titulo"], "repetida en esta misma lista"))
    data["ideas"] += added
    data["revisiones"][normalize(niche)] = date.today().isoformat()
    _save(data)
    return {"nuevas": added, "repetidas": repeated}


def mark(number, state: str) -> dict:
    data = load()
    idea = next((i for i in data["ideas"] if str(i["id"]) == str(number)), None)
    if not idea:
        raise ValidationFailed(f"No hay idea {number}.", action="Mira los números con: radar ver")
    if state not in STATES:
        raise ValidationFailed(f"Estado desconocido: {state}.")
    idea["estado"] = state
    _save(data)
    return idea


def _line(i: dict) -> str:
    link = next((e.get("url") or e.get("document") for e in i["evidencia"]), "")
    end = f" · caduca {i['caduca']}" if i.get("caduca") else ""
    join = f"\n     Conexión con la cuenta: {i['conexion']}" if i.get("conexion") else ""
    return f"  {i['id']}. {i['titulo']} ({i['formato']} · {i['tema']}{end})\n     Gancho: {i['gancho']}\n     Por qué: {i['por_que']} [{link}]{join}"


def text(niche: str | None = None) -> str:
    """Estado del radar y encargo de búsqueda para el agente."""
    niche, own = _niche(niche)
    data = load()
    mine = _of(data, niche)
    accounts = (base_profile.get() or {}).get("cuentas", "") if own else ""
    fresh = [i for i in mine if i["estado"] == "nueva" and not _expired(i)]
    last = data["revisiones"].get(normalize(niche))
    age = (date.today() - _day(last, "revisión")).days if last else None
    out = [f"RADAR · {niche} · " + ("nunca revisado" if age is None else "revisado hoy" if age == 0 else f"última revisión hace {age} días")]
    if accounts and normalize(accounts) != "ninguna":
        out.append(f"Cuentas a revisar: {accounts}")
        if not results.load():
            out.append(f"  SIN NÚMEROS: pide acceso antes de recomendar; {base_profile.ACCESS}. Si no puedes verla, dilo al principio, no al final.")
    out += ["Ideas sin usar:", *map(_line, fresh)] if fresh else ["No hay ideas sin usar."]
    if age is None or age >= FRESH_DAYS or not fresh:
        profile = (base_profile.get() or {}) if own else {}
        out.append("TOCA INVESTIGAR (workflows/radar.md):")
        if profile.get("zona"):
            out.append(f"  Zona e idioma: {profile['zona']}")
        elif own:
            out.append("  Sin zona guardada: pregúntala antes de buscar precios, fechas o competencia.")
        if profile.get("cliente"):
            out.append(f"  Público: {profile['cliente']}")
        out.append("  Busca: 1) qué pregunta o reclama la gente  2) formatos que destacan contra la mediana de su perfil  "
                   "3) fechas y temporada de las próximas 6 semanas  4) temas curiosos fuera del nicho que se puedan conectar")
        skip = [i["titulo"] for i in mine if i["estado"] != "nueva" or _expired(i)][-12:]
        if skip:
            out.append("  No repetir: " + " · ".join(skip))
        out.append("  Guardar: radar guardar investigacion.json")
    out.append("Al producir una idea: radar usar N · Si no gusta: radar descartar N")
    return "\n".join(out)


def notice() -> str:
    """Una línea al empezar una pieza; nada si el radar no se usa."""
    profile = base_profile.get() or {}
    if not profile.get("nicho"):
        return ""
    ready = [i for i in _of(load(), profile["nicho"]) if i["estado"] == "nueva" and not _expired(i)]
    return f"RADAR: {len(ready)} ideas sin usar (radar ver). Solo si el usuario pide ideas; si ya dio tema, manda su tema." if ready else ""
