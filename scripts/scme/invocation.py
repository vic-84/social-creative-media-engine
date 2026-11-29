"""Invocación vacía, directa, inteligente e híbrida; Topic Engine base (M12)."""
from __future__ import annotations

import re

from . import modules as modreg
from . import styles
from .util import VERSION, normalize, now_iso

KEY_ALIASES = {
    "tema": "tema", "topic": "tema", "modo": "modo", "mode": "modo", "formato": "formato", "format": "formato",
    "plataforma": "plataforma", "platform": "plataforma", "objetivo": "objetivo", "goal": "objetivo",
    "publico": "publico", "audience": "publico", "duracion": "duracion", "duration": "duracion",
    "estilo": "estilo", "style": "estilo", "seleccion_estilo": "seleccion_estilo", "style_mode": "seleccion_estilo",
    "animacion": "animacion", "animation": "animacion", "voz": "voz", "voice": "voz", "estilo_voz": "estilo_voz",
    "voice_style": "estilo_voz", "modo_voz": "modo_voz", "voice_mode": "modo_voz", "idioma": "idioma", "language": "idioma",
    "marca": "marca", "brand": "marca", "investigacion": "investigacion", "research": "investigacion",
    "validacion": "validacion", "validation": "validacion", "diapositivas": "diapositivas", "slides": "diapositivas",
    "presupuesto": "presupuesto", "budget": "presupuesto",
}
ENUMS = {
    "modo": ["completo", "investigar", "estrategia", "guion", "imagenes", "animaciones", "edicion", "analisis", "calendario", "carrusel", "video"],
    "formato": ["reel", "video", "carrusel", "story", "post", "short", "tiktok"],
    "plataforma": ["instagram", "facebook", "tiktok", "youtube", "linkedin", "x", "multiple"],
    "objetivo": ["seguidores", "guardados", "compartidos", "comentarios", "cotizaciones", "tiempo_medio", "alcance", "educar"],
    "voz": ["sintetica", "propia", "propia_mejorada", "inteligente", "ninguna"],
    "modo_voz": ["manual", "inteligente", "hibrida", "adaptativa", "personalizada"],
    "seleccion_estilo": list(styles.SELECTION_MODES),
}
VALUE_ALIASES = {
    "formato": {"carousel": "carrusel", "stories": "story", "historia de instagram": "story", "shorts": "short", "youtube shorts": "short"},
    "voz": {"sintética": "sintetica", "synthetic": "sintetica", "own": "propia", "mi voz": "propia", "no": "ninguna", "none": "ninguna"},
    "modo": {"full": "completo", "research": "investigar", "script": "guion", "images": "imagenes", "edit": "edicion", "analysis": "analisis"},
    "plataforma": {"ig": "instagram", "fb": "facebook", "yt": "youtube", "twitter": "x", "todas": "multiple", "varias": "multiple"},
}
DEFAULTS = {
    "modo": "completo", "formato": "reel", "publico": "público general", "duracion": "inteligente", "estilo": "inteligente",
    "seleccion_estilo": "inteligente", "animacion": "inteligente", "voz": "sintetica", "modo_voz": "inteligente",
    "idioma": "es-MX", "investigacion": True, "validacion": True, "plataforma": "instagram", "presupuesto": 0.0,
    "diapositivas": 7, "marca": None, "objetivo": "inteligente", "estilo_voz": "inteligente",
}

TOPIC_LEXICON = [
    ("ciencia_hipotetica", ["hipotetic", "y si ", "que pasaria", "podria existir", "podria haber", "vida en ", "especulativ", "teoria de", "futuro de la humanidad", "colonizar", "terraform"]),
    ("negocio_propio", ["mi taller", "mi tienda", "mi negocio", "mi marca", "pedido", "cliente", "playera", "gorra", "estampad", "cotiz", "serigraf", "dtf", "sublimad", "bordad"]),
    ("salud", ["salud", "nutricion", "dieta", "enfermedad", "sintoma", "medic", "detox", "licuado", "vitamina", "dormir", "ansiedad"]),
    ("tutorial", ["como hacer", "paso a paso", "tutorial", "aprende a", "guia para", "como se hace", "trucos para", "como usar", "como preparar"]),
    ("producto", ["producto", "lanzamiento", "unboxing", "resena", "nuevo modelo", "catalogo"]),
    ("tecnologia", ["tecnologia", "inteligencia artificial", " ia ", "software", "aplicacion", "computadora", "robot", "github", "codigo", "programacion", "internet", "chip", "smartphone", "automatiz"]),
    ("ciencia", ["ciencia", "fisica", "quimica", "biologia", "planeta", "luna", "espacio", "universo", "galaxia", "estrella", "celula", "adn", "arcoiris", "volcan", "atomo", "energia", "clima", "oceano", "gravedad", "luz ", "agujero negro", "dinosaur", "evolucion", "jupiter", "marte",
                 "escarcha", "hielo", "nieve", "granizo", "lluvia", "nube", "tormenta", "rayo", "relampago", "viento", "vapor",
                 "temperatura", "congela", "evapora", "condensa", "magnet", "electric", "sonido", "eclipse", "sismo", "terremoto"]),
    ("historia", ["historia de", "historico", "siglo", "guerra", "imperio", "antigu", "revolucion", "origen de", "civilizacion", "maya", "azteca", "faraon"]),
    ("ficcion", ["cuento", "ficcion", "personaje", "fantasia", "aventura", "dragon", "mundo de bloques", "minecraft", "voxel", "videojuego", "leyenda"]),
    ("emocion", ["amor", "familia", "regalo", "emocion", "recuerdo", "nostalgia", "amistad", "mama", "papa", "abuel", "boda"]),
    ("cultura", ["arte", "musica", "cultura", "tradicion", "fiesta", "cine", "libro", "pintura", "dia de muertos"]),
    ("deporte", ["futbol", "deporte", "partido", "entrenamiento", "atleta", "olimpi", "beisbol", "basquet"]),
    ("curiosidad", ["por que", "curiosidad", "dato", "sabias que", "misterio", "increible", "raro"]),
]
GOAL_BY_CATEGORY = {
    "tutorial": "guardados", "salud": "guardados", "tecnologia": "guardados",
    "historia": "compartidos", "emocion": "compartidos", "cultura": "compartidos", "deporte": "compartidos",
    "negocio_propio": "cotizaciones",
    "ciencia": "seguidores", "ciencia_hipotetica": "seguidores", "curiosidad": "seguidores", "ficcion": "seguidores",
    "producto": "seguidores", "otro": "seguidores",
}
DURATION_BY_CATEGORY = {
    "negocio_propio": (16, "revelación (12–18 s)"), "producto": (18, "revelación (12–18 s)"),
    "curiosidad": (24, "explicación corta"), "emocion": (24, "historia breve"), "deporte": (20, "revelación"),
    "tutorial": (30, "explicación (25–40 s)"), "tecnologia": (32, "explicación (25–40 s)"), "salud": (36, "explicación (25–40 s)"),
    "cultura": (30, "explicación (25–40 s)"), "historia": (36, "explicación (25–40 s)"), "ciencia": (36, "explicación (25–40 s)"),
    "ficcion": (40, "historia con desarrollo"),
    "ciencia_hipotetica": (60, "tema complejo: contexto, evidencia e incertidumbre no caben en 40 s"),
    "otro": (30, "explicación (25–40 s)"),
}
VOICE_STYLE_BY_CATEGORY = {
    "ciencia": "educativo", "ciencia_hipotetica": "documental", "historia": "documental", "emocion": "emotivo",
    "tutorial": "educativo", "negocio_propio": "natural", "producto": "natural", "ficcion": "cinematografico",
    "curiosidad": "natural", "tecnologia": "profesional", "salud": "profesional", "cultura": "natural",
    "deporte": "energico", "otro": "natural",
}
PROBLEM_CUES = ["error", "problema", "falla", "se perdia", "arreglar", "evitar", "corregir", "no funciona", "mal ", "ajustar", "solucion"]
SENSITIVE_CUES = ["salud", "enfermedad", "medic", "dieta", "inversion", "dinero", "credito", "nino", "menor", "politic", "eleccion"]
LEAD_IN = re.compile(r"^(?:por favor\s+)?(?:haz(?:me)?|crea(?:me)?|quiero|necesito|genera(?:me)?|prepara(?:me)?|produce|realiza|dame)\s+"
                     r"(?:un|una|el|la)?\s*(?:reel|video|carrusel|post|story|short|tiktok|guion|publicacion)?\s*(?:corto|largo)?\s*"
                     r"(?:sobre|de|acerca de|del|explicando)?\s*", re.I)


def parse_tokens(tokens: list[str]) -> tuple[dict, str]:
    params, free = {}, []
    for tok in tokens:
        m = re.match(r"^\s*([A-Za-zÁÉÍÓÚáéíóúñÑ_\-]+)\s*=\s*(.*)$", tok, re.S)
        if m:
            key = KEY_ALIASES.get(normalize(m.group(1)).replace("-", "_"))
            if key:
                params[key] = m.group(2).strip().strip('"').strip("'")
                continue
        free.append(tok)
    return params, " ".join(free).strip()


def _norm_value(key, value):
    if key in ("investigacion", "validacion"):
        return normalize(str(value)) in ("si", "sí", "true", "1", "yes", "on")
    if key == "diapositivas":
        return int(value)
    if key == "presupuesto":
        return float(value)
    if key == "duracion":
        v = normalize(str(value)).replace("s", "").strip()
        return int(v) if v.isdigit() else "inteligente"
    if key in ENUMS:
        v = normalize(value).replace(" ", "_")
        v = VALUE_ALIASES.get(key, {}).get(normalize(value), v)
        if v not in ENUMS[key]:
            raise ValueError(f"Valor «{value}» no válido para {key}. Opciones: {', '.join(ENUMS[key])}")
        return v
    return value


def classify_topic(text: str) -> tuple[str, list[str]]:
    t = f" {normalize(text)} "
    all_hits = {category: [w.strip() for w in words if w in t] for category, words in TOPIC_LEXICON}
    # Una pregunta especulativa sobre ciencia o tecnología es ciencia hipotética aunque tenga más términos científicos.
    if all_hits["ciencia_hipotetica"] and (all_hits["ciencia"] or all_hits["tecnologia"]):
        return "ciencia_hipotetica", all_hits["ciencia_hipotetica"] + all_hits["ciencia"] + all_hits["tecnologia"]
    best, best_hits = "otro", []
    for category, _ in TOPIC_LEXICON:
        if len(all_hits[category]) > len(best_hits):
            best, best_hits = category, all_hits[category]
    return best, best_hits


def central_question(topic: str) -> str:
    t = topic.strip().rstrip(".")
    if "?" in t:
        return t[t.find("¿"):] if "¿" in t else t
    n = normalize(t)
    if n.startswith("si "):  # «si podría haber vida…» → «¿Podría haber vida…?»
        t, n = t[3:].strip(), n[3:].strip()
        return f"¿{t[0].upper()}{t[1:]}?"
    if n.startswith(("como ", "por que ", "que ", "cuando ", "donde ", "quien ", "cual ", "podria ", "puede ", "es posible")):
        return f"¿{t[0].upper()}{t[1:]}?"
    return f"¿Qué hay que entender sobre {t[0].lower()}{t[1:]}?" if t else ""


def infer_from_text(text: str) -> dict:
    n = f" {normalize(text)} "
    out = {}
    if "carrusel" in n or "carousel" in n:
        out["formato"] = "carrusel"
    elif " story " in n or " stories " in n or " historia de instagram" in n:
        out["formato"] = "story"
    elif "youtube" in n and "short" not in n:
        out["formato"] = "video"
    for name, key in (("tiktok", "tiktok"), ("youtube", "youtube"), ("facebook", "facebook"), ("instagram", "instagram"), ("linkedin", "linkedin")):
        if name in n:
            out["plataforma"] = key if "plataforma" not in out else "multiple"
    if any(c in n for c in ("con mi voz", "mi propia voz", "yo lo grabo", "yo grabo", "voz propia")):
        out["voz"] = "propia"
    if any(c in n for c in ("sin voz", "sin narracion")):
        out["voz"] = "ninguna"
    m = re.search(r"(\d{1,3})\s*(?:s\b|seg|segundos)", n)
    if m:
        out["duracion"] = int(m.group(1))
    elif re.search(r"(\d)\s*minutos?", n):
        out["duracion"] = int(re.search(r"(\d)\s*minutos?", n).group(1)) * 60
    for cue, mode in (("solo el guion", "guion"), ("solo guion", "guion"), ("investiga", "investigar"), ("calendario", "calendario"),
                      ("insights", "analisis"), ("metricas", "analisis"), ("estrategia", "estrategia")):
        if cue in n:
            out["modo"] = mode
            break
    for name in styles.catalog("visual-styles")["styles"]:
        for label in [name["label"], *name.get("aliases", [])]:
            if len(label) > 3 and f" {normalize(label)} " in n:
                out.setdefault("estilo", name["id"])
    return out


def resolve(tokens: list[str]) -> dict:
    explicit_raw, free = parse_tokens(tokens)
    explicit = {k: _norm_value(k, v) for k, v in explicit_raw.items()}
    if not explicit and not free:
        kind = "vacia"
    elif explicit and not free:
        kind = "directa"
    elif free and not explicit:
        kind = "inteligente"
    else:
        kind = "hibrida"
    topic_text = explicit.get("tema") or LEAD_IN.sub("", free).strip()
    inferred_text = infer_from_text(free) if free else {}
    params, decisions = {}, []

    def decide(key, value, origin, reason):
        params[key] = value
        decisions.append({"parametro": key, "valor": value, "origen": origin, "motivo": reason})

    category, hits = classify_topic(topic_text) if topic_text else ("otro", [])
    for key in DEFAULTS:
        if key in explicit:
            decide(key, explicit[key], "explicito", "Indicado por el usuario.")
        elif key in inferred_text:
            decide(key, inferred_text[key], "inferido", "Detectado en la petición.")
    params["tema"] = topic_text
    if topic_text and "tema" not in explicit:
        decisions.append({"parametro": "tema", "valor": topic_text, "origen": "inferido", "motivo": "Texto libre de la petición."})
    fmt = params.get("formato", DEFAULTS["formato"])
    if "formato" not in params:
        decide("formato", fmt, "defecto", "Reel por defecto.")
    if "modo" not in params:
        decide("modo", "completo", "defecto", "Modo de producción completo por defecto.")
    if "objetivo" not in params:
        decide("objetivo", GOAL_BY_CATEGORY.get(category, "seguidores"), "inferido", f"Objetivo habitual para la categoría {category}.")
    if params.get("duracion", "inteligente") == "inteligente" and fmt not in ("carrusel", "post"):
        secs, why = DURATION_BY_CATEGORY.get(category, (30, "explicación"))
        if fmt == "story":
            secs, why = 15, "Story breve"
        elif fmt == "video" and secs < 60:
            secs, why = 60, "video horizontal o largo"
        decide("duracion", secs, "inferido", f"{why}; duración inteligente, ajustable al audio real.")
    elif fmt in ("carrusel", "post") and "duracion" not in explicit:
        decide("duracion", None, "defecto", "Sin duración en formatos de imagen.")
    if fmt in ("carrusel",) and "diapositivas" not in params:
        decide("diapositivas", 7, "defecto", "Siete láminas por defecto.")
    style = styles.select_style(params.get("estilo"), params.get("seleccion_estilo"), category)
    if "estilo" in inferred_text and "estilo" not in explicit:
        style["reason"] = "Estilo mencionado en la petición."
    elif "estilo" not in explicit:
        decisions.append({"parametro": "estilo", "valor": style["id"], "origen": "inferido", "motivo": style["reason"]})
    params["estilo"] = style["id"]
    params["seleccion_estilo"] = style.get("selection_mode", "inteligente")
    if fmt not in ("carrusel", "post"):
        anim = styles.select_animation(params.get("animacion"), category)
        if "animacion" not in explicit:
            decisions.append({"parametro": "animacion", "valor": anim["id"], "origen": "inferido", "motivo": anim["reason"]})
        params["animacion"] = anim["id"]
    else:
        params["animacion"] = "sin_animacion"
    if "voz" not in params:
        decide("voz", "sintetica" if fmt not in ("carrusel", "post") else "ninguna", "defecto",
               "Voz sintética genérica local por defecto." if fmt not in ("carrusel", "post") else "Formato sin narración.")
    if params.get("estilo_voz", "inteligente") == "inteligente" and params["voz"] != "ninguna":
        decide("estilo_voz", VOICE_STYLE_BY_CATEGORY.get(category, "natural"), "inferido", f"Interpretación habitual para {category}; se adapta por escena.")
    for key, value in DEFAULTS.items():
        if key not in params:
            params[key] = value
    if "plataforma" not in explicit and "plataforma" not in inferred_text:
        decisions.append({"parametro": "plataforma", "valor": "instagram", "origen": "defecto",
                          "motivo": "No se mencionó plataforma; no implica acceso a ninguna cuenta."})
    n_topic = normalize(topic_text)
    topic = {"category": category, "keywords_matched": hits, "central_question": central_question(topic_text) if topic_text else "",
             "audience": params["publico"], "has_problem": any(c in f" {n_topic} " for c in PROBLEM_CUES) or category in ("tutorial",),
             "requires_research": params["investigacion"] and category in ("ciencia", "ciencia_hipotetica", "historia", "salud", "tecnologia", "curiosidad", "cultura"),
             "sensitive": any(c in n_topic for c in SENSITIVE_CUES),
             "complexity": "alta" if category == "ciencia_hipotetica" or (isinstance(params["duracion"], int) and params["duracion"] >= 60) else ("baja" if category in ("negocio_propio", "producto") else "media")}
    extra = set()
    if params.get("marca"):
        extra.add("M23")
    if params["plataforma"] == "multiple":
        extra.add("M24")
    if params["modo"] == "analisis":
        extra |= {"M11", "M30"}
    module_mode = params["modo"] if params["modo"] != "carrusel" else "carrusel"
    active = modreg.activation(module_mode, fmt, params["voz"], params["investigacion"], extra)
    missing = [] if topic_text else ["tema"]
    return {"schema_version": "1.0", "skill_version": VERSION, "created": now_iso(), "invocation": kind,
            "params": params, "explicit": sorted(explicit), "decisions": decisions, "topic": topic,
            "style": style, "modules": active, "missing": missing, "degradations": [], "routes": [],
            "status": "configurado" if not missing else "falta_tema"}


def dialog() -> str:
    d = DEFAULTS
    return "\n".join([
        "SCME · configuración asistida (texto)",
        "",
        "Valores por defecto — modo COMPLETO:",
        f"  formato: {d['formato']} · público: {d['publico']} · objetivo: según el tema · duración: inteligente",
        f"  estilo y animación: inteligentes · voz: sintética genérica · idioma: {d['idioma']}",
        "  investigación y validación: activas · plataforma: según tu petición (no se usa ninguna cuenta)",
        "  presupuesto: 0 (nada de pago sin tu autorización) · publicación: solo con tu aprobación",
        "",
        "Falta un dato: ¿de qué tema es la pieza?",
        "Si quieres, cambia cualquier valor en la misma respuesta, por ejemplo:",
        '  tema="Cómo se forma un arcoíris" formato=carrusel estilo=acuarela voz=propia',
        "Modos: completo, investigar, estrategia, guion, imagenes, animaciones, edicion, analisis, calendario, carrusel, video.",
    ])
