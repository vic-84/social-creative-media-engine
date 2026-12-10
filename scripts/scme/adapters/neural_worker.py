"""Proceso aislado. Solo recibe texto por stdin y usa pesos locales."""

import importlib.util
import json
import os
import re
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["ONNX_PROVIDER"] = "CPUExecutionProvider"


def inventory(folder):
    files = {
        "piper": ["es_MX-ald-medium.onnx", "es_MX-ald-medium.onnx.json"],
        "kokoro": ["kokoro-v1.0.onnx", "voices-v1.0.bin"],
    }
    return {
        k: all((folder / f).is_file() for f in names)
        and all(
            importlib.util.find_spec(m) is not None
            for m in (
                "numpy",
                "soundfile",
                "onnxruntime",
                {"piper": "piper", "kokoro": "kokoro_onnx"}[k],
            )
        )
        for k, names in files.items()
    }


def synth(q, folder):
    import numpy as np
    import soundfile as sf

    speed = q["speed"]
    if q["engine"] == "piper":
        from piper import PiperVoice, SynthesisConfig

        model = PiperVoice.load(str(folder / "es_MX-ald-medium.onnx"), use_cuda=False)
        sr = model.config.sample_rate
        cfg = SynthesisConfig(length_scale=1 / speed)

        def speak(text):
            return np.concatenate(
                [a.audio_float_array for a in model.synthesize(text, syn_config=cfg)]
            )
    else:
        from kokoro_onnx import Kokoro

        model = Kokoro(
            str(folder / "kokoro-v1.0.onnx"), str(folder / "voices-v1.0.bin")
        )
        sr = 24000
        if q["voice"] not in ("ef_dora", "em_alex", "em_santa"):
            raise ValueError("Voz genérica de español no admitida")

        def speak(text):
            samples, rate = model.create(text, voice=q["voice"], speed=speed, lang="es")
            if rate != sr:
                raise ValueError("Frecuencia inesperada")
            return samples

    audio = []
    for part in re.split(r"(\[[^\]]*\]|/)", q["text"]):
        if not part.strip():
            continue
        if part == "/" or part.startswith("["):
            audio.append(
                np.zeros(
                    round(sr * (q["pause_ms"] + (300 if part != "/" else 0)) / 1000)
                )
            )
        else:
            audio.append(speak(part.strip()))
    sf.write(q["out"], np.concatenate(audio), sr, subtype="FLOAT")


if __name__ == "__main__":
    q = json.loads(sys.stdin.buffer.read().decode("utf8"))
    folder = Path(q["models"])
    if q["engine"] == "detect":
        status = inventory(folder)
        for engine, module in (("piper", "piper"), ("kokoro", "kokoro_onnx")):
            if status[engine]:
                try:
                    for name in ("numpy", "soundfile", "onnxruntime", module):
                        __import__(name)
                except (ImportError, OSError, RuntimeError, ValueError):
                    status[engine] = False
        print(json.dumps(status))
    else:
        synth(q, folder)
