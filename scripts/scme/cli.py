"""CLI de SCME: python scripts/scme.py <comando> …"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .errors import SCMEError
from .util import VERSION, load_json, save_json


def _print(data, as_json=True):
    if isinstance(data, str):
        print(data)
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2))


def _private(args):
    from .project import private_dir
    if getattr(args, "private_dir", None):
        from .project import ensure_outside_skill
        return ensure_outside_skill(args.private_dir)
    return private_dir(args.project)


def cmd_detect(a):
    from .detect import detect_all, summarize
    rep = detect_all(skip_slow=a.fast)
    if a.out:
        save_json(a.out, rep)
    _print(rep if a.json else summarize(rep))


def cmd_config(a):
    from . import radar, results
    from .base_profile import notice
    from .invocation import dialog, resolve
    cfg = resolve(a.tokens)
    for text in () if a.json else (notice(), results.notice(), radar.notice()):
        if text:
            print(text + "\n")
    if cfg["invocation"] == "vacia" or cfg["missing"]:
        print(dialog())
        if a.json:
            _print(cfg)
        return 2
    if a.project:
        from .project import init_project
        init_project(a.project, cfg)
    _print(cfg if a.json else _config_text(cfg))
    return 0


def _config_text(cfg):
    p = cfg["params"]
    lines = [f"Invocación {cfg['invocation']} · modo {p['modo']} · formato {p['formato']} · plataforma {p['plataforma']}",
             f"Tema: {p['tema']} · categoría {cfg['topic']['category']} · pregunta central: {cfg['topic']['central_question']}",
             "Decisiones:"]
    lines += [f"  - {d['parametro']} = {d['valor']} ({d['origen']}): {d['motivo']}" for d in cfg["decisions"]]
    lines.append("Módulos a cargar: " + ", ".join(cfg["modules"]))
    return "\n".join(lines)


def cmd_perfil(a):
    from . import base_profile as bp
    from .errors import ValidationFailed
    if a.action == "guardar":
        if not a.values or any("=" not in v for v in a.values):
            raise ValidationFailed("Escribe los datos como clave=valor.", action="Claves: " + ", ".join(bp.KEYS) + ".")
        _print(bp.summary(bp.save(dict(v.split("=", 1) for v in a.values), a.reason)))
    elif a.action == "tarjeta":
        _print(bp.card())
    elif a.action == "omitir":
        _print("Se conserva el perfil que ya existe." if not bp.skip().get("omitido") else "Listo: no se volverá a preguntar.")
    elif a.action == "borrar":
        _print("Perfil borrado." if bp.forget() else "No había perfil.")
    else:
        _print(bp.notice() or "El usuario prefirió no dar datos base.")
        return 0 if bp.get() else 2


def cmd_resultados(a):
    from . import results
    from .errors import ValidationFailed
    if a.action == "registrar":
        if any("=" not in v for v in a.values) or not (a.values or a.project):
            raise ValidationFailed("Escribe los datos como clave=valor.", action="Ejemplo: pieza=reel-01 plataforma=instagram corte=7d alcance=900 guardados=20")
        values = dict(v.split("=", 1) for v in a.values)
        values.update({k: v for k, v in (("cuenta", a.cuenta), ("corte", a.corte)) if v})
        _print(results.record(values, a.project))
    elif a.action == "importar":
        if len(a.values) != 1:
            raise ValidationFailed("Indica un archivo CSV.")
        _print(results.import_csv(a.values[0], a.cuenta, a.corte, a.plataforma))
    elif a.action == "borrar":
        if len(a.values) != 1:
            raise ValidationFailed("Indica el nombre de una publicación.")
        _print(f"Publicaciones borradas: {results.remove(a.values[0], a.cuenta)}")
    else:
        from .util import normalize
        posts = [p for p in results.load() if not a.cuenta or p["cuenta"] == normalize(a.cuenta)]
        _print([{"cuenta": c, "plataforma": p, **results.analyze(g, a.meta)} for (c, p), g in results.groups(posts).items()] if a.json
               else results.text(posts, a.meta))


def cmd_radar(a):
    from . import radar
    from .errors import ValidationFailed
    from .base_profile import account, essential, get
    if a.action in ("ver", "guardar") and get() is None:
        _print(essential())  # nunca se investiga con un negocio o un país supuestos
        return 2
    if a.action == "ver" and get().get("nicho") and not get().get("cuentas") and radar.is_own(a.nicho):
        _print(account())
        return 2
    if a.action == "ver":
        _print(radar.text(a.nicho))
        return 0
    if len(a.values) != 1:
        raise ValidationFailed("Indica " + ("un archivo JSON." if a.action == "guardar" else "el número de una idea."))
    if a.action == "guardar":
        rep = radar.save(load_json(a.values[0]), a.nicho)
        _print("\n".join([f"Ideas nuevas: {len(rep['nuevas'])}", *(f"  {i['id']}. {i['titulo']}" for i in rep["nuevas"]),
                          *(f"  Omitida «{r['titulo']}»: {r['motivo']}" for r in rep["repetidas"])]))
    else:
        idea = radar.mark(a.values[0], {"usar": "usada", "descartar": "descartada", "recuperar": "nueva"}[a.action])
        _print(f"{idea['id']}. {idea['titulo']}: {idea['estado']}")


def cmd_init(a):
    from .invocation import resolve
    from .project import init_project
    cfg = resolve(a.tokens) if a.tokens else None
    root = init_project(a.project, cfg)
    _print({"project": str(root), "status": (cfg or {}).get("status", "inicializado")})


def cmd_modules(a):
    from . import modules as m
    if a.rebuild:
        _print({"written": str(m.write_registry())})
    elif a.validate:
        errs = m.validate_modules()
        _print({"ok": not errs, "errors": errs})
        return 0 if not errs else 1
    elif a.activation:
        _print(m.activation(a.activation[0], a.activation[1]))
    else:
        _print([{k: x[k] for k in ("id", "name", "file", "version")} for x in m.registry()["modules"]])


def cmd_styles(a):
    from . import styles as s
    if a.markdown:
        s.write_markdown()
        _print({"written": ["styles/visual-styles.md", "styles/animations.md", "styles/voice-styles.md"]})
    elif a.validate:
        errs = s.validate_catalogs()
        _print({"ok": not errs, "errors": errs})
        return 0 if not errs else 1
    elif a.suggest:
        _print([x["id"] for x in s.suggest_styles(a.suggest)])
    elif a.id:
        _print(s.find_style(a.id) or s.find_animation(a.id) or s.find_voice(a.id) or {"error": "no encontrado"})
    else:
        _print({"visual": len(s.catalog("visual-styles")["styles"]), "animations": len(s.catalog("animations")["techniques"]),
                "voice": len(s.catalog("voice-styles")["styles"])})


def cmd_validate_plan(a):
    from .plan_validate import validate_plan
    from .review import script_fingerprint
    plan = load_json(a.plan)
    rep = validate_plan(plan, load_json(Path(a.project) / "project.json") if a.project else None)
    _print({**rep, "script_fingerprint": script_fingerprint(plan)})
    return 0 if rep["ok"] else 1


def cmd_validate_research(a):
    from .research import validate_research
    rep = validate_research(load_json(a.file))
    _print(rep)
    return 0 if rep["ok"] else 1


def cmd_route(a):
    from .detect import detect_all
    from .router import record, route
    tools = load_json(a.tools) if a.tools else detect_all()
    r = route(a.capability, tools, user_assets=a.user_assets, private=a.private, blender_scene=a.blender_scene)
    if a.project:
        record(a.project, r)
    _print(r)


def cmd_tts(a):
    from . import styles
    from .adapters import sapi_tts
    from .render import clean_text
    if a.plan:
        root = Path(a.project)
        plan = load_json(a.plan)
        project = load_json(root / "project.json", default={})
        default_style = project.get("params", {}).get("estilo_voz", "natural")
        role_map = styles.catalog("voice-styles")["role_map_example"] if a.adaptive else {}
        from .assets import Manifest
        man, results = Manifest(root), []
        for s in plan["scenes"]:
            if not clean_text(s.get("narration", "")):
                continue
            vs = styles.find_voice(s.get("voice_style") or role_map.get(s.get("role"), default_style)) or styles.find_voice("natural")
            out = root / "audio" / f"scene-{s['n']:02d}.wav"
            r = sapi_tts.synthesize(s["narration"], out, voice=a.voice, lang=project.get("params", {}).get("idioma", "es-MX"),
                                    rate=vs["sapi"]["rate"] + a.rate_offset, volume=vs["sapi"]["volume"], pitch=vs["sapi"]["pitch"])
            man.register(out, role="narration", scene=s["n"], origin="sintetico", engine="sapi_local", license="voz sintética genérica del sistema",
                         permission="sintetico", voice=r["voice"], voice_style=vs["id"])
            results.append({"scene": s["n"], "seconds": s["seconds"], "audio_seconds": r["duration"], "voice_style": vs["id"], "fits": r["duration"] <= s["seconds"] + 0.25})
        save_json(root / "audio" / "timings.json", {"scenes": results})
        _print(results)
    else:
        _print(sapi_tts.synthesize(a.text, a.out, voice=a.voice, rate=a.rate_offset))


def cmd_transcribe(a):
    from .adapters.whisper_local import transcribe
    r = transcribe(a.audio, a.model, a.language)
    if a.out:
        save_json(a.out, r)
    _print(r)


def cmd_voice_v2(a):
    import os
    from .voice_v2 import detect, produce
    from .voice_profile import VoiceStore
    try:
        if a.detect:
            _print(detect(Path(os.getenv("SCME_VOICE_HOME") or Path.home()/".scme-voice")))
            return
        if a.export:
            from .adapters.inkwave import export_bundle
            _print(export_bundle(a.project,a.export,a.out,a.approved,a.video))
            return
        result = produce(a.project,load_json(a.config) if a.config else {},VoiceStore(_private(a)))
        _print(result)
        return 0 if result["technical_ok"] else 1
    except (ValueError,KeyError,OSError,TypeError) as exc:
        raise SCMEError(str(exc),code="voice_v2") from exc


def cmd_voice(a):
    from .voice_profile import VoiceStore
    from .voice_quality import quality
    if a.action == "quality":
        _print(quality(a.arg, a.text, a.seconds))
        return
    store = VoiceStore(_private(a))
    act = a.action
    if act == "init":
        _print({"private_dir": str(store.init())})
    elif act == "consent":
        _print(store.consent(a.scope.split(","), a.yes))
    elif act == "revoke":
        _print(store.revoke())
    elif act == "disable":
        store.disable(); _print({"learning_enabled": False})
    elif act == "enable":
        store.enable(); _print({"learning_enabled": True})
    elif act == "add-sample":
        _print(store.add_sample(a.arg))
    elif act == "delete-profile":
        _print(store.erase_profile(a.yes))
    elif act == "delete-samples":
        _print(store.delete_samples(a.yes))
    elif act == "analyze":
        text = Path(a.arg).read_text(encoding="utf-8") if a.arg and Path(a.arg).is_file() else (a.arg or "")
        _print(store.analyze(text))
    elif act == "feedback":
        _print(store.feedback(a.change, a.reason, a.approved))
    elif act == "diff":
        _print(store.diff(int(a.arg.lstrip("v")), int(a.arg2.lstrip("v"))))
    elif act == "rollback":
        _print(store.rollback(int(a.arg.lstrip("v"))))
    elif act == "show":
        _print(store.profile())


def cmd_generate_images(a):
    from .images import generate_images
    scenes = [int(x) for x in a.scenes.split(",")] if a.scenes else None
    _print(generate_images(a.project, scenes, resume=not a.no_resume, engine_hint=a.engine))


def cmd_blender(a):
    from .adapters.blender import render
    spec = load_json(a.spec) if a.spec else {"scene": a.scene, "frames": a.frames, "width": a.width, "height": a.height, "engine": a.engine,
                                             "camera": a.camera, "fps": a.fps}
    _print(render(spec, a.out))


def cmd_render(a):
    from .render import render_reel
    _print(render_reel(a.project, resume=not a.no_resume, stop_after=a.stop_after, burn_subs=a.burn_subs))


def cmd_fit_audio(a):
    from .render import fit_to_audio
    _print(fit_to_audio(a.project))


def cmd_carousel(a):
    from .carousel import render_carousel
    _print(render_carousel(a.project, resume=not a.no_resume))


def cmd_sequence(a):
    from .adapters.ffmpeg import image_sequence
    _print({"out": str(image_sequence(a.pattern, a.out, a.fps))})


def cmd_asset(a):
    from .assets import Manifest
    m = Manifest(a.project)
    if a.action == "add":
        _print(m.add(a.file, a.role, a.scene, a.origin, a.license, a.permission))
    elif a.action == "verify":
        issues = m.verify()
        _print({"ok": not issues, "issues": issues})
        return 0 if not issues else 1


def cmd_rights(a):
    from .assets import Manifest
    _print(Manifest(a.project).rights())


def cmd_inkwave(a):
    from .adapters import inkwave
    plan = load_json(Path(a.project) / "plan.json")
    lang = a.language or load_json(Path(a.project) / "project.json", default={}).get("params", {}).get("idioma")
    pkg, path = inkwave.build_package(plan, a.project, style=a.style, music=a.music, production=a.production or ("ai_video" if a.autonomo else "cinematic"), output=a.output,
                                      language=lang, generate_missing=a.generate_missing, engine_policy=a.engine_policy, standalone=a.autonomo)
    errors = inkwave.validate_package(pkg, path.parent)
    result = {"package": str(path), "contract_errors": errors}
    if a.autonomo:
        result["avisos"] = inkwave.standalone_notes(pkg)
    if a.verify_import:
        result["app_import"] = inkwave.verify_import(path, path.parent)
    _print(result)
    return 0 if not errors and result.get("app_import", {}).get("ok", True) else 1


def cmd_validate_deliverables(a):
    from .validate import validate_deliverables
    rep = validate_deliverables(a.project)
    _print({k: rep[k] for k in ("ok", "errors", "warnings", "human_review")} | {"failed": [c for c in rep["checks"] if c["status"] == "error"]})
    return 0 if rep["ok"] else 1


def cmd_package_project(a):
    from .packager import package_project
    _print(package_project(a.project, a.out, include_audio=a.include_audio and not a.no_audio))


def cmd_package_skill(a):
    from .packager import package_skill
    _print(package_skill(a.out))


def cmd_approve(a):
    from .approvals import Approvals
    _print(Approvals(a.project).approve(a.piece, a.platform, a.when, a.by, a.note, file=a.file))


def cmd_publish(a):
    from .approvals import Approvals
    Approvals(a.project).publish(a.piece, a.platform)


def cmd_budget(a):
    from .budget import Budget
    b = Budget(a.project)
    if a.action == "estimate":
        _print(b.estimate(a.engine, a.units, a.unit_cost, a.scope))
    elif a.action == "authorize":
        _print(b.authorize(a.amount, a.scope, a.by))
    elif a.action == "charge":
        _print(b.charge(a.engine, a.amount, a.scope))
    else:
        _print(b.report())


def cmd_calendar(a):
    from . import content_calendar as cal
    if a.validate:
        rep = cal.validate(cal.read_csv(a.validate))
        _print(rep)
        return 0 if rep["ok"] else 1
    slots = dict(s.split("=") for s in a.slots.split(","))
    rows = cal.generate(a.start, a.days, slots, a.tz, a.platform, a.format)
    cal.write_csv(rows, a.out)
    _print({"out": a.out, **cal.validate(rows)})


def cmd_metrics(a):
    from . import metrics
    rep = metrics.report(metrics.load_csv(a.csv), a.corte)
    ignored = metrics.unrecognized_columns(a.csv)
    if ignored:
        rep["notes"].append("Columnas con corte no leídas: " + ", ".join(ignored) + ".")
    if not rep["platforms"]:
        rep["notes"].append("El CSV no tiene métricas capturadas" + (f" para {a.corte}" if a.corte else "") + ".")
    if a.out:
        save_json(a.out, rep)
        Path(a.out).with_suffix(".md").write_text(metrics.to_markdown(rep), encoding="utf-8")
    _print(metrics.to_markdown(rep))


def cmd_learn(a):
    from . import metrics
    _print(metrics.learn(load_json(a.report), _private(a)))


def cmd_brand(a):
    from .brand import BrandStore
    st = BrandStore(_private(a))
    if a.action == "create":
        _print(st.create(a.id, load_json(a.file)))
    elif a.action == "update":
        sets = dict(kv.split("=", 1) for kv in a.set)
        _print(st.update(a.id, {k: (json.loads(v) if v[:1] in "[{" else v) for k, v in sets.items()}, a.reason, a.by))
    elif a.action == "rollback":
        _print(st.rollback(a.id, int(a.version.lstrip("v"))))
    elif a.action == "show":
        _print(st.get(a.id))
    else:
        _print(st.list())


def cmd_snapshot(a):
    from .versioning import snapshot
    _print(snapshot(a.project, a.file, a.reason))


def cmd_versions(a):
    from .versioning import versions
    _print(versions(a.project, a.file))


def cmd_rollback(a):
    from .versioning import rollback
    _print(rollback(a.project, a.file, int(a.version.lstrip("v"))))


def cmd_version(a):
    from .versioning import plan_update, skill_versions
    _print(plan_update(a.check_update) if a.check_update else skill_versions())


def cmd_status(a):
    from .status import status, to_markdown
    st = status(a.project)
    _print(st if a.json else to_markdown(st))


def cmd_prompts(a):
    from .prompts import build
    out = build(load_json(Path(a.project) / "brief.json"), load_json(Path(a.project) / "plan.json"), a.engine)
    save_json(Path(a.project) / "prompts.json", out)
    _print(out)


def cmd_consistency(a):
    from .consistency import check
    rep = check(load_json(Path(a.project) / "brief.json"), load_json(Path(a.project) / "plan.json"))
    _print(rep)
    return 0 if rep["ok"] else 1


def cmd_caption(a):
    from .social_text import check_caption
    rep = check_caption(a.text, a.platform, a.format)
    _print(rep)
    return 0 if rep["ok"] else 1


def cmd_spec(a):
    from .platforms import spec
    _print(spec(a.platform, a.format))


def cmd_traceability(a):
    from . import traceability as t
    t.write()
    missing = t.missing_paths()
    _print({"written": "references/traceability.md", "rows": len(t.rows()), "missing_paths": missing})
    return 0 if not missing else 1


def cmd_review_visual(a):
    from .review import prepare
    todo = prepare(a.project)
    _print({"todo": "review/visual-review.todo.json", "items": len(todo["items"]),
            "next": "El revisor visual escribe review/visual-review.json; luego `scme.py review-check`."})


def cmd_review_check(a):
    from .review import validate_review, validate_script_review
    rep = (validate_script_review if a.kind == "guion" else validate_review)(a.project)
    _print(rep)
    return 0 if rep["ok"] else 1


def cmd_checkpoint(a):
    from .checkpoint import Checkpoint
    _print(Checkpoint(a.project).summary())


def build_parser():
    p = argparse.ArgumentParser(prog="scme", description=f"Social Creative Media Engine {VERSION}")
    p.add_argument("--version", action="version", version=VERSION)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_):
        sp = sub.add_parser(name, help=help_)
        sp.set_defaults(fn=fn)
        return sp

    s = add("detect", cmd_detect, "Detectar herramientas (T01)"); s.add_argument("--json", action="store_true"); s.add_argument("--out"); s.add_argument("--fast", action="store_true")
    s = add("config", cmd_config, "Resolver la invocación"); s.add_argument("tokens", nargs="*"); s.add_argument("--project"); s.add_argument("--json", action="store_true")
    s = add("perfil", cmd_perfil, "Datos base del usuario (se preguntan una vez)")
    s.add_argument("action", nargs="?", default="ver", choices=["ver", "guardar", "omitir", "borrar", "tarjeta"]); s.add_argument("values", nargs="*"); s.add_argument("--reason", default="")
    s = add("resultados", cmd_resultados, "Memoria de resultados: qué publicaciones funcionan")
    s.add_argument("action", nargs="?", default="ver", choices=["ver", "registrar", "importar", "borrar"]); s.add_argument("values", nargs="*")
    s.add_argument("--project"); s.add_argument("--cuenta"); s.add_argument("--plataforma"); s.add_argument("--corte", choices=["24h", "7d", "total"]); s.add_argument("--meta"); s.add_argument("--json", action="store_true")
    s = add("radar", cmd_radar, "Radar de nicho: ideas nuevas con evidencia, sin repetir")
    s.add_argument("action", nargs="?", default="ver", choices=["ver", "guardar", "usar", "descartar", "recuperar"]); s.add_argument("values", nargs="*"); s.add_argument("--nicho")
    s = add("init", cmd_init, "Crear proyecto"); s.add_argument("project"); s.add_argument("tokens", nargs="*")
    s = add("modules", cmd_modules, "Registro de módulos"); s.add_argument("--rebuild", action="store_true"); s.add_argument("--validate", action="store_true"); s.add_argument("--activation", nargs=2)
    s = add("styles", cmd_styles, "Catálogos"); s.add_argument("--markdown", action="store_true"); s.add_argument("--validate", action="store_true"); s.add_argument("--suggest"); s.add_argument("--id")
    s = add("validate-plan", cmd_validate_plan, "Validar guion"); s.add_argument("plan"); s.add_argument("--project")
    s = add("validate-research", cmd_validate_research, "Validar investigación"); s.add_argument("file")
    s = add("route", cmd_route, "Elegir motor (M27)"); s.add_argument("capability"); s.add_argument("--project"); s.add_argument("--tools"); s.add_argument("--user-assets", action="store_true"); s.add_argument("--private", action="store_true")
    s.add_argument("--blender-scene", help="escena de Blender aplicable al contenido (voxel_build, orbit_object, exploded_view, planet_system); sin ella Blender no cuenta como fallback de video")
    s = add("voice-v2", cmd_voice_v2, "Voz local por escena y mezcla privada")
    s.add_argument("project", nargs="?", default=".")
    s.add_argument("--config")
    s.add_argument("--private-dir")
    s.add_argument("--detect", action="store_true")
    s.add_argument("--video", help="MP4 local para sustituir su audio por la mezcla")
    s.add_argument("--export", metavar="RUN")
    s.add_argument("--out")
    s.add_argument("--approved", action="store_true")
    s = add("tts", cmd_tts, "Voz sintética local"); s.add_argument("--text"); s.add_argument("--out"); s.add_argument("--plan"); s.add_argument("--project"); s.add_argument("--voice"); s.add_argument("--rate-offset", type=int, default=0); s.add_argument("--adaptive", action="store_true")
    s = add("transcribe", cmd_transcribe, "Transcripción local"); s.add_argument("audio"); s.add_argument("--model", default="small"); s.add_argument("--language", default="es"); s.add_argument("--out")
    s = add("voice", cmd_voice, "Perfil de voz y muestras"); s.add_argument("action", choices=["init", "consent", "revoke", "disable", "enable", "add-sample", "delete-samples", "delete-profile", "analyze", "feedback", "diff", "rollback", "show", "quality"])
    s.add_argument("arg", nargs="?"); s.add_argument("arg2", nargs="?"); s.add_argument("--project", default="."); s.add_argument("--private-dir"); s.add_argument("--scope", default="escritura")
    s.add_argument("--yes", action="store_true"); s.add_argument("--change"); s.add_argument("--reason", default=""); s.add_argument("--approved", action="store_true"); s.add_argument("--text"); s.add_argument("--seconds", type=float)
    s = add("generate-images", cmd_generate_images, "Imágenes por escena (M06)"); s.add_argument("project"); s.add_argument("--scenes"); s.add_argument("--no-resume", action="store_true"); s.add_argument("--engine")
    s = add("blender", cmd_blender, "Render 3D"); s.add_argument("--spec"); s.add_argument("--scene", default="orbit_object"); s.add_argument("--out", required=True); s.add_argument("--frames", type=int, default=48)
    s.add_argument("--width", type=int, default=540); s.add_argument("--height", type=int, default=960); s.add_argument("--engine", default="workbench"); s.add_argument("--camera", default="orbit"); s.add_argument("--fps", type=int, default=24)
    s = add("render-reel", cmd_render, "Montaje del Reel (M07)"); s.add_argument("project"); s.add_argument("--no-resume", action="store_true"); s.add_argument("--stop-after", type=int); s.add_argument("--burn-subs", action="store_true")
    s = add("fit-audio", cmd_fit_audio, "Ajustar escenas a la narración medida (M04)"); s.add_argument("project")
    s = add("carousel", cmd_carousel, "Carrusel PNG"); s.add_argument("project"); s.add_argument("--no-resume", action="store_true")
    s = add("sequence", cmd_sequence, "Secuencia de imágenes a MP4"); s.add_argument("pattern"); s.add_argument("out"); s.add_argument("--fps", type=int, default=8)
    s = add("asset", cmd_asset, "Inventario (M26)"); s.add_argument("action", choices=["add", "verify"]); s.add_argument("project"); s.add_argument("file", nargs="?")
    s.add_argument("--role", default="scene_visual"); s.add_argument("--scene", type=int); s.add_argument("--origin", default="usuario"); s.add_argument("--license"); s.add_argument("--permission")
    s = add("rights", cmd_rights, "Derechos (M29)"); s.add_argument("project")
    s = add("inkwave", cmd_inkwave, "Paquete inkwave-1"); s.add_argument("project"); s.add_argument("--style", default="tech", choices=["brand", "warm", "tech"]); s.add_argument("--music", action="store_true"); s.add_argument("--verify-import", action="store_true")
    s.add_argument("--production", help="cinematic por defecto; ai_video con --autonomo", choices=["cinematic", "explainer", "cartoon", "ai_video", "product", "animation3d", "classic"]); s.add_argument("--output", default="vertical", choices=["vertical", "portrait", "square", "landscape"])
    s.add_argument("--language", help="es-MX o en-US; por defecto el idioma del proyecto"); s.add_argument("--generate-missing", choices=["flux"], help="que InkWave genere las escenas de kind «generada» sin archivo")
    s.add_argument("--autonomo", action="store_true", help="JSON que InkWave genera por completo: no pide imágenes, videos ni modelos")
    s.add_argument("--engine-policy", choices=["manual", "hybrid"], help="hybrid: InkWave elige el motor de cada escena sin visual propio y guarda el motivo")
    s = add("validate-deliverables", cmd_validate_deliverables, "Validar entregables (T10)"); s.add_argument("project")
    s = add("package-project", cmd_package_project, "ZIP del proyecto"); s.add_argument("project"); s.add_argument("--out"); s.add_argument("--no-audio", action="store_true"); s.add_argument("--include-audio", action="store_true", help="Incluir audio tras verificar permisos y privacidad")
    s = add("package-skill", cmd_package_skill, "ZIP distribuible de la skill"); s.add_argument("--out", required=True)
    s = add("approve", cmd_approve, "Registrar aprobación del usuario"); s.add_argument("project"); s.add_argument("--piece", required=True); s.add_argument("--platform", required=True); s.add_argument("--when", required=True); s.add_argument("--by", required=True); s.add_argument("--note", default="")
    s.add_argument("--file", required=True, help="entregable que el usuario revisó; la aprobación se liga a su hash")
    s = add("publish", cmd_publish, "Publicar (bloqueado en v1)"); s.add_argument("project"); s.add_argument("--piece", required=True); s.add_argument("--platform", required=True)
    s = add("budget", cmd_budget, "Presupuesto (M28)"); s.add_argument("project"); s.add_argument("action", choices=["estimate", "authorize", "charge", "report"]); s.add_argument("--engine")
    s.add_argument("--units", type=float, default=1); s.add_argument("--unit-cost", type=float); s.add_argument("--amount", type=float); s.add_argument("--scope", default=""); s.add_argument("--by")
    s = add("calendar", cmd_calendar, "Calendario experimental"); s.add_argument("--start"); s.add_argument("--days", type=int, default=30); s.add_argument("--slots", default="A=13:00,B=19:30")
    s.add_argument("--tz", default="America/Mexico_City"); s.add_argument("--platform", default="Instagram"); s.add_argument("--format", default="Reel"); s.add_argument("--out"); s.add_argument("--validate")
    s = add("metrics", cmd_metrics, "Informe de métricas"); s.add_argument("csv"); s.add_argument("--corte", choices=["24h", "7d"]); s.add_argument("--out")
    s = add("learn", cmd_learn, "Proponer aprendizajes"); s.add_argument("report"); s.add_argument("--project", default="."); s.add_argument("--private-dir")
    s = add("brand", cmd_brand, "Perfiles de marca"); s.add_argument("action", choices=["create", "update", "rollback", "show", "list"]); s.add_argument("id", nargs="?")
    s.add_argument("--file"); s.add_argument("--set", nargs="*", default=[]); s.add_argument("--reason", default=""); s.add_argument("--by", default="usuario"); s.add_argument("--version"); s.add_argument("--project", default="."); s.add_argument("--private-dir")
    s = add("snapshot", cmd_snapshot, "Guardar versión"); s.add_argument("project"); s.add_argument("file"); s.add_argument("--reason", default="")
    s = add("versions", cmd_versions, "Listar versiones"); s.add_argument("project"); s.add_argument("file")
    s = add("rollback", cmd_rollback, "Restaurar versión"); s.add_argument("project"); s.add_argument("file"); s.add_argument("version")
    s = add("version", cmd_version, "Versiones de skill y módulos"); s.add_argument("--check-update")
    s = add("status", cmd_status, "Bloque de estado"); s.add_argument("project"); s.add_argument("--json", action="store_true")
    s = add("prompts", cmd_prompts, "Prompts por modelo"); s.add_argument("project"); s.add_argument("--engine", default="flux")
    s = add("check-consistency", cmd_consistency, "Consistencia visual"); s.add_argument("project")
    s = add("check-caption", cmd_caption, "Revisar descripción"); s.add_argument("text"); s.add_argument("--platform", default="instagram"); s.add_argument("--format", default="reel")
    s = add("spec", cmd_spec, "Especificación por plataforma"); s.add_argument("platform"); s.add_argument("format")
    s = add("checkpoint", cmd_checkpoint, "Resumen de checkpoints"); s.add_argument("project")
    s = add("review-visual", cmd_review_visual, "Preparar revisión visual (imágenes y fotogramas)"); s.add_argument("project")
    s = add("review-check", cmd_review_check, "Validar el dictamen del revisor visual o de guion"); s.add_argument("project"); s.add_argument("--kind", choices=["visual", "guion"], default="visual")
    add("traceability", cmd_traceability, "Regenerar la matriz de trazabilidad")
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    try:
        code = args.fn(args)
        return code or 0
    except SCMEError as exc:
        print(json.dumps({"error": exc.as_dict()}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 3
