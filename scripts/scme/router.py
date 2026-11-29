"""Model Router (M27) y sistema de fallback (T02, M21)."""
from __future__ import annotations

from pathlib import Path

from .util import load_json, now_iso, save_json

CHAINS = {
    "image": ["comfyui_local", "user_assets", "pillow", "blender"],
    "render_3d": ["blender", "pillow"],
    "image_to_video": ["ai_video", "blender", "ffmpeg_camera_move"],
    "text_to_video": ["ai_video", "blender", "ffmpeg_camera_move"],
    "tts": ["sapi_local", "recording_guide"],
    "transcription": ["faster_whisper_local", "user_text"],
    "edit_video": ["ffmpeg", "partial_package"],
    "compose": ["pillow", "partial_package"],
}

# motor de la cadena -> clave de tools.json que lo respalda
ENGINE_TOOL = {
    "comfyui_local": "comfyui_local", "pillow": "py_PIL", "blender": "blender", "ffmpeg": "ffmpeg",
    "ffmpeg_camera_move": "ffmpeg", "sapi_local": "sapi_local", "faster_whisper_local": "faster_whisper_local",
    "ai_video": "ai_video",
}
# salidas degradadas que siempre existen (no requieren motor) y qué entregan
TERMINAL = {
    "recording_guide": "guion de grabación para voz propia (sin audio generado)",
    "user_text": "texto pegado por el usuario (sin transcripción automática)",
    "partial_package": "paquete parcial con guía para editor manual (sin render)",
}
DELIVERED = {
    "ffmpeg_camera_move": "camera_move_on_still",
    "blender": "real_animation_3d",
    "pillow": "composed_graphic",
}
REMOTE_ENGINES: set[str] = set()  # v1.0.0 no trae motores remotos


def engine_status(engine: str, tools: dict, user_assets: bool = False) -> str:
    if engine == "user_assets":
        return "disponible" if user_assets else "ausente"
    if engine in TERMINAL:
        return "disponible"
    tool = tools.get("tools", tools).get(ENGINE_TOOL.get(engine, engine))
    return tool["status"] if tool else "ausente"


BLENDER_SCENES = ("voxel_build", "orbit_object", "exploded_view", "planet_system")


def route(capability: str, tools: dict, user_assets: bool = False, private: bool = False, blender_scene: str | None = None) -> dict:
    """`blender_scene`: para capacidades de video, Blender solo cuenta si hay una escena aplicable al contenido.

    Sin escena aplicable (p. ej. un dragón sobre una ciudad), Blender no es un fallback honesto y se salta.
    """
    if capability not in CHAINS:
        raise ValueError(f"Capacidad desconocida: {capability}. Opciones: {', '.join(CHAINS)}")
    chain = CHAINS[capability]
    tried = []
    for engine in chain:
        if private and engine in REMOTE_ENGINES:
            tried.append({"engine": engine, "status": "excluido_privacidad"})
            continue
        if engine == "blender" and capability in ("image_to_video", "text_to_video") and blender_scene not in BLENDER_SCENES:
            tried.append({"engine": engine, "status": "sin_escena_aplicable"})
            continue
        status = engine_status(engine, tools, user_assets)
        tried.append({"engine": engine, "status": status})
        if status == "disponible":
            degraded = engine != chain[0]
            delivered = TERMINAL.get(engine) or (DELIVERED.get(engine) if degraded else capability)
            reason = "primera opción disponible" if not degraded else (
                f"degradación: {chain[0]} → {engine} ({', '.join(t['engine'] + '=' + t['status'] for t in tried[:-1])})")
            return {"capability": capability, "engine": engine, "degraded": degraded, "delivered": delivered,
                    "cost": 0.0, "privacy": "local", "reason": reason, "tried": tried, "chain": chain,
                    "blocked": engine in TERMINAL}
    return {"capability": capability, "engine": None, "degraded": True, "delivered": None, "blocked": True,
            "reason": "cadena agotada", "tried": tried, "chain": chain}


def record(project_dir, result: dict) -> dict:
    """Guarda la ruta y, si hay degradación, la deja visible en project.json (T02)."""
    path = Path(project_dir) / "project.json"
    project = load_json(path, default={})
    project.setdefault("routes", []).append({**result, "time": now_iso()})
    if result.get("degraded"):
        project.setdefault("degradations", []).append({
            "capability": result["capability"], "requested": result["chain"][0],
            "delivered": result.get("delivered") or "nada", "engine": result.get("engine"),
            "reason": result["reason"], "time": now_iso()})
    save_json(path, project)
    return project
