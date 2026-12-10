"""Detección de herramientas, versiones, permisos y hardware (T01, M08).

Regla: una herramienta solo es `disponible` si respondió (versión o servicio activo).
Nada se instala, descarga ni inicia desde aquí.
"""
from __future__ import annotations

import importlib.util
import json
import os
import platform
import sys
import urllib.request
from pathlib import Path

from .util import now_iso, run, which

AVAILABLE, NOT_STARTED, CONTRACT, ABSENT = "disponible", "detectado_no_iniciado", "contrato", "ausente"
VIDEO_MODEL_HINTS = ("wan", "ltx", "hunyuan", "cogvideo", "mochi", "svd", "animatediff")


def _entry(status, version=None, path=None, capabilities=None, cost="local", note="", **extra):
    return {"status": status, "available": status == AVAILABLE, "version": version, "path": path,
            "capabilities": capabilities or [], "cost": cost, "note": note, **extra}


def _version(cmd, timeout=60):
    try:
        out = run(cmd, timeout=timeout)
        text = (out.stdout or out.stderr).strip().splitlines()
        return text[0].strip() if out.returncode == 0 and text else None
    except Exception:
        return None


def _program_files():
    roots = [os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    return [Path(r) for r in roots if r]


def detect_ffmpeg():
    res = {}
    for name in ("ffmpeg", "ffprobe"):
        path = which(name)
        ver = _version([path, "-version"]) if path else None
        caps = ["edit_video", "ken_burns", "concat", "subtitles", "loudnorm", "image_sequence", "probe"] if name == "ffmpeg" else ["probe"]
        res[name] = _entry(AVAILABLE if ver else ABSENT, ver, path, caps if ver else [])
    return res


def find_blender():
    env = os.environ.get("SCME_BLENDER")
    if env and Path(env).is_file():
        return env
    path = which("blender")
    if path:
        return path
    candidates = [str(root / "Blender Foundation" / "Blender *" / "blender.exe") for root in _program_files()]
    candidates.append("/Applications/Blender.app/Contents/MacOS/Blender")
    return which("blender", candidates)


def detect_blender():
    path = find_blender()
    ver = _version([path, "--factory-startup", "-b", "--version"], timeout=120) if path else None
    return _entry(AVAILABLE if ver else ABSENT, ver, path,
                  ["render_3d", "animacion_3d", "camara_orbital", "exploded_view", "voxel_build", "planet_system"] if ver else [],
                  note="" if ver else "Define SCME_BLENDER con la ruta del ejecutable si está instalado en otra carpeta.")


def detect_python_modules():
    mods = {}
    for name, caps in (("PIL", ["compose", "carousel", "reframe"]), ("numpy", []), ("cv2", ["video_frames"]),
                       ("faster_whisper", ["transcription"])):
        ok = importlib.util.find_spec(name) is not None
        mods[name] = _entry(AVAILABLE if ok else ABSENT, None, None, caps if ok else [])
    return mods


def whisper_models():
    roots = []
    if os.environ.get("HF_HOME"):
        roots.append(Path(os.environ["HF_HOME"]) / "hub")
    roots.append(Path.home() / ".cache" / "huggingface" / "hub")
    found = []
    for root in roots:
        if root.is_dir():
            for d in root.glob("models--*faster-whisper*"):
                if any(d.glob("snapshots/*/model.bin")):
                    found.append(d.name.split("--")[-1])
    return sorted(set(found))


def detect_sapi():
    if os.name != "nt":
        return _entry(ABSENT, note="SAPI solo existe en Windows; en otros sistemas usa otro motor TTS autorizado o voz propia.")
    script = ("Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              "$s.GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name + '|' + $_.VoiceInfo.Culture.Name }")
    try:
        out = run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], timeout=60)
        voices = [dict(zip(("name", "culture"), line.split("|", 1))) for line in out.stdout.splitlines() if "|" in line]
    except Exception:
        voices = []
    return _entry(AVAILABLE if voices else ABSENT, "System.Speech", None, ["tts"] if voices else [], voices=voices)


def comfyui_url():
    return os.environ.get("SCME_COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")


def find_comfyui_dir():
    env = os.environ.get("SCME_COMFYUI_DIR")
    if env and (Path(env) / "main.py").is_file():
        return Path(env)
    home = Path.home()
    for pattern in ("ComfyUI/main.py", "ComfyUI*/ComfyUI/main.py", "ComfyUI*/*/ComfyUI/main.py", "Documents/ComfyUI*/**/main.py"):
        for main in home.glob(pattern):
            if main.parent.name == "ComfyUI":
                return main.parent
    return None


def detect_comfyui():
    url = comfyui_url()
    running = None
    try:
        with urllib.request.urlopen(url + "/system_stats", timeout=2) as resp:
            running = json.loads(resp.read().decode("utf-8"))
    except Exception:
        running = None
    folder = find_comfyui_dir()
    checkpoints, video_models = [], []
    if folder:
        for sub in ("checkpoints", "diffusion_models", "unet"):
            for f in (folder / "models" / sub).glob("*.safetensors"):
                (video_models if any(h in f.name.lower() for h in VIDEO_MODEL_HINTS) else checkpoints).append(f.name)
    if running:
        status = AVAILABLE if checkpoints else CONTRACT
        version = running.get("system", {}).get("comfyui_version")
        note = "" if checkpoints else "Servidor activo sin checkpoints de imagen locales."
    elif folder:
        status, version = NOT_STARTED, None
        note = "Instalado pero el servidor no responde; inícialo (run_nvidia_gpu.bat o run_cpu.bat) si autorizas su uso."
    else:
        status, version, note = ABSENT, None, ""
    return _entry(status, version, str(folder) if folder else None, ["image"] if status == AVAILABLE else [],
                  url=url, checkpoints=sorted(checkpoints), video_models=sorted(video_models), note=note)


def find_inkwave_dir():
    env = os.environ.get("SCME_INKWAVE_DIR")
    if env and (Path(env) / "src" / "inkwave_studio").is_dir():
        return Path(env)
    docs = Path.home() / "Documents"
    for pattern in ("inkwave-reel-studio", "*/inkwave-reel-studio", "*/*/inkwave-reel-studio"):
        for d in docs.glob(pattern):
            if (d / "src" / "inkwave_studio" / "creator" / "prompt_import.py").is_file():
                return d
    return None


def inkwave_python():
    """La app declara Python 3.13 (Abrir InkWave.cmd)."""
    if os.name == "nt" and which("py") and _version(["py", "-3.13", "--version"]):
        return ["py", "-3.13"]
    for name in ("python3.13",):
        if which(name):
            return [name]
    return None


def detect_inkwave():
    folder = find_inkwave_dir()
    if not folder:
        return _entry(ABSENT, note="Opcional. Define SCME_INKWAVE_DIR si quieres verificar importación inkwave-1.")
    commit = None
    if which("git") and (folder / ".git").exists():
        out = run(["git", "-C", folder, "rev-parse", "--short", "HEAD"], timeout=20)
        commit = out.stdout.strip() or None
    py = inkwave_python()
    return _entry(AVAILABLE if py else NOT_STARTED, commit, str(folder), ["inkwave_export", "inkwave_import_check"] if py else ["inkwave_export"],
                  python=" ".join(py) if py else None, note="Solo lectura: SCME no modifica la app.")


def detect_node():
    res = {}
    node = which("node")
    res["node"] = _entry(AVAILABLE if node else ABSENT, _version([node, "--version"]) if node else None, node)
    hf = which("hyperframes")
    res["hyperframes"] = _entry(AVAILABLE if hf else CONTRACT, _version([hf, "--version"]) if hf else None, hf,
                                ["motion_graphics"] if hf else [],
                                note="" if hf else "CLI no instalada globalmente; npx podría descargarla y no se usa sin permiso.")
    return res


def detect_desktop_apps():
    apps = {}
    for key, pattern in (("photoshop", "Adobe/Adobe Photoshop 20*/Photoshop.exe"), ("illustrator", "Adobe/Adobe Illustrator 20*/Support Files/Contents/Windows/Illustrator.exe"),
                         ("affinity", "Affinity/*/*.exe")):
        hits = []
        for root in _program_files():
            hits += [str(p) for p in root.glob(pattern)]
        apps[key] = _entry(CONTRACT if hits else ABSENT, None, hits[-1] if hits else None, ["manual_edit"] if hits else [],
                           note="Instalado; SCME entrega archivos editables y pasos, no controla la aplicación." if hits else "")
    return apps


def detect_gpu():
    smi = which("nvidia-smi")
    if not smi:
        return _entry(ABSENT, note="Sin GPU NVIDIA detectada; los motores locales usan CPU.")
    out = run([smi, "--query-gpu=name,memory.total", "--format=csv,noheader"], timeout=30)
    return _entry(AVAILABLE if out.returncode == 0 else ABSENT, out.stdout.strip() or None, smi)


def detect_agents():
    home = Path.home()
    return {
        "codex_skills_dir": _entry(AVAILABLE if (home / ".agents" / "skills").is_dir() else ABSENT, path="~/.agents/skills"),
        "claude_skills_dir": _entry(AVAILABLE if (home / ".claude" / "skills").is_dir() else ABSENT, path="~/.claude/skills"),
        "claude_cli": _entry(AVAILABLE if which("claude") else ABSENT, path=which("claude")),
        "codex_cli": _entry(AVAILABLE if which("codex") else ABSENT, path=which("codex")),
    }


def detect_all(skip_slow: bool = False) -> dict:
    tools = {}
    tools.update(detect_ffmpeg())
    tools["python"] = _entry(AVAILABLE, sys.version.split()[0], sys.executable)
    tools.update({f"py_{k}": v for k, v in detect_python_modules().items()})
    models = whisper_models()
    fw_ok = tools["py_faster_whisper"]["available"] and bool(models)
    tools["faster_whisper_local"] = _entry(AVAILABLE if fw_ok else ABSENT, None, None, ["transcription"] if fw_ok else [], models=models,
                                           note="" if fw_ok else "Requiere el paquete faster-whisper y un modelo ya descargado; SCME no descarga modelos sin permiso.")
    tools["sapi_local"] = detect_sapi()
    tools["comfyui_local"] = detect_comfyui()
    tools["blender"] = _entry(ABSENT, note="omitido (--fast)") if skip_slow else detect_blender()
    tools["inkwave"] = detect_inkwave()
    tools.update(detect_node())
    tools.update(detect_desktop_apps())
    tools["gpu"] = detect_gpu()
    tools["ai_video"] = _entry(CONTRACT, note="Sin motor Text/Image-to-Video local en v1.0.0. Modelos de video encontrados en ComfyUI: "
                               + (", ".join(tools["comfyui_local"].get("video_models", [])) or "ninguno")
                               + (". InkWave incluye LTX-Video: SCME puede pedirlo con production=ai_video, pero lo ejecuta la app (no verificado)."
                                  if tools["inkwave"].get("path") and (Path(tools["inkwave"]["path"]) / "src" / "inkwave_studio" / "engines" / "ai_video").is_dir() else ""))
    tools["publication"] = _entry(CONTRACT, cost="n/a", note="Sin adaptador de publicación por diseño (R13).")
    tools["git"] = _entry(AVAILABLE if which("git") else ABSENT, path=which("git"))
    tools.update(detect_agents())
    if not skip_slow:
        from .voice_v2 import detect as detect_voice
        local = detect_voice(Path(os.getenv("SCME_VOICE_HOME") or Path.home()/".scme-voice"))
        for engine in ("piper","kokoro"):
            tools[engine] = _entry(AVAILABLE if local[engine] else ABSENT,
                capabilities=["tts"] if local[engine] else [],
                note="Pesos e imports locales. Validar síntesis." if local[engine] else local.get("note","Faltan pesos o dependencias"))
        tools["qwen"] = _entry(AVAILABLE if local.get("qwen") else ABSENT,
            capabilities=["tts"] if local.get("qwen") else [],
            note=("GPU (~5 GB VRAM libres), minutos por escena. Voces aprobadas: " + ", ".join(local.get("qwen_voices", []))
                  if local.get("qwen") else "Falta SCME_VOICE_HOME/qwen (entorno gpu y pesos)"))
    return {"schema_version": "1.0", "detected": now_iso(), "os": platform.platform(), "machine": platform.machine(), "tools": tools}


def summarize(report: dict) -> str:
    lines = [f"Detección {report['detected']} · {report['os']}"]
    for name, t in report["tools"].items():
        extra = t.get("version") or ""
        if name == "sapi_local" and t.get("voices"):
            extra = ", ".join(f"{v['name']} ({v['culture']})" for v in t["voices"])
        if name == "comfyui_local" and t.get("checkpoints"):
            extra = (extra + " ").strip() + " checkpoints: " + ", ".join(t["checkpoints"])
        if name == "faster_whisper_local" and t.get("models"):
            extra = "modelos: " + ", ".join(t["models"])
        lines.append(f"  {name:22} {t['status']:22} {extra} {('· ' + t['note']) if t.get('note') else ''}".rstrip())
    return "\n".join(lines)
