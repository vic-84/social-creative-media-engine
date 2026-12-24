"""Adaptador opcional InkWave Reel Studio, formato exacto `inkwave-1`.

SCME no depende de InkWave: este módulo solo exporta un paquete y, si la app está instalada,
verifica la importación llamando a su propio validador en solo lectura (sin escribir bytecode).
Contrato leído de src/inkwave_studio/creator/prompt_import.py (ver adapters/inkwave.md).
"""
from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path

from ..detect import find_inkwave_dir, inkwave_python
from ..errors import ToolUnavailable, ValidationFailed
from ..util import load_json, run, save_json, word_count

STYLES = ("brand", "warm", "tech")  # estilos del adaptador, no del catálogo artístico
MOTIONS_MASTER = ("zoom_in", "zoom_out", "still")
MOTIONS_APP = MOTIONS_MASTER + ("pan_left", "pan_right")
PRODUCTIONS = ("cinematic", "explainer", "cartoon", "ai_video", "product", "carousel", "animation3d", "classic")
OUTPUTS = ("vertical", "portrait", "square", "landscape")
EXTENSIONS = (".jpg", ".jpeg", ".png", ".mp4")
LANGUAGES = ("es-MX", "en-US")
DIAGRAMS = {"steps": 3, "compare": 2, "focus": 3}  # etiquetas que pide cada diagrama animado
LIBRARY = ("card", "presenter", "kitchen", "ingredients", "blender", "serve", "stomach", "intestine", "colon", "microbiota", "water", "calendar",
           "3d_planet", "3d_cartoon")
# Motores sin archivo (P5): 2D programada con bloque scene2d versionado, 3D programada con Blender y «auto»,
# que deja a InkWave elegir el motor por escena y guardar el motivo (no lo decide SCME).
ENGINES = ("procedural_2d", "3d_scene")
VISUALS = ("file", "ai_video", "3d_product", *DIAGRAMS, *LIBRARY, *ENGINES, "auto")
DEFAULT_VISUALS = {"explainer": "steps", "cartoon": "3d_cartoon", "product": "3d_product", "animation3d": "3d_scene"}
POLICIES = ("manual", "hybrid")
SCENE2D_VERSION = 1  # versión del bloque scene2d que conoce este adaptador (docs/CONTRATO-SCENE2D-V1.md de la app)
NO_IMAGE_2D = ("image", "image_generation", "image_seed", "reference_scene", "animation_prompt")
GENERATED = ("flux", "continuity")
CHOICES = {"language": LANGUAGES, "visual": VISUALS, "image_generation": GENERATED, "animation_quality": ("fast", "detail"),
           "scene3d_quality": ("fast", "detail"),
           "animation_interpolation": ("off", "rife"), "animation_upscale": ("off", "photo", "cartoon"),
           "narration_voice": ("dora", "alex", "santa", "bruno", "leo", "lucia", "cdmx", "serena", "aiden"), "narration_style": ("natural", "warm", "dynamic"),
           "caption_style": ("default", "contrast", "yellow", "box", "light_box", "hidden"), "caption_size": ("small", "normal", "large", "xlarge")}
FREE = ("animation_prompt", "image_seed", "reference_scene", "labels", "scene2d", "scene3d", "scene3d_voice")  # validados aparte
BAD_NAME = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def _clean_narration(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", text or "").replace("/", " ")).strip()


def language_code(value) -> str | None:
    """Idioma del proyecto → código de la app; un idioma que InkWave no admite es un error, no se cambia en silencio."""
    if not value:
        return None
    base = str(value).replace("_", "-").split("-")[0].lower()
    code = {"es": "es-MX", "en": "en-US"}.get(base)
    if not code:
        raise ValidationFailed(f"InkWave no admite el idioma «{value}».", action="Usa es-MX o en-US, o produce la pieza con otro motor.")
    return code


def _motion(scene: dict) -> str:
    m = scene.get("motion") or {}
    param = (m.get("params") or {}).get("motion") or m.get("ffmpeg")
    if m.get("technique") == "sin_animacion":
        return "still"
    if param in MOTIONS_APP:
        return param
    return "still" if (scene.get("visual") or {}).get("kind") in ("clip_real", "render_3d") else "zoom_in"


def _standalone(plan: dict) -> dict:
    """Copia del plan en la que cada escena la genera InkWave. Una foto o clip real y un diagrama nunca se cambian por una imagen inventada."""
    scenes, blocked = [], []
    for s in plan["scenes"]:
        visual, extra = s.get("visual") or {}, dict(s.get("inkwave") or {})
        own, mode, kind = extra.get("visual"), extra.get("image_generation"), visual.get("kind")
        parts = ((extra.get("scene3d") or {}).get("objects") or []) if isinstance(extra.get("scene3d"), dict) else []
        if any(isinstance(o, dict) and o.get("kind") == "model" for o in parts):
            blocked.append(f"{s['n']} (modelo 3D de la biblioteca)")
        elif own in (*DIAGRAMS, *LIBRARY, *ENGINES) or mode in GENERATED:
            pass
        elif own == "auto" or kind in ("foto_real", "clip_real", "diagrama", "texto"):
            blocked.append(f"{s['n']} ({'visual auto' if own == 'auto' else kind})")
        else:
            extra["image_generation"] = "flux"
            if own == "3d_product":
                extra["visual"] = "ai_video"
        if extra.get("image_generation") in GENERATED and extra.get("visual") in (None, "ai_video"):
            extra["visual"] = "ai_video"
            move = (s.get("motion") or {}).get("prompt")
            if move:
                extra.setdefault("animation_prompt", move)
        scenes.append({**s, "inkwave": extra})
    if blocked:
        raise ValidationFailed("InkWave no puede generar sola las escenas: " + ", ".join(blocked) + ".",
                               action="Foto o clip real: usa el JSON con archivos (sin --autonomo) o cambia la escena. Diagrama: scenes[].inkwave visual steps, "
                                      "compare o focus con labels. Texto: visual card.")
    return {**plan, "scenes": scenes}


def standalone_notes(pkg: dict) -> list[str]:
    """Lo que el contrato acepta pero suele dar un video flojo."""
    made = [(i, s) for i, s in enumerate(pkg["scenes"], 1) if s.get("image_generation") in GENERATED]
    notes = []
    still = [str(i) for i, s in made if s.get("visual") == "ai_video" and not s.get("animation_prompt")]
    if still:
        notes.append(f"Escenas {', '.join(still)}: falta motion.prompt; InkWave no sabrá qué debe moverse.")
    if len(made) > 1 and not any(s["image_generation"] == "continuity" for _, s in made):
        notes.append("Ninguna escena usa continuity: si un personaje u objeto se repite, saldrá distinto en cada una.")
    return notes


def build_package(plan: dict, project_dir, style: str = "tech", music: bool = False, production: str = "cinematic",
                  output: str = "vertical", motions=MOTIONS_MASTER, language: str | None = None, generate_missing: str | None = None,
                  engine_policy: str | None = None, standalone: bool = False) -> tuple[dict, Path]:
    """Crea <proyecto>/inkwave/ con el JSON y copias de los recursos con nombre sin ruta.

    `scenes[].inkwave` (opcional) lleva los campos propios de la app (visual, image_generation, animation_*, labels, voz, subtítulos…).
    `generate_missing="flux"` pide a InkWave generar solo las escenas de kind «generada» sin archivo: nunca sustituye fotos o clips reales
    ni diagramas (M06).
    `standalone=True` hace un JSON que InkWave genera completo, sin pedir archivos; si una escena los necesita, se detiene y lo dice.
    """
    if standalone:
        plan = _standalone(plan)
    lang = language_code(language)
    project_dir = Path(project_dir)
    manifest = load_json(project_dir / "manifest.json", default={"assets": []})
    by_scene = {}
    for a in manifest["assets"]:
        if a.get("scene") and a.get("role") in ("scene_visual", "render") and Path(a["path"]).suffix.lower() in EXTENSIONS:
            by_scene[a["scene"]] = a
    folder = project_dir / "inkwave"
    folder.mkdir(exist_ok=True)
    scenes = []
    for s in plan["scenes"]:
        asset = None if standalone else by_scene.get(s["n"])
        visual, extra = s.get("visual") or {}, dict(s.get("inkwave") or {})
        unknown = sorted(set(extra) - set(CHOICES) - set(FREE))
        if unknown:
            raise ValidationFailed(f"Escena {s['n']}: campos inkwave desconocidos: {', '.join(unknown)}.", action="Revisa adapters/inkwave.md.")
        own = extra.get("visual")  # visual propio de la app: no usa archivo
        if (not asset and own in (None, "file", "ai_video") and "image_generation" not in extra and generate_missing == "flux"
                and visual.get("kind") == "generada"):
            extra["image_generation"] = "flux"
        if extra.get("image_generation") in GENERATED and production != "ai_video":
            extra.setdefault("visual", "file")  # en explainer/cartoon/product la app pondría un visual sin imagen
        uses_file = extra.get("image_generation") not in GENERATED and own in (None, "file", "ai_video", "3d_product", "auto")
        image = ""
        if asset and uses_file:
            src = project_dir / asset["path"]
            image = f"{s['n']:02d}-{(s.get('role') or 'escena')}{src.suffix.lower()}"
            shutil.copy2(src, folder / image)
        motion = _motion(s)
        if motion not in motions:
            motion = "zoom_in" if motion.startswith("pan") else "still"
        if own == "procedural_2d":
            motion = "still"  # la cámara va en scene2d.camera; el montaje no añade otro movimiento
        if standalone and extra.get("visual") == "ai_video":
            motion = "still"  # el movimiento lo genera la IA; un zoom encima lo duplica
        scenes.append({"title": (s.get("title") or s.get("on_screen_text") or s.get("role", "Escena")).strip()[:75],
                       "seconds": s["seconds"], "narration": _clean_narration(s.get("narration", "")), "image": image,
                       "visual_description": ((visual.get("prompt") if extra.get("image_generation") in GENERATED else None)
                                              or visual.get("description") or "")[:2000], "motion": motion, **extra})
    pkg = {"format": "inkwave-1", "title": plan["title"][:75], "duration": sum(x["seconds"] for x in scenes), "style": style,
           "music": bool(music), "production": production, "output": output, "scenes": scenes,
           "sources": [{"title": x.get("title"), "url": x.get("url")} for x in plan.get("sources", [])]}
    if lang:
        pkg["language"] = lang
    if engine_policy:
        if engine_policy not in POLICIES:
            raise ValidationFailed(f"engine_policy «{engine_policy}» no admitida.", action="Usa manual o hybrid.")
        pkg["engine_policy"] = engine_policy
    path = save_json(folder / "inkwave-1.json", pkg)
    return pkg, path


def validate_package(pkg: dict, folder=None, motions=MOTIONS_APP) -> list[str]:
    """Réplica del contrato de la app (versión revisada el 02/12/2026) para validar sin InkWave instalado."""
    e = []
    if not isinstance(pkg, dict) or pkg.get("format") != "inkwave-1":
        return ["format debe ser exactamente «inkwave-1»."]
    title, duration = pkg.get("title"), pkg.get("duration")
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 75:
        e.append("title de 1 a 75 caracteres.")
    if type(duration) is not int or duration < 4:
        e.append("duration entero ≥ 4.")
    if pkg.get("style", "brand") not in STYLES:
        e.append("style debe ser brand, warm o tech.")
    if type(pkg.get("music", False)) is not bool:
        e.append("music debe ser true o false.")
    if pkg.get("production", "cinematic") not in PRODUCTIONS:
        e.append("production no admitida.")
    if pkg.get("output", "vertical") not in OUTPUTS:
        e.append("output no admitido.")
    if pkg.get("language", "es-MX") not in LANGUAGES:
        e.append("language debe ser es-MX o en-US.")
    policy = pkg.get("engine_policy", "manual")
    if policy not in POLICIES:
        e.append("engine_policy debe ser manual o hybrid.")
    scenes = pkg.get("scenes")
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 40:
        return e + ["Entre 1 y 40 escenas."]
    carousel = pkg.get("production") == "carousel"
    for i, s in enumerate(scenes, 1):
        sec, name, narr = s.get("seconds"), s.get("image", ""), s.get("narration", "")
        if type(sec) is not int or not 4 <= sec <= 30:
            e.append(f"Escena {i}: seconds entero de 4 a 30.")
            continue
        if not isinstance(s.get("title"), str) or not s["title"].strip() or len(s["title"].strip()) > 75:
            e.append(f"Escena {i}: título de 1 a 75 caracteres.")
        if s.get("motion", "zoom_in") not in motions:
            e.append(f"Escena {i}: motion debe ser {', '.join(motions)}.")
        if len(s.get("visual_description", "")) > 2000:
            e.append(f"Escena {i}: visual_description ≤ 2000 caracteres.")
        if not carousel:
            if not narr.split():
                e.append(f"Escena {i}: falta narración.")
            elif word_count(narr) > sec * 3 or len(" ".join(narr.split())) > sec * 24:
                e.append(f"Escena {i}: narración demasiado larga para {sec} s.")
        for key, options in CHOICES.items():
            if key in s and s[key] not in options and not (key == "image_generation" and s[key] == "off"):
                e.append(f"Escena {i}: {key} no admitido ({s[key]}).")
        production = pkg.get("production", "cinematic")
        still = Path(name).suffix.lower() in EXTENSIONS[:3]
        if s.get("visual") == "auto" or ("visual" not in s and policy == "hybrid"):
            # InkWave elige el motor con sus reglas; aquí solo se comprueba un archivo propio, si lo hay.
            if name and (BAD_NAME.search(name) or Path(name).name != name or Path(name).suffix.lower() not in EXTENSIONS):
                e.append(f"Escena {i}: image debe ser un nombre de archivo JPG, JPEG, PNG o MP4 sin ruta.")
            elif name and folder is not None and not (Path(folder) / name).is_file():
                e.append(f"Escena {i}: no existe {name} en la carpeta.")
            continue
        visual = s.get("visual") or ("ai_video" if production == "ai_video" and (still or not name) else "file" if name
                                     else DEFAULT_VISUALS.get(production, "file"))
        if visual == "procedural_2d":
            used = [key for key in NO_IMAGE_2D if s.get(key) not in (None, "")]
            if used:
                e.append(f"Escena {i}: procedural_2d se dibuja sola; quita {', '.join(used)}.")
            if s.get("motion", "still") != "still":
                e.append(f"Escena {i}: procedural_2d necesita motion still (la cámara va en scene2d.camera).")
            spec = s.get("scene2d")
            if not isinstance(spec, dict) or type(spec.get("version")) is not int or not isinstance(spec.get("template"), str):
                e.append(f"Escena {i}: procedural_2d necesita un bloque scene2d con version y template.")
            elif spec["version"] > SCENE2D_VERSION:
                e.append(f"Escena {i}: scene2d versión {spec['version']}; este adaptador conoce hasta la {SCENE2D_VERSION}.")
            continue
        if visual == "3d_scene":
            if name:
                e.append(f"Escena {i}: 3d_scene no usa una imagen externa.")
            if "scene3d" in s and not isinstance(s["scene3d"], dict):
                e.append(f"Escena {i}: scene3d debe ser un objeto.")
            if "scene3d_voice" in s and type(s["scene3d_voice"]) is not bool:
                e.append(f"Escena {i}: scene3d_voice debe ser true o false.")
            continue
        mode = s.get("image_generation")
        prompt = s.get("animation_prompt", "")
        if not isinstance(prompt, str) or len(prompt) > 2000:
            e.append(f"Escena {i}: animation_prompt ≤ 2000 caracteres.")
        if mode in GENERATED:
            desc, seed = s.get("visual_description", ""), s.get("image_seed", 42)
            if name:
                e.append(f"Escena {i}: elige generación IA o un archivo, no ambos.")
            if visual not in ("file", "ai_video"):
                e.append(f"Escena {i}: la generación IA requiere visual file o ai_video.")
            if not desc.strip() or "embedding:" in desc.lower():
                e.append(f"Escena {i}: falta visual_description para generar la imagen.")
            if type(seed) is not int or not 0 <= seed < 2 ** 53:
                e.append(f"Escena {i}: image_seed no válida.")
            ref = s.get("reference_scene")
            if mode == "continuity":
                if type(ref) is not int or not 1 <= ref < i:
                    e.append(f"Escena {i}: reference_scene debe indicar una escena anterior.")
                else:
                    src = scenes[ref - 1]
                    if src.get("image_generation") not in GENERATED and Path(src.get("image", "")).suffix.lower() not in EXTENSIONS[:3]:
                        e.append(f"Escena {i}: la escena de referencia debe tener una imagen, no un MP4 ni un diagrama.")
            continue
        if visual in DIAGRAMS and "labels" in s:
            labels = s["labels"]
            if not isinstance(labels, list) or len(labels) != DIAGRAMS[visual] or any(not isinstance(x, str) or not x.strip() or len(x) > 32 for x in labels):
                e.append(f"Escena {i}: {visual} necesita {DIAGRAMS[visual]} etiquetas de hasta 32 caracteres.")
        if visual in DIAGRAMS or visual in LIBRARY or (visual == "3d_product" and not name):
            if name:
                e.append(f"Escena {i}: {visual} no usa una imagen externa.")
            continue
        if name:
            if BAD_NAME.search(name) or Path(name).name != name:
                e.append(f"Escena {i}: image debe ser un nombre de archivo sin ruta.")
            elif Path(name).suffix.lower() not in EXTENSIONS:
                e.append(f"Escena {i}: image debe ser JPG, JPEG, PNG o MP4.")
            elif visual != "file" and not still:
                e.append(f"Escena {i}: {visual} necesita una imagen, no un MP4.")
            elif folder is not None and not (Path(folder) / name).is_file():
                e.append(f"Escena {i}: no existe {name} en la carpeta.")
        else:
            e.append(f"Escena {i}: falta image (o image_generation / un visual de la app).")
    if type(duration) is int and sum(s.get("seconds", 0) for s in scenes if type(s.get("seconds")) is int) != duration:
        e.append("La suma de seconds debe ser exactamente duration.")
    return e


VERIFY_CODE = r"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from inkwave_studio.creator.prompt_import import import_prompt
text = open(sys.argv[2], encoding='utf-8').read()
try:
    r = import_prompt(text, sys.argv[3])
    print(json.dumps({"ok": True, "title": r["title"], "scenes": len(r["scenes"]), "duration": sum(s["seconds"] for s in r["scenes"]),
                      "motions": [s["motion"] for s in r["scenes"]], "production": r["production"], "output": r["output"],
                      "visuals": [s["visual"] for s in r["scenes"]], "languages": [s.get("language") for s in r["scenes"]],
                      "generation": [s.get("image_generation") for s in r["scenes"]],
                      "engines": [(s.get("engine") or {}).get("rule") for s in r["scenes"]],
                      "reasons": [(s.get("engine") or {}).get("reason") for s in r["scenes"]],
                      "scene2d": [(s.get("scene2d") or {}).get("action") for s in r["scenes"]]}))
except ValueError as exc:
    print(json.dumps({"ok": False, "error": str(exc)}))
"""


def verify_import(package_path, folder, app_dir=None) -> dict:
    """Llama al validador real de InkWave sin modificar la app (no escribe bytecode ni archivos)."""
    app_dir = Path(app_dir) if app_dir else find_inkwave_dir()
    py = inkwave_python()
    if not app_dir or not py:
        raise ToolUnavailable("InkWave o su Python 3.13 no están disponibles.", action="La validación queda con la réplica del contrato (validate_package).")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "QT_QPA_PLATFORM": "offscreen"}
    res = run([*py, "-B", "-c", VERIFY_CODE, str(app_dir / "src"), str(package_path), str(Path(folder).resolve())], timeout=180, env=env)
    line = (res.stdout or "").strip().splitlines()[-1] if res.stdout.strip() else ""
    try:
        data = json.loads(line)
    except json.JSONDecodeError:
        data = {"ok": False, "error": (res.stderr or res.stdout)[-600:]}
    data["app_dir"] = app_dir.name
    return data


def export_bundle(root, run, destination, approved, video=None):
    """Entrega local aprobada. El contrato visual se conserva byte por byte."""
    from ..errors import ConsentRequired
    from ..mastering import ff
    from ..project import ensure_outside_skill
    from ..util import sha256
    from ..voice_v2 import fingerprint
    from .ffmpeg import media_info

    if not approved:
        raise ConsentRequired(
            "Revisa contenido, permisos y audio antes de autorizar esta copia local"
        )
    if not destination or not re.fullmatch("[0-9a-f]{32}", run):
        raise ValueError("Indica versión y carpeta nueva --out")
    root = ensure_outside_skill(root)
    src = root / ".scme-private" / "productions" / run
    cp = load_json(src / "checkpoint.json")
    manifest = load_json(src / "manifest.json")
    plan = load_json(root / "plan.json")
    if cp.get("status") != "review" or cp.get("manifest") != sha256(
        src / "manifest.json"
    ):
        raise ValueError(
            "Producción incompleta, modificada o fuera de objetivos técnicos"
        )
    if manifest["plan_hash"] != fingerprint(plan):
        raise ValueError("El plan cambió. Reproduce con el plan correspondiente")
    names = ["master.wav", "master.mp3", "voz.srt"] + [
        f"scene-{s['n']:02d}.wav" for s in plan["scenes"]
    ]
    for name in names:
        if sha256(src / name) != manifest["files"][name]:
            raise ValueError("Archivo modificado: " + name)
    visual = root / "inkwave" / "inkwave-1.json"
    if visual.exists():
        pkg = load_json(visual)
        if validate_package(pkg, visual.parent) or [
            (s["seconds"], s["narration"]) for s in pkg["scenes"]
        ] != [
            (s["seconds"], _clean_narration(s.get("narration", "")))
            for s in plan["scenes"]
        ]:
            raise ValueError("Regenera el contrato visual para este plan")
    if video and abs(media_info(video)["duration"] - manifest["seconds"]) > 0.12:
        raise ValueError("El video y la mezcla tienen duraciones distintas")
    out = ensure_outside_skill(destination)
    if out.is_relative_to(root):
        raise ValueError("Exporta a una carpeta separada del proyecto")
    if out.exists():
        raise ValueError("Elige una carpeta nueva para conservar versiones")
    out.mkdir(parents=True)
    for name in names:
        shutil.copyfile(src / name, out / name)
    if visual.exists():
        folder = out / "inkwave"
        folder.mkdir()
        shutil.copyfile(visual, folder / visual.name)
        for scene in pkg["scenes"]:
            image = scene.get("image")
            if image:
                if Path(image).name != image or (visual.parent / image).is_symlink():
                    raise ValueError("Revisa el recurso visual")
                shutil.copyfile(visual.parent / image, folder / image)
    if video:
        ff(
            "-i",
            Path(video).resolve(),
            "-i",
            out / "master.wav",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "-1",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            out / "mezcla.mp4",
        )
    files = {
        p.relative_to(out).as_posix(): sha256(p) for p in out.rglob("*") if p.is_file()
    }
    save_json(
        out / "manifest.json",
        {
            "schema": "scme-audio-sidecar-1",
            "engine": manifest["engine"],
            "seconds": manifest["seconds"],
            "levels": manifest["levels"],
            "files": files,
            "local_export_approved": True,
        },
    )
    return {"folder": str(out), "files": len(files), "inkwave": visual.exists()}
