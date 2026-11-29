"""Adaptador ComfyUI local (API HTTP en 127.0.0.1). Costo 0; no inicia el servidor por su cuenta."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from ..detect import comfyui_url, detect_comfyui
from ..errors import SCMEError, ToolUnavailable


def _request(url, data=None, timeout=30):
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8") if data is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def workflow(prompt: str, width: int, height: int, seed: int, checkpoint: str, negative: str = "", steps: int | None = None) -> dict:
    flux = "flux" in checkpoint.lower()
    schnell = "schnell" in checkpoint.lower()
    steps = steps or (4 if schnell else 20 if flux else 25)
    cfg = 1.0 if flux else 7.0
    latent = "EmptySD3LatentImage" if flux else "EmptyLatentImage"
    return {
        "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": checkpoint}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["4", 1]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": "" if flux else negative, "clip": ["4", 1]}},
        "5": {"class_type": latent, "inputs": {"width": width, "height": height, "batch_size": 1}},
        "3": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "euler",
                                                   "scheduler": "simple" if flux else "normal", "denoise": 1.0, "model": ["4", 0],
                                                   "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["5", 0]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "scme", "images": ["8", 0]}},
    }


def generate(prompt: str, out, width: int = 864, height: int = 1536, seed: int = 1, checkpoint: str | None = None,
             negative: str = "", steps: int | None = None, timeout: int = 600) -> dict:
    info = detect_comfyui()
    if info["status"] != "disponible":
        raise ToolUnavailable(f"ComfyUI: {info['status']}. {info.get('note', '')}",
                              action="Inicia ComfyUI (si autorizas su uso) o usa recursos del usuario / composición Pillow.")
    checkpoint = checkpoint or info["checkpoints"][0]
    base = comfyui_url()
    wf = workflow(prompt, width - width % 8, height - height % 8, seed, checkpoint, negative, steps)
    queued = json.loads(_request(base + "/prompt", {"prompt": wf, "client_id": str(uuid.uuid4())}))
    pid = queued.get("prompt_id")
    if not pid:
        raise SCMEError(f"ComfyUI rechazó el flujo: {queued}", code="comfyui_rejected")
    start = time.time()
    while time.time() - start < timeout:
        hist = json.loads(_request(f"{base}/history/{pid}"))
        if pid in hist and hist[pid].get("outputs"):
            images = next(iter(hist[pid]["outputs"].values())).get("images", [])
            if not images:
                raise SCMEError("ComfyUI terminó sin imágenes.", code="comfyui_empty")
            img = images[0]
            q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img.get("type", "output")})
            data = _request(f"{base}/view?{q}", timeout=60)
            out = Path(out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            status = hist[pid].get("status", {})
            return {"path": str(out), "engine": "comfyui_local", "model": checkpoint, "seed": seed, "steps": wf["3"]["inputs"]["steps"],
                    "width": wf["5"]["inputs"]["width"], "height": wf["5"]["inputs"]["height"], "prompt": prompt,
                    "seconds": round(time.time() - start, 1), "comfy_status": status.get("status_str")}
        time.sleep(1.5)
    raise SCMEError("ComfyUI no respondió a tiempo.", code="comfyui_timeout", action="Reintenta con --resume; los recursos válidos se conservan.")
