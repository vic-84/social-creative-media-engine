"""Registro de producción en JSONL sin secretos (T09)."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .util import now_iso

SECRET_KEYS = re.compile(r"(api[_-]?key|token|secret|password|passwd|authorization|cookie|credential|private[_-]?key)", re.I)
SECRET_VALUES = [
    re.compile(r"sk-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)bearer\s+[A-Za-z0-9\-\._~\+/]+=*"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"hf_[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
]


def _home_variants():
    home = str(Path.home())
    return {home, home.replace("\\", "/"), home.replace("\\", "\\\\")}


def redact(value):
    """Quita secretos y la ruta del perfil del usuario de cualquier estructura."""
    if isinstance(value, dict):
        return {k: ("[REDACTADO]" if SECRET_KEYS.search(str(k)) else redact(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(v) for v in value]
    if isinstance(value, str):
        out = value
        for pattern in SECRET_VALUES:
            out = pattern.sub("[REDACTADO]", out)
        for home in sorted(_home_variants(), key=len, reverse=True):
            if home and len(home) > 3:
                out = out.replace(home, "~")
        return out
    return value


class ProductionLogger:
    def __init__(self, project_dir):
        self.path = Path(project_dir) / "logs" / "production.jsonl"

    def log(self, event: str, **data):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        record = {"time": now_iso(), "event": event, **redact(data)}
        with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def read(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]


def null_log(*_args, **_kw):
    return None


if os.environ.get("SCME_DEBUG"):
    def debug(*args):
        print("[scme]", *args)
else:
    def debug(*_args):
        return None
