"""M04/M39–42. Producción privada por escena, sin servicios remotos."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

from . import styles
from .adapters import sapi_tts
from .adapters.ffmpeg import media_info
from .errors import ConsentRequired, ToolUnavailable
from .mastering import deep_filter, enhance, ff, mix, number, settings
from .project import ensure_outside_skill
from .render import _srt_time, clean_text
from .util import load_json, save_json, sha256
from .voice_quality import quality

WORKER = Path(__file__).parent / "adapters/neural_worker.py"
QWEN_WORKER = Path(__file__).parent / "adapters/qwen_worker.py"
# Modelos Qwen3-TTS bajo SCME_VOICE_HOME/qwen: carpeta de pesos y archivo con sus SHA-256 de origen.
QWEN_MODELS = {
    "custom": ("verified", "meta.json"),
    "design": ("voicedesign", "voicedesign-meta.json"),
}
_QWEN_STYLE = (
    "Cuéntale este descubrimiento a un amigo con calidez y ritmo continuo. Pregunta con "
    "curiosidad y termina con una sonrisa de sorpresa. Enlaza las frases sin pausas largas "
    "ni tono de anuncio."
)
# Voces aprobadas a oído por el usuario el 6 dic 2026. No se ajustan: cambiar la instrucción
# o la semilla cambia la voz. «watch» son palabras que conviene revisar a oído.
QWEN_VOICES = {
    "qwen-serena": {
        "kind": "custom",
        "speaker": "Serena",
        "gender": "femenina",
        "use": "femenina, recuerdo contado a un amigo",
        "instruction": "Habla en español mexicano, como si le contaras un recuerdo a un amigo. "
        "Pregunta con curiosidad, duda un instante al recordar el color y termina con una "
        "sonrisa discreta y orgullo. Mantén un ritmo fluido, sin tono de anuncio ni pausas "
        "uniformes.",
        "watch": [],
    },
    "qwen-aiden": {
        "kind": "custom",
        "speaker": "Aiden",
        "gender": "masculina",
        "use": "masculina; timbre de hablante inglés, evita anglicismos",
        "instruction": "Español mexicano natural. " + _QWEN_STYLE,
        "watch": ["panel"],
    },
    "qwen-vd-cdmx": {
        "kind": "design",
        "gender": "masculina",
        "use": "cálida y cercana, 30 años, Ciudad de México",
        "instruction": "Hombre mexicano de unos treinta años, nacido y criado en la Ciudad de "
        "México. Voz cálida, de tono medio grave, cercana y natural. Habla español mexicano "
        "nativo, sin ningún acento extranjero. " + _QWEN_STYLE,
        "watch": ["panel"],
    },
    "qwen-vd-guadalajara": {
        "kind": "design",
        "gender": "masculina",
        "use": "joven y con energía, 25 años, Guadalajara",
        "instruction": "Hombre joven mexicano de unos veinticinco años, de Guadalajara. Voz "
        "clara, amigable y con energía. Habla español mexicano nativo, relajado y "
        "conversacional, sin ningún acento extranjero. " + _QWEN_STYLE,
        "watch": [],
    },
    "qwen-vd-narrador": {
        "kind": "design",
        "gender": "masculina",
        "use": "grave y serena, narrador documental, 40 años",
        "instruction": "Hombre mexicano de unos cuarenta años. Voz grave, serena y segura, como "
        "un narrador de documentales que habla con cercanía. Español mexicano nativo, sin "
        "ningún acento extranjero. " + _QWEN_STYLE,
        "watch": [],
    },
}
QWEN_DEFAULT = "qwen-serena"
QWEN_FIXED = {"language": "Spanish", "seed": 42, "max_new_tokens": 900}
# Velocidad relativa y pausa editorial en milisegundos. Las emociones son indicaciones de lectura.
PRESETS = {
    "natural": (1, 350),
    "documental": (0.94, 500),
    "educativo": (0.98, 420),
    "cinematografico": (0.90, 620),
    "comercial": (1.06, 260),
    "conversacional": (1.02, 300),
    "reflexivo": (0.91, 600),
}


def preferences(store, enabled):
    if not enabled:
        return {}
    store.require("escritura")
    return store.profile()


def say(text, profile):
    words = {k.casefold(): v for k, v in profile.get("pronunciations", {}).items()}
    if not words:
        return text
    pattern = (
        r"(?<!\w)(?:"
        + "|".join(map(re.escape, sorted(words, key=len, reverse=True)))
        + r")(?!\w)"
    )
    return re.sub(
        pattern, lambda m: words.get(m[0].casefold(), m[0]), text, flags=re.IGNORECASE
    )


def worker(home, **request):
    exe = home / "cpu" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not exe.is_file():
        raise ToolUnavailable("Falta el entorno neuronal. Indica SCME_VOICE_HOME.")
    request["models"] = str(home / "modelos")
    p = subprocess.run(
        [str(exe), "-B", str(WORKER)],
        input=json.dumps(request).encode(),
        check=False,
        capture_output=True,
        timeout=600,
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    if p.returncode:
        raise ToolUnavailable(
            "Falló el motor local. Revisa pesos, idioma y dependencias. "
            + p.stderr.decode("utf8", "replace").strip().split("\n")[-1][:200]
        )
    return p.stdout.decode("utf8")


def qwen_python(home):
    return home / "qwen" / "gpu" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def qwen_weights(home, kind):
    """SHA-256 de origen de los pesos de un modelo Qwen; comprueba que existan con su tamaño.

    No se recalcula el hash de 4 GB en cada producción: se usa el registrado al descargar y
    verificar, y se exige que el tamaño coincida."""
    folder, meta = QWEN_MODELS[kind]
    base = home / "qwen"
    rows = load_json(base / meta)
    rows = rows["siblings"] if isinstance(rows, dict) else rows
    out = {}
    for x in rows:
        digest = x.get("sha256") or (x.get("lfs") or {}).get("sha256")
        if not digest:
            continue
        f = base / folder / x["rfilename"]
        size = x.get("size") or (x.get("lfs") or {}).get("size")
        if not f.is_file() or (size and f.stat().st_size != size):
            raise ToolUnavailable(f"Faltan o están incompletos los pesos Qwen de {folder}.")
        out[f"qwen/{folder}/{x['rfilename']}"] = digest
    if not out:
        raise ToolUnavailable(f"Sin hashes de pesos Qwen en {meta}.")
    return out


def qwen_detect(home):
    result = {}
    for kind in QWEN_MODELS:
        try:
            ok = qwen_python(home).is_file() and bool(qwen_weights(home, kind))
        except (ToolUnavailable, OSError, ValueError, KeyError):
            ok = False
        result[kind] = ok
    return {
        "qwen": any(result.values()),
        "qwen_voices": [k for k, v in QWEN_VOICES.items() if result[v["kind"]]],
    }


def qwen_voice(name):
    if name not in QWEN_VOICES:
        raise ValueError(
            "Voz Qwen no aprobada. Elige una de: " + ", ".join(QWEN_VOICES)
        )
    v = QWEN_VOICES[name]
    return {
        "kind": v["kind"],
        "speaker": v.get("speaker"),
        "instruction": v["instruction"],
        **QWEN_FIXED,
    }


def qwen_synth(home, text, out, name):
    v = qwen_voice(name)
    folder, _ = QWEN_MODELS[v["kind"]]
    exe = qwen_python(home)
    if not exe.is_file():
        raise ToolUnavailable("Falta el entorno de Qwen (SCME_VOICE_HOME/qwen/gpu).")
    request = {
        "folder": str(home / "qwen" / folder),
        "cache": str(home / "qwen" / "cache"),
        "out": str(out),
        "text": text,
        "voice": v,
    }
    p = subprocess.run(
        [str(exe), "-I", "-B", str(QWEN_WORKER)],
        input=json.dumps(request).encode(),
        check=False,
        capture_output=True,
        timeout=900,
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    if p.returncode:
        lines = [x for x in p.stderr.decode("utf8", "replace").strip().split("\n") if x.strip()]
        raise ToolUnavailable(
            "Falló Qwen. " + (lines[-1][:300] if lines else "Sin detalle")
        )


def detect(home):
    from .detect import detect_sapi

    voices = detect_sapi().get("voices", [])
    result = {
        "deepfilter": (
            home / ("deep-filter.exe" if os.name == "nt" else "deep-filter")
        ).is_file(),
        "sapi": any(v.get("name") == sapi_tts.DEFAULT_VOICE["es-MX"] for v in voices),
        "sapi_voices": voices,
        "piper": False,
        "kokoro": False,
    }
    try:
        result.update(json.loads(worker(home, engine="detect")))
    except (ToolUnavailable, OSError, ValueError, subprocess.TimeoutExpired) as e:
        result["note"] = str(e)
    result.update(qwen_detect(home))
    return result


def choose(cfg, tools):
    requested = cfg.get("engine", "auto")
    if requested not in ("auto", "neural", "propia", "piper", "kokoro", "sapi", "qwen"):
        raise ValueError("Motor desconocido")
    if cfg.get("takes") or requested == "propia":
        if "allow" in cfg and "propia" not in cfg["allow"]:
            raise ValueError("El modo propio está excluido por allow")
        if requested not in ("auto", "propia"):
            raise ValueError("No mezclar tomas privadas y síntesis implícitamente")
        if cfg.get("recording_consent") is not True:
            raise ConsentRequired(
                "Confirma permiso de procesamiento local de las tomas"
            )
        return "propia"
    # Qwen usa GPU y tarda minutos por escena: nunca entra solo en auto; se pide explícito
    # (engine qwen) o se incluye en allow.
    default = [requested] if requested == "qwen" else ["piper", "kokoro", "sapi"]
    allowed = cfg.get("allow", default)
    for engine in allowed:
        if engine == "propia":
            continue
        if engine not in ("piper", "kokoro", "sapi", "qwen"):
            raise ValueError("Motor fuera del catálogo")
        if requested == "neural" and engine == "sapi":
            continue
        if requested in ("auto", "neural", engine) and tools.get(engine):
            return engine
    raise ToolUnavailable(
        "No hay motor permitido disponible. Conserva el guion para grabación."
    )


def interpretation(style, profile, cfg):
    alias = {"publicitario": "comercial"}
    style = alias.get(style, style)
    catalog_id = {"comercial": "publicitario", "conversacional": "podcast"}.get(
        style, style
    )
    entry = styles.find_voice(catalog_id)
    if not entry:
        raise ValueError("Estilo de voz desconocido: " + style)
    speed, pause = PRESETS.get(style, (1 + entry["sapi"]["rate"] * 0.05, 400))
    speed = number(float(cfg.get("speed", profile.get("speed", speed))), 0.7, 1.4)
    pause = int(
        number(float(cfg.get("pause_ms", profile.get("pause_ms", pause))), 0, 2000)
    )
    return {
        "style": style,
        "speed": speed,
        "pause_ms": pause,
        "reading": entry["reading"],
        "sapi": entry["sapi"],
    }


def synth(home, engine, text, out, control, voice):
    if engine == "qwen":
        # Velocidad 1.00 aprobada; las pausas «/» se leen de corrido (ver qwen_worker).
        qwen_synth(home, text, out, voice)
    elif engine == "sapi":
        opts = dict(control["sapi"])
        opts["rate"] = round((control["speed"] - 1) * 10)
        sapi_tts.synthesize(text, out, pause_ms=control["pause_ms"], **opts)
    else:
        worker(
            home,
            engine=engine,
            text=text,
            out=str(out),
            voice=voice,
            speed=control["speed"],
            pause_ms=control["pause_ms"],
        )


def watch_review(engine, voice, scenes):
    """Palabras que esa voz Qwen pronuncia mal todavía, presentes en la narración."""
    if engine != "qwen":
        return []
    text = " ".join(clean_text(x.get("narration", "")) for x in scenes).casefold()
    found = [
        w for w in QWEN_VOICES[voice]["watch"] if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", text)
    ]
    return ["revisar a oído: " + ", ".join(found)] if found else []


def fingerprint(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=True).encode()
    ).hexdigest()


def produce(root, cfg, store):
    root = ensure_outside_skill(root)
    home = Path(os.getenv("SCME_VOICE_HOME") or Path.home() / ".scme-voice").resolve()
    plan = load_json(root / "plan.json")
    scenes = plan["scenes"]
    if not scenes or any(
        x["n"] != i
        or type(x["seconds"]) is not int
        or not 4 <= x["seconds"] <= 40
        or (x["seconds"] > 30 and not x.get("long_scene_reason"))
        for i, x in enumerate(scenes, 1)
    ):
        raise ValueError("Revisa numeración y duración de escenas")
    if plan.get("duration", sum(x["seconds"] for x in scenes)) != sum(
        x["seconds"] for x in scenes
    ):
        raise ValueError("La duración total no coincide con las escenas")
    allowed = set(settings({})) | {
        "engine",
        "allow",
        "takes",
        "recording_consent",
        "music",
        "effects",
        "memory",
        "style",
        "speed",
        "pause_ms",
        "voice",
        "resume",
        "transcribe",
    }
    if set(cfg) - allowed:
        raise ValueError("Opciones desconocidas: " + str(sorted(set(cfg) - allowed)))
    s = settings(cfg)
    for key in ("memory", "transcribe", "recording_consent"):
        if key in cfg and type(cfg[key]) is not bool:
            raise ValueError(f"{key} requiere true o false")
    profile = preferences(store, cfg.get("memory") is True)
    tools = detect(home)
    engine = choose(cfg, tools)
    if "voice" in cfg and engine not in ("kokoro", "qwen"):
        raise ValueError(
            "voice solo se aplica a Kokoro o Qwen. Selecciona ese motor explícitamente"
        )
    if engine == "qwen":
        if "speed" in cfg:
            raise ValueError("Qwen conserva la velocidad aprobada (1.00); quita speed")
        qwen_voice(cfg.get("voice", QWEN_DEFAULT))
        if cfg.get("voice", QWEN_DEFAULT) not in tools.get("qwen_voices", []):
            raise ToolUnavailable(
                "Faltan los pesos del modelo Qwen de esa voz en SCME_VOICE_HOME/qwen."
            )
    if (
        cfg.get("memory")
        and not store.root.resolve().is_relative_to(root / ".scme-private")
        and store.root.resolve().is_relative_to(root)
    ):
        raise ValueError("Guarda el perfil fuera del proyecto o bajo .scme-private")
    if engine == "propia" and any(k in cfg for k in ("speed", "pause_ms", "style")):
        raise ValueError("Las tomas conservan su interpretación original")
    voice = (
        cfg.get("voice", "ef_dora")
        if engine == "kokoro"
        else cfg.get("voice", QWEN_DEFAULT)
        if engine == "qwen"
        else {
            "piper": "es_MX-ald-medium",
            "sapi": "es-MX predeterminada",
            "propia": "toma autorizada",
        }[engine]
    )
    project = load_json(root / "project.json", default={}).get("params", {})
    if (
        cfg.get("engine", "auto") == "auto"
        and project.get("voz") in ("propia", "propia_mejorada", "ninguna")
        and engine != "propia"
    ):
        raise ValueError("El proyecto no autoriza sustitución automática por síntesis")
    if engine != "propia" and not project.get("idioma", "es-MX").lower().startswith(
        "es"
    ):
        raise ValueError("V2 solo ha sido preparado para síntesis en español")

    def media(name):
        f = (root / name).resolve()
        if not f.is_file():
            raise ValueError("Falta un archivo local de audio")
        return f

    takes = {int(k): media(v) for k, v in cfg.get("takes", {}).items()}
    if set(takes) - set(range(1, len(scenes) + 1)):
        raise ValueError("Toma sin escena correspondiente")
    music = media(cfg["music"]) if cfg.get("music") else None
    effects = [dict(e, file=media(e["file"])) for e in cfg.get("effects", [])]
    inputs = (
        list(takes.values()) + ([music] if music else []) + [e["file"] for e in effects]
    )
    models = {
        "piper": ["es_MX-ald-medium.onnx", "es_MX-ald-medium.onnx.json"],
        "kokoro": ["kokoro-v1.0.onnx", "voices-v1.0.bin"],
    }.get(engine, [])
    weights = {f: sha256(home / "modelos" / f) for f in models}
    if engine == "qwen":
        weights.update(qwen_weights(home, QWEN_VOICES[voice]["kind"]))
    if s["noise"] == "deep":
        weights["deepfilter"] = sha256(
            home / ("deep-filter.exe" if os.name == "nt" else "deep-filter")
        )
    signature = fingerprint(
        [
            plan,
            project,
            profile,
            engine,
            weights,
            {k: v for k, v in cfg.items() if k != "resume"},
            [sha256(f) for f in inputs],
            sha256(WORKER),
            sha256(QWEN_WORKER) if engine == "qwen" else None,
            qwen_voice(voice) if engine == "qwen" else None,
            sha256(Path(__file__)),
            sha256(Path(__file__).with_name("mastering.py")),
        ]
    )
    run = cfg.get("resume") or uuid.uuid4().hex
    if not re.fullmatch("[0-9a-f]{32}", run):
        raise ValueError("Identificador de producción inválido")
    out = root / ".scme-private" / "productions" / run
    if not out.resolve().is_relative_to(root):
        raise ValueError("Destino privado fuera del proyecto")
    cp = out / "checkpoint.json"
    ignore = root / ".gitignore"
    if (
        not ignore.exists()
        or ".scme-private/" not in ignore.read_text(encoding="utf8").splitlines()
    ):
        with ignore.open("a", encoding="utf8") as stream:
            stream.write("\n.scme-private/\n")
    if cfg.get("resume"):
        state = load_json(cp)
        if state["signature"] != signature:
            raise ValueError(
                "Entradas modificadas. Genera una versión nueva sin resume"
            )
    else:
        out.mkdir(parents=True, exist_ok=False)
        state = {"signature": signature, "scenes": {}, "status": "running"}
    if cfg.get("resume") and state.get("status") in ("review", "needs_changes"):
        old = load_json(out / "manifest.json")
        if state.get("manifest") == sha256(out / "manifest.json") and all(
            (out / f).is_file() and sha256(out / f) == h
            for f, h in old["files"].items()
        ):
            return {
                "run": run,
                "folder": str(out),
                "engine": engine,
                "reused": [x["n"] for x in scenes],
                "technical_ok": old["technical_ok"],
                "review": old["review"],
            }
    state["status"] = "running"
    save_json(cp, state)
    save_json(out.parent / "latest-attempt.json", {"run": run})
    reused, blocks, clock = [], [], 0
    for scene in scenes:
        n = scene["n"]
        key = str(n)
        dst = out / f"scene-{n:02d}.wav"
        raw = out / f"original-{n:02d}.wav"
        text = scene.get("narration", "")
        style = (
            cfg.get("style")
            or profile.get("voice_style")
            or scene.get("voice_style")
            or project.get("estilo_voz")
            or ("educativo" if project.get("objetivo") == "educar" else "natural")
        )
        control = interpretation(style, profile, cfg)
        if engine != "sapi":
            control.pop("sapi", None)
        if engine == "qwen":
            control["speed"] = 1.0
        prev = state["scenes"].get(key, {})
        if (
            (not cfg.get("transcribe") or (out / f"transcript-{n:02d}.json").exists())
            and dst.exists()
            and raw.exists()
            and prev.get("hash") == sha256(dst)
            and prev.get("original") == sha256(raw)
        ):
            reused.append(n)
            duration = prev["duration"]
        else:
            start = time.perf_counter()
            silent = not clean_text(text) and n not in takes
            if silent:
                ff(
                    "-f",
                    "lavfi",
                    "-i",
                    "anullsrc=r=48000:cl=stereo",
                    "-t",
                    scene["seconds"],
                    raw,
                )
                shutil.copy2(raw, dst)
            else:
                if engine == "propia":
                    if n not in takes:
                        raise ValueError(f"Falta toma autorizada para escena {n}")
                    copy = out / f"take-{n:02d}{takes[n].suffix.lower()}"
                    shutil.copyfile(takes[n], copy)
                    ff(
                        "-i",
                        copy,
                        "-vn",
                        "-map_metadata",
                        "-1",
                        "-c:a",
                        "pcm_f32le",
                        raw,
                    )
                else:
                    synth(home, engine, say(text, profile), raw, control, voice)
                source = deep_filter(raw, home) if s["noise"] == "deep" else raw
                enhance(source, out / f"processed-{n:02d}.wav", dst, s)
            elapsed = time.perf_counter() - start
            duration = media_info(dst)["duration"]
            if duration > scene["seconds"] + 0.001:
                raise ValueError(
                    f"Escena {n}: voz de {duration:.3f} s. Amplía plan y total. Se conserva la toma sin recortar."
                )
            transcript = None
            if cfg.get("transcribe") and not silent:
                from .adapters.whisper_local import transcribe

                t = transcribe(dst)
                save_json(out / f"transcript-{n:02d}.json", t)
                transcript = t["text"]
            qa = (
                quality(dst, clean_text(text), scene["seconds"], transcript)
                if not silent
                else {"ok": True, "silence": True}
            )
            state["scenes"][key] = {
                "hash": sha256(dst),
                "original": sha256(raw),
                "duration": duration,
                "seconds_processing": elapsed,
                "controls": control if engine != "propia" and not silent else {},
                "qa": qa,
            }
            save_json(cp, state)
        if clean_text(text):
            blocks.append(
                f"{len(blocks) + 1}\n{_srt_time(clock)} --> {_srt_time(clock + duration)}\n{clean_text(text)}\n"
            )
        clock += scene["seconds"]
    (out / "voz.srt").write_text("\n".join(blocks), encoding="utf8")
    levels = mix(out, scenes, music, effects, s)
    for name in levels:
        levels[name]["duration"] = media_info(out / name)["duration"]
        levels[name]["ok"] &= abs(levels[name]["duration"] - clock) < 0.1
    ok = all(m["ok"] for m in levels.values()) and all(
        r["qa"]["ok"] for r in state["scenes"].values()
    )
    report = {
        "degradations": (
            ["Sin motor neuronal disponible o permitido. Se usó SAPI"]
            if engine == "sapi" and cfg.get("engine", "auto") == "auto"
            else []
        ),
        "applied": (
            "EQ, dinámica y mezcla"
            if engine == "propia"
            else "voz Qwen aprobada (velocidad 1.00, pausas leídas de corrido) y diccionario"
            if engine == "qwen"
            else "velocidad, pausas y diccionario"
            + (", volumen y tono SSML solicitado" if engine == "sapi" else "")
        ),
        "schema": "scme-voice-2-preview",
        "engine": engine,
        "voice": voice,
        "weights": weights,
        "plan_hash": fingerprint(plan),
        "requested": cfg.get("engine", "auto"),
        "available": tools,
        "profile_version": profile.get("version"),
        "settings": s,
        "levels": levels,
        "seconds": clock,
        "scenes": state["scenes"],
        "technical_ok": ok,
        "review": [
            "pronunciación mexicana",
            "naturalidad",
            "entonación",
            "artefactos",
            "derechos y privacidad",
        ]
        + watch_review(engine, voice, scenes),
        "inputs": [sha256(f) for f in inputs],
        "signature": signature,
        "files": {
            f.name: sha256(f)
            for f in out.iterdir()
            if f.is_file()
            and f.name not in ("manifest.json", "checkpoint.json", "suggestions.json")
        },
    }
    if cfg.get("memory") is True:
        # Solo sugerencias privadas. El perfil cambia exclusivamente con feedback aprobado.
        text = " ".join(
            load_json(out / f"transcript-{x['n']:02d}.json")["text"]
            if (out / f"transcript-{x['n']:02d}.json").exists()
            else clean_text(x.get("narration", ""))
            for x in scenes
        )
        analysis = store.analyze(text)
        proposals = [
            "habitual_words+=" + w
            for w in analysis["top_words"]
            if w not in profile.get("habitual_words", [])
        ]
        save_json(
            out / "suggestions.json",
            {
                "version": profile["version"],
                "analysis": analysis,
                "proposed": proposals,
                "applied": False,
                "review": [
                    r["qa"]["issues"]
                    for r in state["scenes"].values()
                    if not r["qa"]["ok"]
                ],
            },
        )
    save_json(out / "manifest.json", report)
    state.update(
        status="review" if ok else "needs_changes",
        manifest=sha256(out / "manifest.json"),
    )
    save_json(cp, state)
    return {
        "run": run,
        "folder": str(out),
        "engine": engine,
        "reused": reused,
        "technical_ok": ok,
        "review": report["review"],
    }
