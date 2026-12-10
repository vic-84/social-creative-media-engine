"""Procesamiento local a 48 kHz. Los controles numéricos se validan antes de FFmpeg."""

import json
import math
import re

from .adapters.ffmpeg import _run, ffmpeg

DEFAULTS = {
    "lufs": -16,
    "tp": -2,
    "highpass": 70,
    "presence": 1,
    "ratio": 2,
    "deess": 0.15,
    "noise": "off",
    "music_db": -18,
    "duck": 6,
    "attack": 15,
    "release": 350,
}
LIMITS = {
    "lufs": (-24, -12),
    "tp": (-6, -1),
    "highpass": (20, 180),
    "presence": (-6, 6),
    "ratio": (1, 8),
    "deess": (0, 1),
    "music_db": (-60, 0),
    "duck": (1, 20),
    "attack": (1, 100),
    "release": (50, 1500),
}


def number(x, low, high):
    if type(x) not in (float, int) or not low <= x <= high:
        raise ValueError(f"Valor fuera de rango {low} a {high}")
    return x


def settings(cfg):
    s = {k: cfg.get(k, v) for k, v in DEFAULTS.items()}
    for k, bounds in LIMITS.items():
        number(s[k], *bounds)
    if s["noise"] not in ("off", "light", "deep"):
        raise ValueError("noise debe ser off, light o deep tras escuchar la toma")
    return s


def ff(*args):
    return _run(
        [ffmpeg(), "-nostdin", "-hide_banner", "-nostats", "-y", *map(str, args)]
    )


def measure(path, s):
    norm = f"loudnorm=I={s['lufs']}:TP={s['tp']}:LRA=7"
    log = ff("-i", path, "-af", norm + ":print_format=json", "-f", "null", "-").stderr
    data = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', log)[-1])
    if not all(
        math.isfinite(float(x))
        for k, x in data.items()
        if k.startswith("input_") or k == "target_offset"
    ):
        raise ValueError("Audio silencioso o insuficiente para medir LUFS")
    return data


def normalize(src, dst, s):
    m = measure(src, s)
    f = (
        f"loudnorm=I={s['lufs']}:TP={s['tp']}:LRA=7:linear=true"
        f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
        f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
        f":offset={m['target_offset']}"
    )
    ff("-i", src, "-af", f, "-ar", 48000, "-ac", 2, "-c:a", "pcm_s24le", dst)


def deep_filter(src, home):
    import os
    import subprocess

    from .errors import ToolUnavailable

    exe = home / ("deep-filter.exe" if os.name == "nt" else "deep-filter")
    if not exe.is_file():
        raise ToolUnavailable(
            "DeepFilterNet ausente. Usa light solo si aceptas cambiar de filtro."
        )
    mono = src.with_name("mono-" + src.name)
    folder = src.parent / "filtered"
    folder.mkdir(exist_ok=True)
    ff("-i", src, "-ar", 48000, "-ac", 1, "-c:a", "pcm_s16le", mono)
    result = subprocess.run(
        [str(exe), "-D", "-a", "12", "-o", str(folder), str(mono)],
        cwd=src.parent,
        check=False,
        capture_output=True,
        timeout=600,
    )
    if result.returncode or not (folder / mono.name).is_file():
        raise ToolUnavailable("Falló DeepFilterNet. Se conserva la toma.")
    return folder / mono.name


def enhance(src, tmp, dst, s):
    filters = ["aresample=48000", f"highpass=f={s['highpass']}"]
    if s["noise"] == "light":
        filters.append("afftdn=nr=8:nf=-40")
    filters.extend(
        [
            f"equalizer=f=3200:t=q:w=1:g={s['presence']}",
            f"acompressor=threshold=0.125:ratio={s['ratio']}:attack=12:release=150",
        ]
    )
    if s["deess"]:
        filters.append(f"deesser=i={s['deess']}:m=0.35:f=0.5")
    ff("-i", src, "-af", ",".join(filters), "-ac", 2, "-c:a", "pcm_f32le", tmp)
    normalize(tmp, dst, s)


def mix(out, scenes, music, effects, s):
    total = sum(x["seconds"] for x in scenes)
    args, graph, tracks = [], [], ["speech"]
    stereo = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    for i, x in enumerate(scenes):
        args.extend(["-i", out / f"scene-{x['n']:02d}.wav"])
        graph.append(
            f"[{i}:a]{stereo},apad,atrim=duration={x['seconds']},asetpts=PTS-STARTPTS[v{i}]"
        )
    count = len(scenes)
    graph.append(
        "".join(f"[v{i}]" for i in range(count)) + f"concat=n={count}:v=0:a=1[voice]"
    )
    if music:
        args.extend(["-stream_loop", "-1", "-i", music])
        graph.extend(
            [
                "[voice]asplit=2[speech][key]",
                f"[{count}:a]{stereo},atrim=duration={total},volume={s['music_db']}dB[bed]",
                f"[bed][key]sidechaincompress=threshold=0.025:ratio={s['duck']}:attack={s['attack']}:release={s['release']}[ducked]",
            ]
        )
        tracks.append("ducked")
        count += 1
    else:
        graph.append("[voice]anull[speech]")
    for i, e in enumerate(effects):
        at = number(e["at"], 0, total - 0.001)
        gain = number(e.get("gain_db", -12), -60, 0)
        args.extend(["-i", e["file"]])
        graph.append(
            f"[{count + i}:a]{stereo},volume={gain}dB,adelay={round(at * 1000)}:all=1[fx{i}]"
        )
        tracks.append(f"fx{i}")
    graph.append(
        "".join(f"[{t}]" for t in tracks)
        + f"amix=inputs={len(tracks)}:duration=first:normalize=0[m]"
    )
    tmp = out / "mix-float.wav"
    ff(
        *args,
        "-filter_complex",
        ";".join(graph),
        "-map",
        "[m]",
        "-c:a",
        "pcm_f32le",
        tmp,
    )
    normalize(tmp, out / "master.wav", s)
    ff(
        "-i",
        out / "master.wav",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "192k",
        out / "master.mp3",
    )
    result = {}
    for name in ("master.wav", "master.mp3"):
        m = measure(out / name, s)
        i, tp = float(m["input_i"]), float(m["input_tp"])
        result[name] = {
            "lufs": i,
            "true_peak": tp,
            "ok": abs(i - s["lufs"]) <= 1 and tp <= s["tp"] + 0.05,
        }
    return result
