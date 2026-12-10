"""Voz sintética genérica local con Windows SAPI (System.Speech). No imita a ninguna persona."""
from __future__ import annotations

import os
import re
import tempfile
import wave
from pathlib import Path
from xml.sax.saxutils import escape

from ..errors import SCMEError, ToolUnavailable
from ..util import run

DEFAULT_VOICE = {"es-MX": "Microsoft Sabina Desktop", "es-ES": "Microsoft Helena Desktop", "en-US": "Microsoft Zira Desktop"}
PITCH = {"default": None, "x-low": "x-low", "low": "low", "medium": "medium", "high": "high", "x-high": "x-high"}

PS_SCRIPT = r"""
param([string]$SsmlPath, [string]$OutPath, [string]$Voice, [int]$Rate, [int]$Volume)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
if ($Voice) { $s.SelectVoice($Voice) }
$s.Rate = $Rate
$s.Volume = $Volume
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(44100, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
$s.SetOutputToWaveFile($OutPath, $fmt)
$ssml = [System.IO.File]::ReadAllText($SsmlPath, [System.Text.Encoding]::UTF8)
$s.SpeakSsml($ssml)
$s.SetOutputToNull()
$s.Dispose()
Write-Output "OK"
"""


def available() -> bool:
    return os.name == "nt"


def to_ssml(text: str, lang: str = "es-MX", pitch: str = "default", pause_ms: int = 400) -> str:
    """'/' marca pausa; [acción] no se lee y deja un silencio un poco mayor."""
    parts = re.split(r"(\[[^\]]*\]|/)", text or "")
    body = []
    for part in parts:
        if part == "/":
            body.append(f'<break time="{pause_ms}ms"/>')
        elif part.startswith("[") and part.endswith("]"):
            body.append(f'<break time="{pause_ms + 300}ms"/>')
        elif part.strip():
            body.append(escape(part.strip()))
    inner = " ".join(body)
    p = PITCH.get(pitch)
    if p:
        inner = f'<prosody pitch="{p}">{inner}</prosody>'
    return f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="{lang}">{inner}</speak>'


def wav_duration(path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def synthesize(text: str, out, voice: str | None = None, lang: str = "es-MX", rate: int = 0, volume: int = 100, pitch: str = "default", pause_ms: int = 400) -> dict:
    if not available():
        raise ToolUnavailable("SAPI solo está disponible en Windows.", action="Usa voz propia (guía GRABAR.md) u otro motor autorizado.")
    out = Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    voice = voice or DEFAULT_VOICE.get(lang, "")
    rate = max(-10, min(10, int(rate)))
    volume = max(0, min(100, int(volume)))
    with tempfile.TemporaryDirectory() as tmp:
        ssml_path = Path(tmp) / "text.ssml"
        ssml_path.write_text(to_ssml(text, lang, pitch, pause_ms), encoding="utf-8")
        ps1 = Path(tmp) / "tts.ps1"
        ps1.write_text(PS_SCRIPT, encoding="utf-8-sig")
        res = run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(ps1),
                   "-SsmlPath", str(ssml_path), "-OutPath", str(out), "-Voice", voice, "-Rate", str(rate), "-Volume", str(volume)], timeout=300)
        if res.returncode != 0 or not out.is_file() or out.stat().st_size < 1000:
            raise SCMEError(f"SAPI no generó audio: {(res.stderr or res.stdout).strip()[-400:]}", code="tts_failed",
                            action="Comprueba el nombre de la voz con `scme.py detect`.")
    return {"path": str(out), "voice": voice, "lang": lang, "rate": rate, "volume": volume, "pitch": pitch,
            "duration": round(wav_duration(out), 3), "engine": "sapi_local", "origin": "sintetica_generica"}
