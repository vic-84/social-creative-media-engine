"""Empaquetado del proyecto y de la skill con control de privacidad (R11, RV6, RV7)."""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

from .errors import PrivacyViolation
from .util import SKILL_ROOT, VERSION, sha256

EXCLUDE_DIRS = {"__pycache__", ".git", ".scme-private", "results", "node_modules", ".pytest_cache"}
AUDIO = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma"}
SECRET_FILES = re.compile(r"(^\.env(\..*)?$|\.pem$|\.key$|^id_rsa|credentials.*\.json$|^auth\.json$|\.p12$|\.pfx$)", re.I)
SECRET_TEXT = [re.compile(p) for p in (r"sk-[A-Za-z0-9_\-]{20,}", r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]{30,}", r"hf_[A-Za-z0-9]{30,}",
                                       r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"xox[baprs]-[A-Za-z0-9-]{10,}")]
ABS_PATH = [re.compile(p) for p in (r"[A-Za-z]:\\\\?Users\\\\?[A-Za-z]", r"[A-Za-z]:/Users/[A-Za-z]", r"/Users/[a-z][a-z0-9_-]+/", r"/home/[a-z][a-z0-9_-]+/")]
TEXT_EXT = {".md", ".py", ".json", ".txt", ".csv", ".yaml", ".yml", ".html", ".js", ".toml", ".cfg", ".ini", ""}
PRIVATE_NAMES = {"consent.json", "voice-profile.json", "feedback.jsonl", "brand.json"}


def scan(base: Path, files: list[Path]) -> list[dict]:
    findings = []
    for p in files:
        relp = p.relative_to(base).as_posix()
        in_schema = relp.startswith("private-data-schema/")
        if p.suffix.lower() in AUDIO:
            findings.append({"file": relp, "issue": "audio en el paquete (posible voz privada)"})
        if SECRET_FILES.search(p.name):
            findings.append({"file": relp, "issue": "archivo de credenciales"})
        if p.name in PRIVATE_NAMES and not in_schema:
            findings.append({"file": relp, "issue": "dato privado (perfil/consentimiento/marca)"})
        if p.suffix.lower() in TEXT_EXT and p.stat().st_size < 5_000_000:
            text = p.read_text(encoding="utf-8", errors="ignore")
            for pat in SECRET_TEXT:
                if pat.search(text):
                    findings.append({"file": relp, "issue": f"posible secreto ({pat.pattern[:18]}…)"})
            for pat in ABS_PATH:
                if pat.search(text):
                    findings.append({"file": relp, "issue": "ruta absoluta de usuario"})
                    break
    return findings


def skill_files(skill_dir=SKILL_ROOT) -> list[Path]:
    base = Path(skill_dir)
    return sorted(p for p in base.rglob("*") if p.is_file() and not (set(p.relative_to(base).parts) & EXCLUDE_DIRS) and p.suffix != ".pyc")


def package_skill(out_dir, skill_dir=SKILL_ROOT, allow_findings: bool = False) -> dict:
    base = Path(skill_dir)
    files = skill_files(base)
    findings = scan(base, files)
    if findings and not allow_findings:
        raise PrivacyViolation(f"El paquete contiene {len(findings)} elemento(s) no distribuibles.", action="Revisa los hallazgos.", details={"findings": findings})
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    zpath = out_dir / f"social-creative-media-engine-{VERSION}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, f"social-creative-media-engine/{p.relative_to(base).as_posix()}")
    return {"zip": str(zpath), "files": len(files), "sha256": sha256(zpath), "findings": findings}


def package_project(project_dir, out=None, include_audio: bool = False) -> dict:
    root = Path(project_dir).resolve()  # con "." el nombre del ZIP saldría vacío
    out = Path(out).resolve() if out else root / "deliverables" / f"{root.name}-paquete.zip"
    picks = []
    for name in ("project.json", "plan.json", "brief.json", "research.json", "manifest.json", "qa.json", "checkpoint.json", "carousel.json"):
        if (root / name).exists():
            picks.append(root / name)
        elif name == "research.json" and (root / "research" / name).exists():  # ubicación alternativa
            picks.append(root / "research" / name)
    for sub in ("assets", "deliverables", "renders", "inkwave") + (("audio",) if include_audio else ()):
        if (root / sub).exists():
            picks += [p for p in (root / sub).rglob("*") if p.is_file() and p != out and ".scme-private" not in p.parts]
    excluded = {".scme-private","samples","transcriptions","profiles","feedback","consent","versions","quality-reports"}
    safe = []
    for p in picks:
        if not p.resolve().is_relative_to(root) or p.is_symlink() or p.resolve()!=p:
            continue
        if excluded.intersection(k.lower() for k in p.relative_to(root).parts):
            continue
        if p.name.lower() in PRIVATE_NAMES or SECRET_FILES.search(p.name) or p.suffix.lower() in {".zip",".rar",".7z"}:
            continue
        if p.suffix.lower() in AUDIO and not include_audio:
            continue
        if p.suffix.lower() in TEXT_EXT | {".srt",".vtt",".jsonl",".log"}:
            text = p.read_text(encoding="utf8",errors="ignore")
            if any(pattern.search(text) for pattern in SECRET_TEXT+ABS_PATH):
                raise PrivacyViolation(f"Revisar datos privados en {p.name}")
        safe.append(p)
    picks = safe
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in picks:
            z.write(p, p.relative_to(root).as_posix())
    return {"zip": out.relative_to(root).as_posix() if out.is_relative_to(root) else str(out), "files": len(picks), "sha256": sha256(out)}
