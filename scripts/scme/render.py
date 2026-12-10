"""Producción audiovisual (M07): montaje por escena con checkpoints, SRT y exportación verificable."""
from __future__ import annotations

import re
import hashlib
import json
from pathlib import Path

from . import styles
from .adapters import ffmpeg as ff
from .assets import Manifest
from .checkpoint import Checkpoint
from .errors import SCMEError, ToolUnavailable, ValidationFailed
from .logger import ProductionLogger
from .util import load_json, save_json, slugify, sha256

VIDEO_EXT = {".mp4", ".mov", ".m4v"}


def _srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", text or "").replace("/", " ")).strip()


def write_srt(plan: dict, out) -> tuple[Path, int]:
    t, blocks = 0.0, []
    for s in plan["scenes"]:
        text = clean_text(s.get("narration", ""))
        if text:
            blocks.append(f"{len(blocks) + 1}\n{_srt_time(t)} --> {_srt_time(t + s['seconds'] - 0.05)}\n{text}\n")
        t += s["seconds"]
    Path(out).write_text("\n".join(blocks), encoding="utf-8")
    return Path(out), len(blocks)


def ffmpeg_motion(scene: dict) -> str:
    m = scene.get("motion") or {}
    param = (m.get("params") or {}).get("motion")
    if m.get("technique") == "sin_animacion":
        return "still"
    return param if param in ("zoom_in", "zoom_out", "pan_left", "pan_right", "still") else "zoom_in"


def fit_to_audio(project_dir, margin: float = 0.3) -> dict:
    """M04: mide cada narración real y sube los segundos de escena (enteros) que no alcanzan. Nunca acelera ni recorta la voz."""
    import math
    from .versioning import snapshot
    from .util import now_iso
    root = Path(project_dir)
    plan = load_json(root / "plan.json")
    changes, measured = [], []
    for s in plan["scenes"]:
        audio = root / "audio" / f"scene-{s['n']:02d}.wav"
        if not audio.is_file():
            continue
        dur = ff.media_info(audio)["duration"]
        need = max(4, math.ceil(dur + margin))
        measured.append({"scene": s["n"], "audio_seconds": round(dur, 2), "scene_seconds": s["seconds"]})
        if need > s["seconds"]:
            if need > 30 and not s.get("long_scene_reason"):
                raise ValidationFailed(f"Escena {s['n']}: la narración ({dur:.1f} s) pide {need} s; más de 30 s requiere long_scene_reason o dividir la escena.",
                                       action="Divide la escena en dos o acorta la narración.")
            changes.append({"scene": s["n"], "from": s["seconds"], "to": need, "audio_seconds": round(dur, 2)})
    if changes:
        snapshot(root, "plan.json", "antes de ajustar escenas a la narración medida")
        for c in changes:
            next(s for s in plan["scenes"] if s["n"] == c["scene"])["seconds"] = c["to"]
        old = plan["duration"]
        plan["duration"] = sum(s["seconds"] for s in plan["scenes"])
        save_json(root / "plan.json", plan)
        project = load_json(root / "project.json", default={})
        project.setdefault("decisions", []).append({"parametro": "duracion", "valor": plan["duration"], "origen": "medido",
                                                    "motivo": f"Narración real más larga que la estimación (~2 palabras/s); {old} s → {plan['duration']} s.",
                                                    "time": now_iso(), "changes": changes})
        save_json(root / "project.json", project)
        ProductionLogger(root).log("fit_to_audio", changes=changes, old_duration=old, new_duration=plan["duration"])
    return {"changes": changes, "measured": measured, "duration": plan["duration"]}


def render_reel(project_dir, resume: bool = True, stop_after: int | None = None, burn_subs: bool = False) -> dict:
    root = Path(project_dir)
    plan = load_json(root / "plan.json")
    project = load_json(root / "project.json", default={})
    manifest, ck, log = Manifest(root), Checkpoint(root), ProductionLogger(root)
    try:
        ff.ffmpeg()
    except ToolUnavailable as exc:
        project["status"] = "paquete_parcial"
        project.setdefault("degradations", []).append({"capability": "edit_video", "requested": "ffmpeg", "delivered": "partial_package", "reason": str(exc)})
        save_json(root / "project.json", project)
        log.log("render_blocked", reason=str(exc))
        raise
    ck.stage("render", "running")
    log.log("render_start", scenes=len(plan["scenes"]), resume=resume)
    clips, reused, rendered = [], [], []
    for idx, s in enumerate(plan["scenes"], 1):
        key, out = f"scene-{s['n']:02d}", root / "renders" / f"scene-{s['n']:02d}.mp4"
        asset = manifest.for_scene(s["n"])
        if not asset:
            ck.failed(key, "sin recurso visual")
            raise ValidationFailed(f"La escena {s['n']} no tiene recurso visual en el manifest.",
                                   action="Agrega el archivo con `scme.py asset add` o genera la imagen.")
        src = root / asset["path"]
        audio = root / "audio" / f"scene-{s['n']:02d}.wav"
        audio = audio if audio.is_file() else None
        inputs = hashlib.sha256(json.dumps([s,sha256(src),sha256(audio) if audio else None],sort_keys=True).encode()).hexdigest()
        if resume and ck.is_valid(key) and ck.data["items"][key].get("inputs")==inputs:
            reused.append(key)
            clips.append(out)
            log.log("scene_reused", scene=s["n"], reason="entradas y salida verificadas")
            continue
        if audio:
            dur = ff.media_info(audio)["duration"]
            if dur > s["seconds"] + 0.25:
                ck.failed(key, f"narración de {dur:.2f} s no cabe en {s['seconds']} s")
                raise ValidationFailed(f"Escena {s['n']}: la narración dura {dur:.2f} s y la escena {s['seconds']} s.",
                                       action="Sube los segundos de la escena (entero) o acorta la narración; no se recorta la voz.")
        technique = (s.get("motion") or {}).get("technique", "ken_burns")
        tech = styles.find_animation(technique) or {}
        try:
            if src.suffix.lower() in VIDEO_EXT:
                ff.video_clip(src, out, s["seconds"], audio=audio, keep_source_audio=bool(s.get("keep_source_audio")))
                kind = asset.get("motion_kind") or "clip"
            else:
                motion = ffmpeg_motion(s)
                ff.camera_move_clip(src, out, s["seconds"], motion=motion, audio=audio)
                kind = "camera_move_on_still" if motion != "still" else "still"
                if tech.get("kind") == "real_animation":
                    deg = {"capability": "animation", "requested": technique, "delivered": kind, "scene": s["n"],
                           "reason": "Solo hay imagen fija para esta escena; se aplicó movimiento de cámara, no animación real."}
                    project.setdefault("degradations", []).append(deg)
                    save_json(root / "project.json", project)
                    log.log("degradation", **deg)
        except SCMEError as exc:
            ck.failed(key, str(exc))
            log.log("scene_failed", scene=s["n"], error=str(exc))
            raise
        ck.done(key, out, inputs=inputs, seconds=s["seconds"], kind=kind, source=asset["path"], audio=bool(audio))
        manifest.register(out, role="scene_clip", scene=s["n"], origin="render", license="derivado", permission="propio", engine="ffmpeg", motion_kind=kind)
        rendered.append(key)
        clips.append(out)
        log.log("scene_rendered", scene=s["n"], kind=kind, seconds=s["seconds"])
        if stop_after and idx == stop_after:
            ck.stage("render", "failed", note=f"interrumpido tras la escena {idx}")
            raise SCMEError(f"Interrupción simulada tras la escena {idx}.", code="interrupted", action="Reanuda con render-reel (reanuda por defecto).")
    slug = slugify(plan["title"])
    srt, blocks = write_srt(plan, root / "deliverables" / f"{slug}.srt")
    final = ff.concat(clips, root / "deliverables" / f"{slug}.mp4")
    if burn_subs:
        burned = ff.burn_subtitles(final, srt, root / "deliverables" / f"{slug}-subtitulado.mp4")
        manifest.register(burned, role="final_subtitulado", origin="render", license="derivado", permission="propio", engine="ffmpeg")
    manifest.register(srt, role="subtitles", origin="render", license="derivado", permission="propio")
    entry = manifest.register(final, role="final", origin="render", license="derivado", permission="propio", engine="ffmpeg")
    ck.done("final", final)
    ck.stage("render", "done")
    info = ff.media_info(final)
    log.log("render_done", file=entry["path"], duration=info["duration"], width=info["width"], height=info["height"])
    return {"final": entry["path"], "srt": srt.relative_to(root).as_posix(),
            "srt_blocks": blocks, "reused": reused, "rendered": rendered, "media": info}
