"""Adaptador FFmpeg/FFprobe: montaje, movimiento de cámara sobre imagen, análisis de audio."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from ..errors import SCMEError, ToolUnavailable
from ..util import run, which

W, H, FPS = 1080, 1920, 30
VIDEO_ARGS = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20", "-r", str(FPS)]
AUDIO_ARGS = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def ffmpeg() -> str:
    path = os.environ.get("SCME_FFMPEG") or which("ffmpeg")
    if not path:
        raise ToolUnavailable("FFmpeg no está disponible.", action="Entrega paquete parcial o instala FFmpeg con autorización del usuario.")
    return path


def ffprobe() -> str:
    path = os.environ.get("SCME_FFPROBE") or which("ffprobe")
    if not path:
        raise ToolUnavailable("FFprobe no está disponible.", action="Sin FFprobe la duración queda para revisión humana.")
    return path


def _run(cmd, timeout=900):
    out = run(cmd, timeout=timeout)
    if out.returncode != 0:
        tail = "\n".join((out.stderr or "").strip().splitlines()[-6:])
        raise SCMEError(f"FFmpeg falló: {tail}", action="Revisa el recurso de entrada y el log de producción.", code="ffmpeg_failed")
    return out


def probe(path) -> dict:
    out = _run([ffprobe(), "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)], timeout=120)
    return json.loads(out.stdout)


def media_info(path) -> dict:
    data = probe(path)
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    audio = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fps = None
    if video and video.get("avg_frame_rate", "0/0") != "0/0":
        num, den = video["avg_frame_rate"].split("/")
        fps = round(float(num) / float(den), 3) if float(den) else None
    return {"duration": float(data.get("format", {}).get("duration") or 0), "width": video.get("width") if video else None,
            "height": video.get("height") if video else None, "fps": fps, "vcodec": video.get("codec_name") if video else None,
            "has_audio": audio is not None, "acodec": audio.get("codec_name") if audio else None,
            "frames": int(video["nb_frames"]) if video and str(video.get("nb_frames", "")).isdigit() else None,
            "format": data.get("format", {}).get("format_name")}


def _cover(w=W, h=H):
    return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"


def _audio_inputs(audio, seconds):
    if audio:
        return ["-i", str(audio)], ["-af", f"apad,atrim=0:{seconds}"]
    return ["-f", "lavfi", "-t", str(seconds), "-i", "anullsrc=r=48000:cl=stereo"], []


def camera_move_clip(image, out, seconds: int, motion: str = "zoom_in", audio=None, w=W, h=H, fps=FPS) -> Path:
    """Movimiento de cámara sobre imagen fija (Ken Burns / paneo / plano fijo). Es camera_move, no animación real."""
    frames = int(seconds * fps)
    big_w, big_h = w * 2, h * 2
    zoom = {
        "zoom_in": ("min(1+0.15*on/{N},1.15)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
        "zoom_out": ("max(1.15-0.15*on/{N},1)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
        "pan_left": ("1.12", "(iw-iw/zoom)*(1-on/{N})", "ih/2-(ih/zoom/2)"),
        "pan_right": ("1.12", "(iw-iw/zoom)*on/{N}", "ih/2-(ih/zoom/2)"),
    }
    a_in, a_filter = _audio_inputs(audio, seconds)
    if motion == "still":
        vf = _cover(w, h)
        cmd = [ffmpeg(), "-y", "-loop", "1", "-t", str(seconds), "-i", str(image), *a_in, "-vf", vf]
    elif motion in zoom:
        z, x, y = (part.format(N=frames) for part in zoom[motion])
        vf = f"{_cover(big_w, big_h)},zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={fps}"
        cmd = [ffmpeg(), "-y", "-i", str(image), *a_in, "-vf", vf]
    else:
        raise SCMEError(f"Movimiento {motion} no soportado por el adaptador FFmpeg.", code="unsupported_motion")
    cmd += ["-map", "0:v", "-map", "1:a", *a_filter, "-t", str(seconds), *VIDEO_ARGS, *AUDIO_ARGS, "-shortest", str(out)]
    _run(cmd)
    return Path(out)


def video_clip(src, out, seconds: int, audio=None, keep_source_audio=False, w=W, h=H, fps=FPS) -> Path:
    """Recorta o repite un clip real (cámara, Blender, IA) a la duración de la escena, en 9:16."""
    vf = f"{_cover(w, h)},fps={fps}"
    if audio:
        cmd = [ffmpeg(), "-y", "-stream_loop", "-1", "-i", str(src), "-i", str(audio), "-vf", vf,
               "-map", "0:v", "-map", "1:a", "-af", f"apad,atrim=0:{seconds}"]
    elif keep_source_audio and media_info(src)["has_audio"]:
        cmd = [ffmpeg(), "-y", "-stream_loop", "-1", "-i", str(src), "-vf", vf, "-map", "0:v", "-map", "0:a"]
    else:
        cmd = [ffmpeg(), "-y", "-stream_loop", "-1", "-i", str(src), "-f", "lavfi", "-t", str(seconds), "-i",
               "anullsrc=r=48000:cl=stereo", "-vf", vf, "-map", "0:v", "-map", "1:a"]
    cmd += ["-t", str(seconds), *VIDEO_ARGS, *AUDIO_ARGS, str(out)]
    _run(cmd)
    return Path(out)


def image_sequence(pattern, out, fps: int = 8, w=W, h=H) -> Path:
    """Stop motion o frames de render: pattern estilo frame_%04d.png."""
    _run([ffmpeg(), "-y", "-framerate", str(fps), "-i", str(pattern), "-vf", f"{_cover(w, h)},fps={FPS}",
          *VIDEO_ARGS, "-an", str(out)])
    return Path(out)


def concat(clips: list, out, normalize_audio: bool = True) -> Path:
    out = Path(out)
    listing = out.parent / f".{out.stem}.concat.txt"
    listing.write_text("".join(f"file '{Path(c).resolve().as_posix()}'\n" for c in clips), encoding="utf-8")
    joined = out.with_name(out.stem + ".joined.mp4") if normalize_audio else out
    _run([ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined)])
    if normalize_audio:
        _run([ffmpeg(), "-y", "-i", str(joined), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", *AUDIO_ARGS,
              "-movflags", "+faststart", str(out)])
        joined.unlink(missing_ok=True)
    listing.unlink(missing_ok=True)
    return out


def volumedetect(path) -> dict:
    out = run([ffmpeg(), "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], timeout=300)
    text = out.stderr or ""
    mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", text)
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", text)
    return {"mean_db": float(mean.group(1)) if mean else None, "peak_db": float(peak.group(1)) if peak else None}


def silencedetect(path, noise_db: int = -35, min_seconds: float = 0.6) -> list[dict]:
    out = run([ffmpeg(), "-hide_banner", "-i", str(path), "-af", f"silencedetect=noise={noise_db}dB:d={min_seconds}", "-f", "null", "-"], timeout=300)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", out.stderr or "")]
    ends = re.findall(r"silence_end: (-?[\d.]+) \| silence_duration: ([\d.]+)", out.stderr or "")
    result = []
    for i, start in enumerate(starts):
        end, dur = (float(ends[i][0]), float(ends[i][1])) if i < len(ends) else (None, None)
        result.append({"start": round(max(start, 0), 3), "end": end, "duration": dur})
    return result


def extract_frame(video, seconds: float, out) -> Path:
    _run([ffmpeg(), "-y", "-ss", str(seconds), "-i", str(video), "-frames:v", "1", str(out)], timeout=120)
    return Path(out)


def burn_subtitles(video, srt, out) -> Path:
    """Quema subtítulos dentro del margen seguro inferior (MarginV en píxeles de la resolución de referencia)."""
    style = "FontName=Montserrat,FontSize=13,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=1,Outline=2,Shadow=0,MarginV=110"
    srt_arg = Path(srt).resolve().as_posix().replace(":", r"\:")
    _run([ffmpeg(), "-y", "-i", str(video), "-vf", f"subtitles='{srt_arg}':force_style='{style}'", *VIDEO_ARGS, "-c:a", "copy", str(out)])
    return Path(out)
