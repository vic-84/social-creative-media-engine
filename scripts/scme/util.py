"""Utilidades comunes de SCME (solo biblioteca estándar)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[2]
VERSION = (SKILL_ROOT / "VERSION").read_text(encoding="utf-8").strip() if (SKILL_ROOT / "VERSION").exists() else "0.0.0"


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


_MISSING = object()


def load_json(path, default=_MISSING):
    """Sin `default` lanza FileNotFoundError si falta el archivo; con `default` (incluido None) lo devuelve."""
    path = Path(path)
    if not path.exists():
        if default is not _MISSING:
            return default
        raise FileNotFoundError(str(path))
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_json(path, data) -> Path:
    """Escritura atómica: un corte no deja el archivo a medias (T03/T04)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    # En Windows, antivirus o indexador pueden retener el destino un instante (WinError 5):
    # reintentos limitados (T03) antes de rendirse; el archivo anterior queda intacto.
    for attempt in range(12):
        try:
            os.replace(tmp, path)
            return path
        except PermissionError:
            if attempt == 11:
                Path(tmp).unlink(missing_ok=True)
                raise
            time.sleep(0.05 * (attempt + 1))
    return path


def sha256(path, chunk=1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def normalize(text: str) -> str:
    """Minúsculas sin acentos para comparar claves y sinónimos."""
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", text.lower()).strip()


def slugify(text: str, maxlen: int = 48) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", normalize(text)).strip("-")
    return (slug[:maxlen].strip("-")) or "pieza"


def which(name: str, candidates: list[str] | None = None) -> str | None:
    """Busca en PATH y luego en rutas candidatas (globs absolutos construidos en tiempo de ejecución)."""
    found = shutil.which(name)
    if found:
        return found
    for pattern in candidates or []:
        p = Path(pattern)
        anchor = Path(p.anchor) if p.anchor else Path.cwd()
        relative = str(p.relative_to(p.anchor)) if p.anchor else pattern
        for candidate in sorted(anchor.glob(relative), reverse=True):
            if candidate.is_file():
                return str(candidate)
    return None


def run(cmd: list, timeout: int = 600, cwd=None, env=None, input_text: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=timeout, cwd=cwd, env=env, input=input_text,
    )


def rel(path, root) -> str:
    """Ruta relativa con barras normales; nunca rutas absolutas en manifest ni log."""
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return Path(path).name


def word_count(text: str) -> int:
    clean = re.sub(r"\[[^\]]*\]", " ", text or "").replace("/", " ")
    return len([w for w in clean.split() if re.search(r"\w", w)])
