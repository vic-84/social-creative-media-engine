"""Catálogos de estilo visual (M33), animación (M34) y voz (M04); modos de selección."""
from __future__ import annotations

from functools import lru_cache

from .util import SKILL_ROOT, load_json, normalize

STYLES_DIR = SKILL_ROOT / "styles"

# Nombres exigidos por el maestro (§5 y §6): la prueba comprueba que todos existen como id o alias.
REQUIRED_VISUAL = [
    "hiperrealista", "cinematografico", "documental", "fotografia comercial", "visualizacion cientifica", "render 3d realista",
    "cartoon 2d", "cartoon 3d", "anime", "comic", "pixel art", "low poly", "claymation", "paper craft", "gta vi",
    "voxel clasico", "voxel cinematografico", "voxel isometrico", "voxel 3d animado",
    "3d realista", "3d estilizado", "3d isometrico", "3d cinematografico", "3d videojuego", "3d producto", "3d educativo",
    "acuarela", "oleo", "gouache", "lapiz", "tinta y grabado", "graffiti urbano",
    "cyberpunk", "steampunk", "synthwave", "retro vintage", "minimalista", "isometrico",
]
REQUIRED_ANIMATIONS = [
    "ken_burns", "parallax_25d", "motion_graphics", "kinetic_typography", "character_animation", "frame_by_frame",
    "stop_motion", "morphing", "particulas", "visualizacion_cientifica", "exploded_view", "whiteboard", "data_animation",
    "animacion_3d", "voxel_animado", "image_to_video", "text_to_video", "lip_sync", "camara_orbital",
    "camara_cinematografica", "ensamblaje", "sin_animacion",
]
REQUIRED_VOICES = ["natural", "documental", "cinematografico", "educativo", "publicitario", "epico", "misterioso", "energico",
                   "profesional", "emotivo", "cartoon", "robotico", "humoristico", "reflexivo", "podcast", "personalizado"]
SELECTION_MODES = ("manual", "inteligente", "hibrida", "experimental")


@lru_cache(maxsize=None)
def catalog(name: str) -> dict:
    return load_json(STYLES_DIR / f"{name}.json")


def _key(text):
    return normalize(text).replace("_", " ").replace("-", " ")


def find_style(query: str):
    q = _key(query)
    for s in catalog("visual-styles")["styles"]:
        if q in {_key(s["id"]), _key(s["label"])} | {_key(a) for a in s.get("aliases", [])}:
            return s
    return None


def find_family(query: str):
    q = _key(query)
    return next((f for f in catalog("visual-styles")["families"] if q in {_key(f["id"]), _key(f["label"])}), None)


def find_animation(query: str):
    q = _key(query)
    return next((t for t in catalog("animations")["techniques"] if q in {_key(t["id"]), _key(t["label"])}), None)


def find_voice(query: str):
    q = _key(query)
    return next((v for v in catalog("voice-styles")["styles"] if q in {_key(v["id"]), _key(v["label"])}), None)


def suggest_styles(category: str, n: int = 3) -> list[dict]:
    ids = catalog("visual-styles")["smart_selection"].get(category) or catalog("visual-styles")["smart_selection"]["otro"]
    return [find_style(i) for i in ids[:n]]


def select_style(value: str | None, mode: str | None, category: str) -> dict:
    """Devuelve el estilo final con modo y motivo declarados."""
    value = (value or "inteligente").strip()
    mode = mode or ("manual" if value not in ("inteligente", "") else "inteligente")
    if value.lower().startswith("personalizado:"):
        desc = value.split(":", 1)[1].strip()
        return {"id": "personalizado", "label": "Personalizado", "family": "personalizado", "descriptors": [desc],
                "selection_mode": "manual", "custom": desc, "reason": "Estilo personalizado indicado por el usuario."}
    if "+" in value:  # híbrida: mezcla de dos estilos
        parts = [find_style(p) for p in value.split("+")]
        if all(parts):
            return {"id": "+".join(p["id"] for p in parts), "label": " + ".join(p["label"] for p in parts),
                    "family": "hibrida", "descriptors": [d for p in parts for d in p["descriptors"]],
                    "selection_mode": "hibrida", "reason": "Mezcla pedida por el usuario; se combinan descriptores de ambos estilos.",
                    "components": [p["id"] for p in parts], "restrictions": [r for p in parts for r in p.get("restrictions", [])]}
    if value != "inteligente":
        style = find_style(value)
        if style:
            return {**style, "selection_mode": "manual", "reason": "Elegido explícitamente por el usuario."}
        family = find_family(value)
        if family:  # híbrida: el usuario da la familia, SCME concreta la variante
            members = [s for s in catalog("visual-styles")["styles"] if s["family"] == family["id"]]
            ranked = sorted(members, key=lambda s: (category not in s.get("affinity", []), members.index(s)))
            pick = ranked[0]
            return {**pick, "selection_mode": "hibrida",
                    "reason": f"Familia «{family['label']}» elegida por el usuario; variante «{pick['label']}» por afinidad con {category}."}
        return {"id": "desconocido", "label": value, "selection_mode": "manual", "unknown": True,
                "reason": f"«{value}» no está en el catálogo: pide corrección o úsalo como personalizado:{value}."}
    smart = suggest_styles(category, 3)
    if mode == "experimental":
        base_family = smart[0]["family"]
        options = [s for s in catalog("visual-styles")["styles"] if s["family"] != base_family and category not in s.get("affinity", [])]
        pick = options[0] if options else smart[-1]
        return {**pick, "selection_mode": "experimental", "experimental": True,
                "reason": f"Prueba experimental fuera de la afinidad habitual de {category}; compárala con «{smart[0]['label']}» en una prueba A/B."}
    pick = smart[0]
    return {**pick, "selection_mode": "inteligente", "alternatives": [s["id"] for s in smart[1:]],
            "reason": f"Afinidad del catálogo para la categoría {category}."}


def select_animation(value: str | None, category: str, available_engines: set | None = None) -> dict:
    value = (value or "inteligente").strip()
    if value != "inteligente":
        tech = find_animation(value)
        if tech:
            return {**tech, "selection_mode": "manual", "reason": "Elegida explícitamente por el usuario."}
        return {"id": "desconocido", "label": value, "unknown": True, "reason": "Técnica fuera del catálogo."}
    ids = catalog("animations")["smart_selection"].get(category) or catalog("animations")["smart_selection"]["otro"]
    techs = [find_animation(i) for i in ids]
    usable = [t for t in techs if t["status_v1"] == "implementado" and (available_engines is None or set(t["engines"]) & available_engines)]
    pick = usable[0] if usable else techs[0]
    reason = f"Afinidad para {category}"
    if usable and pick is not techs[0]:
        reason += f"; «{techs[0]['label']}» se descartó porque su estado es {techs[0]['status_v1']} o su motor no está disponible"
    return {**pick, "selection_mode": "inteligente", "alternatives": [t["id"] for t in techs if t is not pick], "reason": reason + "."}


def animation_kind(technique_id: str) -> str | None:
    t = find_animation(technique_id)
    return t["kind"] if t else None


def validate_catalogs() -> list[str]:
    errors = []
    vs = catalog("visual-styles")
    families = {f["id"] for f in vs["families"]}
    ids, aliases = set(), {}
    for s in vs["styles"]:
        if s["id"] in ids:
            errors.append(f"id de estilo repetido: {s['id']}")
        ids.add(s["id"])
        if s["family"] not in families:
            errors.append(f"{s['id']}: familia inexistente {s['family']}")
        for a in s.get("aliases", []):
            k = _key(a)
            if k in aliases and aliases[k] != s["id"]:
                errors.append(f"alias «{a}» apunta a {aliases[k]} y a {s['id']}")
            aliases[k] = s["id"]
        if not s.get("descriptors"):
            errors.append(f"{s['id']}: sin descriptores")
    for name in REQUIRED_VISUAL:
        if not find_style(name):
            errors.append(f"falta el estilo del maestro: {name}")
    for cat, picks in vs["smart_selection"].items():
        for p in picks:
            if p not in ids:
                errors.append(f"smart_selection[{cat}] apunta a {p} inexistente")
    an = catalog("animations")
    an_ids = [t["id"] for t in an["techniques"]]
    for name in REQUIRED_ANIMATIONS:
        if name not in an_ids:
            errors.append(f"falta la animación del maestro: {name}")
    for t in an["techniques"]:
        if t["kind"] not in ("camera_move", "real_animation", "none"):
            errors.append(f"{t['id']}: kind inválido")
        if t["status_v1"] not in ("implementado", "manual", "contrato", "bloqueado"):
            errors.append(f"{t['id']}: status_v1 inválido")
    for cat, picks in an["smart_selection"].items():
        for p in picks:
            if p not in an_ids:
                errors.append(f"animations.smart_selection[{cat}] apunta a {p} inexistente")
    vo = [v["id"] for v in catalog("voice-styles")["styles"]]
    for name in REQUIRED_VOICES:
        if name not in vo:
            errors.append(f"falta el estilo vocal del maestro: {name}")
    return errors


def markdown(name: str) -> str:
    if name == "visual-styles":
        vs = catalog(name)
        out = ["# Catálogo de estilos visuales (M33)", "", "Generado desde `visual-styles.json` (`scme.py styles --markdown`). No editar a mano.", "",
               "Selección: manual (id o alias), inteligente (afinidad por categoría), híbrida (familia o `a+b`), experimental (fuera de la afinidad, para A/B) o `personalizado:<descripción>`.", ""]
        for fam in vs["families"]:
            out += [f"## {fam['label']}", "", "| id | Estilo | Alias | Motores v1 | Restricciones |", "|---|---|---|---|---|"]
            for s in vs["styles"]:
                if s["family"] == fam["id"]:
                    out.append(f"| `{s['id']}` | {s['label']} | {', '.join(s.get('aliases', [])) or '—'} | {', '.join(s['engines'])} | {' '.join(s.get('restrictions', [])) or '—'} |")
            out.append("")
        out += ["## Selección inteligente", "", "| Categoría | Estilos sugeridos (en orden) |", "|---|---|"]
        out += [f"| {k} | {', '.join(v)} |" for k, v in vs["smart_selection"].items()]
        return "\n".join(out) + "\n"
    if name == "animations":
        an = catalog(name)
        out = ["# Catálogo de animaciones (M34)", "", "Generado desde `animations.json`. `camera_move` = la cámara se mueve sobre algo fijo; `real_animation` = un motor mueve sujetos u objetos. Un zoom no es animación de personaje.", "",
               "| id | Técnica | Tipo | Motores | Estado v1 |", "|---|---|---|---|---|"]
        out += [f"| `{t['id']}` | {t['label']} | {t['kind']} | {', '.join(t['engines']) or '—'} | {t['status_v1']}{(' — ' + t['blocked_reason']) if t.get('blocked_reason') else ''} |" for t in an["techniques"]]
        out += ["", "## Selección inteligente", "", "| Categoría | Técnicas sugeridas |", "|---|---|"]
        out += [f"| {k} | {', '.join(v)} |" for k, v in an["smart_selection"].items()]
        return "\n".join(out) + "\n"
    if name == "voice-styles":
        vo = catalog(name)
        out = ["# Estilos vocales (M04)", "", "Generado desde `voice-styles.json`. Los controles `sapi` solo se aplican con el motor local SAPI; con voz propia o motores sin controles se usa la columna «Lectura».", "",
               "## Origen", "", "| id | Origen | Nota |", "|---|---|---|"]
        out += [f"| `{o['id']}` | {o['label']} | {o['note']} |" for o in vo["origins"]]
        out += ["", f"Modos de voz: {', '.join(vo['modes'])}.", "", "## Estilos", "", "| id | Estilo | rate | volume | pitch | Lectura |", "|---|---|---|---|---|---|"]
        out += [f"| `{v['id']}` | {v['label']} | {v['sapi']['rate']} | {v['sapi']['volume']} | {v['sapi']['pitch']} | {v['reading']} |" for v in vo["styles"]]
        out += ["", "## Interpretación por escena (ejemplo, adaptar)", "", "| Rol | Estilo |", "|---|---|"]
        out += [f"| {k} | {v} |" for k, v in vo["role_map_example"].items()]
        return "\n".join(out) + "\n"
    raise ValueError(name)


def write_markdown():
    for name in ("visual-styles", "animations", "voice-styles"):
        (STYLES_DIR / f"{name}.md").write_text(markdown(name), encoding="utf-8", newline="\n")
