"""Voice Quality Engine (M41): mediciones objetivas; naturalidad y pronunciación quedan para escucha humana."""
from __future__ import annotations

import wave
from pathlib import Path

from .errors import ToolUnavailable
from .util import normalize, word_count


def quality(audio, text: str | None = None, seconds: float | None = None, transcript: str | None = None) -> dict:
    audio = Path(audio)
    report = {"file": audio.name, "issues": [], "human_review": ["naturalidad y entonación", "pronunciación de nombres y términos técnicos"]}
    try:
        from .adapters import ffmpeg as ff
        info = ff.media_info(audio)
        report["duration"] = round(info["duration"], 3)
        report.update(ff.volumedetect(audio))
        report["silences"] = ff.silencedetect(audio, -35, 0.6)
    except ToolUnavailable:
        if audio.suffix.lower() == ".wav":
            with wave.open(str(audio), "rb") as w:
                report["duration"] = round(w.getnframes() / w.getframerate(), 3)
        report["human_review"].append("niveles y silencios (sin FFmpeg)")
    dur = report.get("duration") or 0
    if report.get("peak_db") is not None and report["peak_db"] > -1.0:
        report["issues"].append(f"Pico de {report['peak_db']} dBFS: posible saturación.")
    if report.get("mean_db") is not None and report["mean_db"] < -35:
        report["issues"].append(f"Nivel medio muy bajo ({report['mean_db']} dB).")
    long_sil = [s for s in report.get("silences", []) if s.get("duration") and s["duration"] > 2.0]
    if long_sil:
        report["issues"].append(f"{len(long_sil)} silencio(s) mayores a 2 s; verifica que estén marcados en el guion.")
    if text:
        words = word_count(text)
        report["words"] = words
        report["words_per_second"] = round(words / dur, 2) if dur else None
        if dur and words / dur > 3:
            report["issues"].append(f"Ritmo de {words / dur:.1f} palabras/s: demasiado rápido.")
    if seconds:
        report["fits_scene"] = dur <= seconds + 0.25
        if not report["fits_scene"]:
            report["issues"].append(f"Dura {dur:.2f} s y la escena {seconds} s.")
    if text and transcript:
        expected = [normalize(w) for w in text.replace("/", " ").split() if w.strip("[]")]
        heard = set(normalize(transcript).replace(",", " ").replace(".", " ").split())
        found = sum(1 for w in expected if w.strip(".,¿?¡!«»") in heard)
        report["transcript_match"] = round(found / max(1, len(expected)), 2)
        if report["transcript_match"] < 0.8:
            report["issues"].append(f"Solo {report['transcript_match']:.0%} de las palabras esperadas aparecen en la transcripción.")
    report["ok"] = not report["issues"]
    return report
