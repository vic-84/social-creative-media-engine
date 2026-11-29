"""Transcripción local con faster-whisper usando solo modelos ya descargados (sin red).

El audio se decodifica con FFmpeg a PCM 16 kHz mono y se entrega como arreglo numpy, de modo que no
depende de la versión de PyAV instalada (algunas versiones no son compatibles con faster-whisper).
"""
from __future__ import annotations

import importlib.util
import subprocess

from ..detect import whisper_models
from ..errors import SCMEError, ToolUnavailable


def available(model: str = "small") -> bool:
    return importlib.util.find_spec("faster_whisper") is not None and any(m.endswith(model) for m in whisper_models())


def _decode(audio):
    import numpy as np
    from .ffmpeg import ffmpeg
    proc = subprocess.run([ffmpeg(), "-v", "error", "-i", str(audio), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                          capture_output=True, timeout=600)
    if proc.returncode != 0 or not proc.stdout:
        raise SCMEError(f"No se pudo decodificar el audio: {proc.stderr.decode('utf-8', 'replace')[-300:]}", code="decode_failed")
    return np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def transcribe(audio, model: str = "small", language: str = "es") -> dict:
    if not available(model):
        raise ToolUnavailable(f"faster-whisper o el modelo «{model}» no están disponibles localmente.",
                              action="Pega la transcripción o autoriza la descarga del modelo.")
    from faster_whisper import WhisperModel  # import diferido: dependencia opcional
    name = next(m for m in whisper_models() if m.endswith(model))
    wm = WhisperModel(f"Systran/{name}", device="cpu", compute_type="int8", local_files_only=True)
    segments, info = wm.transcribe(_decode(audio), language=language, vad_filter=False)
    segs = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()} for s in segments]
    return {"engine": "faster_whisper_local", "model": name, "language": info.language,
            "duration": round(info.duration, 2), "text": " ".join(s["text"] for s in segs).strip(), "segments": segs}
