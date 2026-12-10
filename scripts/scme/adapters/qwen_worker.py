"""Proceso aislado para Qwen3-TTS. Solo recibe texto por stdin y usa pesos locales en GPU.

Se ejecuta con el entorno SCME_VOICE_HOME/qwen/gpu. No cae a CPU: sin VRAM suficiente se detiene
con un mensaje claro, porque en CPU tarda más de una hora y no termina (prueba del 4 dic 2026).
"""

import json
import os
import re
import sys
import time
from pathlib import Path

MIN_FREE_MIB = 5900


def stop(message):
    sys.stderr.write(message + "\n")
    sys.exit(3)


def main(q):
    folder = Path(q["folder"])
    cache = str(Path(q["cache"]))
    os.environ.update(
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1",
        HF_HOME=cache,
        NUMBA_CACHE_DIR=cache,
    )
    import soundfile as sf
    import torch

    if not torch.cuda.is_available():
        stop("Qwen requiere GPU con CUDA y no hay ninguna disponible.")
    free = torch.cuda.mem_get_info()[0] / 2**20
    if free < MIN_FREE_MIB:
        stop(
            f"GPU ocupada: {free:.0f} MiB libres y Qwen necesita {MIN_FREE_MIB}. "
            "Espera a que terminen ComfyUI, Ollama u otra generación y vuelve a intentarlo."
        )
    from qwen_tts import Qwen3TTSModel

    start = time.perf_counter()
    model = Qwen3TTSModel.from_pretrained(
        str(folder), device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa"
    )
    if time.perf_counter() - start > 60:
        stop("La carga de Qwen tardó más de 60 s: probablemente falta VRAM.")
    v = q["voice"]
    # Las pausas editoriales «/» con espacios se leen de corrido (así se aprobaron las voces);
    # «24/7» se conserva. Las indicaciones entre corchetes no se pronuncian.
    text = re.sub(r"\s+/\s+", " ", q["text"])
    text = re.sub(r"\s*\[[^\]]*\]\s*", " ", text).strip()
    torch.manual_seed(v["seed"])
    if v["kind"] == "custom":
        wav, sr = model.generate_custom_voice(
            text=text,
            language=v["language"],
            speaker=v["speaker"],
            instruct=v["instruction"],
            max_new_tokens=v["max_new_tokens"],
        )
    else:
        wav, sr = model.generate_voice_design(
            text=text,
            language=v["language"],
            instruct=v["instruction"],
            max_new_tokens=v["max_new_tokens"],
        )
    sf.write(q["out"], wav[0], sr, subtype="FLOAT")


if __name__ == "__main__":
    main(json.loads(sys.stdin.buffer.read().decode("utf8")))
