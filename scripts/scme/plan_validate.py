"""Validador de guiones: M03, M13–M19, M34, M38 y reglas R01–R05, R08."""
from __future__ import annotations

import re

from . import styles
from .util import normalize, word_count

HOOK_TYPES = {"curiosidad", "contraste", "problema_solucion", "descubrimiento", "beneficio", "intriga", "resultado_anticipado",
              "contradiccion", "sorpresa", "accion_a_punto", "pregunta_concreta", "comparacion"}
ROLES = {"gancho", "contexto", "problema", "pregunta", "causa", "causas", "consecuencia", "desarrollo", "solucion", "resolucion",
         "respuesta", "evidencia", "demostracion", "conclusion", "cta", "proceso", "revelacion", "opcion_a", "opcion_b", "criterio",
         "punto", "paso", "verificacion", "resultado", "giro", "portada", "idea"}
VISUAL_KINDS = {"foto_real", "clip_real", "generada", "compuesta", "render_3d", "diagrama", "texto"}
ILLUSTRATIVE = {"generada", "compuesta", "render_3d", "diagrama"}
CLAIM_STATUS = {"hecho", "estimacion", "hipotesis", "recreacion", "desconocido", "pendiente_de_verificar"}
VFX = {"particulas", "niebla", "brillo", "desenfoque_profundidad", "destello", "polvo", "chispas", "transicion", "resaltado", "viñeta", "vineta"}
BANNED = ["no vas a creer", "no te vas a creer", "nadie te dice", "quedate hasta el final", "espera a ver esto", "esto te va a volar la cabeza",
          "100% garantizado", "garantizado", "se hara viral", "te hara viral", "ultima oportunidad", "solo hoy", "corre antes de que",
          "los doctores odian", "secreto que nadie"]
CAROUSEL_DEFAULT = 7


def _banned_in(text: str) -> list[str]:
    n = normalize(text or "")
    return [b for b in BANNED if b in n]


def _content_words(text: str) -> set[str]:
    stop = {"de", "la", "el", "en", "y", "a", "que", "los", "las", "un", "una", "por", "con", "para", "se", "es", "lo", "del", "al",
            "como", "mas", "su", "tu", "mi", "este", "esta", "eso", "esto", "hay", "sobre", "porque", "por que", "cual", "cuando"}
    return {w for w in re.findall(r"[a-z0-9ñ]{4,}", normalize(text)) if w not in stop}


def validate_plan(plan: dict, project: dict | None = None) -> dict:
    errors, warnings = [], []
    E, W = errors.append, warnings.append
    fmt = plan.get("format", "reel")
    if fmt in ("carrusel", "post"):
        return _validate_carousel(plan, project, errors, warnings)
    scenes = plan.get("scenes") or []
    if not scenes:
        E("El plan no tiene escenas.")
        return _report(False, errors, warnings, {})
    duration = plan.get("duration")
    total = sum(s.get("seconds", 0) for s in scenes if isinstance(s.get("seconds"), int))
    if type(duration) is not int:
        E("duration debe ser un entero en segundos.")
    elif total != duration:
        E(f"La suma de segundos de escena ({total}) no coincide con duration ({duration}).")
    n_scenes = len(scenes)
    words_total, max_wps = 0, 0.0
    for i, s in enumerate(scenes, 1):
        tag = f"Escena {i}"
        sec = s.get("seconds")
        if type(sec) is not int:
            E(f"{tag}: seconds debe ser entero.")
            continue
        if sec < 4 or sec > 40:
            E(f"{tag}: {sec} s fuera de 4–40 s.")
        elif sec > 30 and not s.get("long_scene_reason"):
            E(f"{tag}: {sec} s > 30 requiere long_scene_reason.")
        role = normalize(s.get("role", "")).replace(" ", "_")
        if role.rstrip("_0123456789") not in ROLES:
            E(f"{tag}: rol desconocido «{s.get('role')}».")
        words = word_count(s.get("narration", ""))
        words_total += words
        wps = words / sec if sec else 0
        max_wps = max(max_wps, wps)
        if wps > 3:
            E(f"{tag}: {words} palabras en {sec} s ({wps:.1f}/s) no se pueden decir con claridad; amplía la escena o acorta.")
        elif wps > 2.5:
            W(f"{tag}: ritmo alto ({wps:.1f} palabras/s); valida con el audio real.")
        for field in ("narration", "on_screen_text"):
            for b in _banned_in(s.get(field, "")):
                E(f"{tag}: frase prohibida «{b}» en {field}.")
        visual = s.get("visual") or {}
        if not visual.get("description"):
            E(f"{tag}: falta visual.description (M17).")
        kind = visual.get("kind")
        if kind not in VISUAL_KINDS:
            E(f"{tag}: visual.kind «{kind}» inválido ({', '.join(sorted(VISUAL_KINDS))}).")
        elif kind in ILLUSTRATIVE and not (s.get("label") or plan.get("illustration_notice")):
            E(f"{tag}: recurso {kind} sin etiqueta de recreación/ilustración (label) ni illustration_notice en el plan.")
        motion = s.get("motion") or {}
        tech = styles.find_animation(motion.get("technique", ""))
        if not tech:
            E(f"{tag}: motion.technique «{motion.get('technique')}» no está en el catálogo de animaciones.")
        else:
            if motion.get("kind") and motion["kind"] != tech["kind"]:
                E(f"{tag}: motion.kind «{motion['kind']}» contradice el catálogo ({tech['id']} es {tech['kind']}); un zoom no es animación real.")
            if tech["status_v1"] in ("contrato", "bloqueado"):
                W(f"{tag}: «{tech['label']}» está en estado {tech['status_v1']} en v1; se aplicará fallback declarado.")
        if not motion.get("purpose"):
            E(f"{tag}: motion.purpose vacío; el movimiento necesita una función (R08).")
        if not s.get("reveal"):
            E(f"{tag}: falta reveal (qué información nueva entrega, M16).")
        loop = s.get("open_loop")
        if loop:
            closes = loop.get("closes_at")
            if type(closes) is not int or not i < closes <= n_scenes:
                E(f"{tag}: open_loop debe cerrarse en una escena posterior (closes_at).")
        for fx in s.get("vfx") or []:
            if normalize(fx.get("effect", "")) not in VFX:
                E(f"{tag}: efecto «{fx.get('effect')}» fuera del vocabulario M38.")
            if not fx.get("justification"):
                E(f"{tag}: efecto {fx.get('effect')} sin justification (M38).")
    # Gancho (M13)
    hooks = plan.get("hooks") or []
    if len(hooks) < 3:
        E(f"Se requieren al menos 3 ganchos; hay {len(hooks)} (M13).")
    types = [h.get("type") for h in hooks]
    bad = [t for t in types if t not in HOOK_TYPES]
    if bad:
        E(f"Tipos de gancho inválidos: {bad}.")
    if len(set(types)) < 2 and hooks:
        E("Los ganchos deben ser de al menos dos tipos distintos.")
    for h in hooks:
        for b in _banned_in(h.get("line", "") + " " + h.get("on_screen_text", "")):
            E(f"Gancho con frase prohibida «{b}» (clickbait).")
        if not h.get("visual"):
            E("Cada gancho necesita `visual` (qué se ve en el primer cuadro).")
    chosen = plan.get("chosen_hook")
    if type(chosen) is not int or not 0 <= chosen < len(hooks):
        E("chosen_hook debe ser el índice de uno de los ganchos.")
    elif not plan.get("chosen_hook_reason"):
        E("Falta chosen_hook_reason (justificación del gancho elegido).")
    else:
        topic_words = _content_words(plan.get("title", "") + " " + plan.get("topic", "") + " " + plan.get("promise", ""))
        if topic_words and not (_content_words(hooks[chosen].get("line", "") + " " + hooks[chosen].get("on_screen_text", "") + " " + hooks[chosen].get("visual", "")) & topic_words):
            W("El gancho elegido no comparte términos con el título/tema/promesa; revisa que sea específico del tema.")
    if normalize(scenes[0].get("role", "")) != "gancho":
        E("La escena 1 debe ser el gancho.")
    first_phrase = re.split(r"[/.?!]", scenes[0].get("narration", "") or "x")[0]
    if word_count(first_phrase) > 9:
        W("La primera frase del gancho supera ~9 palabras; cuesta entenderla en 2–3 s.")
    # Estructura y CTA (M14, M18)
    last_role = normalize(scenes[-1].get("role", ""))
    cta = plan.get("cta") or {}
    if last_role not in ("cta", "conclusion"):
        E("La última escena debe ser cta o conclusion.")
    if cta.get("none_reason"):
        pass
    else:
        if not cta.get("text"):
            E("Falta cta.text (M18).")
        objective = plan.get("objective") or (project or {}).get("params", {}).get("objetivo")
        if objective and cta.get("goal") and cta["goal"] != objective:
            E(f"El CTA persigue «{cta.get('goal')}» pero el objetivo es «{objective}».")
        for b in _banned_in(cta.get("text", "")):
            E(f"CTA con frase prohibida «{b}».")
    # Promesa y resolución (M15, M19)
    narrative = {"promise": plan.get("promise"), "fulfilled_at": None, "issues": []}
    if not plan.get("promise"):
        E("Falta promise (la promesa del gancho, M19).")
    res = plan.get("resolution") or {}
    rs = res.get("scene")
    if type(rs) is not int or not 1 < rs <= n_scenes:
        E("resolution.scene debe apuntar a una escena posterior al gancho.")
    else:
        sc = scenes[rs - 1]
        if not (sc.get("narration") or sc.get("on_screen_text")):
            E(f"La escena de resolución ({rs}) no tiene narración ni texto.")
        narrative["fulfilled_at"] = rs
        if last_role == "cta" and rs == n_scenes and n_scenes > 2:
            W("La promesa se resuelve en la escena del CTA; considera resolver antes del cierre.")
    problem, answer = plan.get("problem"), plan.get("answer")
    if not problem and not answer:
        E("Define problem (si el tema tiene problema) o answer (pregunta central), M15.")
    if problem:
        if not problem.get("causes"):
            E("problem.causes vacío.")
        if not problem.get("solution"):
            E("problem.solution vacío.")
        ds = problem.get("demonstration_scene")
        if type(ds) is not int or not 1 < ds <= n_scenes:
            E("problem.demonstration_scene fuera de rango.")
    if answer:
        a_scene = answer.get("scene")
        if type(a_scene) is not int or not 1 < a_scene <= n_scenes:
            E("answer.scene debe ser posterior al gancho.")
        if not answer.get("answer"):
            E("answer.answer vacío.")
    # Hechos y fuentes (R01, R02)
    _check_claims(plan, E)
    forecast = plan.get("retention_forecast")
    if forecast is None:
        W("Sin retention_forecast; si se incluye, debe ser type: hipotesis.")
    elif forecast.get("type") != "hipotesis":
        E("retention_forecast.type debe ser «hipotesis»: la retención prevista no es un dato medido (R05).")
    if not plan.get("caption"):
        W("Sin caption (descripción de publicación).")
    if not plan.get("cover"):
        W("Sin cover (portada).")
    stats = {"scenes": n_scenes, "duration": duration, "sum_seconds": total, "words": words_total,
             "estimated_narration_seconds": round(words_total / 2, 1), "max_words_per_second": round(max_wps, 2)}
    return _report(not errors, errors, warnings, stats, narrative)


def _check_claims(plan, E):
    sources = {s.get("id"): s for s in plan.get("sources") or []}
    for sid, s in sources.items():
        if not (s.get("url") or s.get("document")):
            E(f"Fuente {sid}: falta url o document.")
        if not s.get("date_accessed"):
            E(f"Fuente {sid}: falta date_accessed.")
    for c in plan.get("claims") or []:
        status = c.get("status")
        if status not in CLAIM_STATUS:
            E(f"Afirmación «{c.get('text', '')[:40]}»: status inválido {status}.")
        if status == "hecho":
            ids = c.get("source_ids") or []
            if not ids:
                E(f"Afirmación de hecho sin fuente: «{c.get('text', '')[:60]}» (R01).")
            for i in ids:
                if i not in sources:
                    E(f"Afirmación cita la fuente inexistente {i}.")


def _validate_carousel(plan, project, errors, warnings):
    E, W = errors.append, warnings.append
    slides = plan.get("slides") or []
    expected = (project or {}).get("params", {}).get("diapositivas") or plan.get("slide_count") or CAROUSEL_DEFAULT
    if len(slides) != expected:
        E(f"El carrusel tiene {len(slides)} láminas; se esperaban {expected}.")
    if slides:
        if normalize(slides[0].get("role", "")) != "portada":
            E("La lámina 1 debe ser la portada.")
        if normalize(slides[-1].get("role", "")) not in ("cta", "conclusion"):
            E("La última lámina debe ser conclusión o CTA.")
    for i, s in enumerate(slides, 1):
        if not s.get("title"):
            E(f"Lámina {i}: falta title (una idea por lámina).")
        if len(s.get("title", "")) > 70:
            W(f"Lámina {i}: título largo ({len(s['title'])} caracteres).")
        if len(s.get("body", "")) > 220:
            E(f"Lámina {i}: body supera 220 caracteres; una idea por lámina.")
        for b in _banned_in(s.get("title", "") + " " + s.get("body", "")):
            E(f"Lámina {i}: frase prohibida «{b}».")
    hooks = plan.get("hooks") or []
    if len(hooks) < 3:
        E(f"Se requieren al menos 3 ganchos para la portada; hay {len(hooks)}.")
    if type(plan.get("chosen_hook")) is not int or not plan.get("chosen_hook_reason"):
        E("Falta chosen_hook y su justificación.")
    if not plan.get("promise"):
        E("Falta promise.")
    _check_claims(plan, E)
    return _report(not errors, errors, warnings, {"slides": len(slides), "expected": expected})


def _report(ok, errors, warnings, stats, narrative=None):
    return {"ok": ok, "errors": errors, "warnings": warnings, "stats": stats, "narrative": narrative or {}}
