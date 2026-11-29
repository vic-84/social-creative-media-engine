"""Asset Manager (M26) y Copyright Checker (M29)."""
from __future__ import annotations

import shutil
from pathlib import Path

from .util import load_json, now_iso, rel, save_json, sha256, slugify

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
MEDIA_EXT = {".mp4", ".mov", ".m4v", ".wav", ".mp3", ".m4a", ".aac"}
PERMISSIONS = {"propio", "cliente_autorizado", "licencia_libre", "licencia_comercial", "modelo_generativo", "sintetico", "desconocido", "bloqueado"}


def _metadata(path: Path) -> dict:
    meta = {"width": None, "height": None, "duration": None}
    ext = path.suffix.lower()
    if ext in IMAGE_EXT:
        try:
            from PIL import Image
            with Image.open(path) as im:
                meta["width"], meta["height"] = im.size
        except Exception:
            pass
    elif ext in MEDIA_EXT:
        try:
            from .adapters.ffmpeg import media_info
            info = media_info(path)
            meta.update(width=info["width"], height=info["height"], duration=round(info["duration"], 3))
        except Exception:
            pass
    return meta


class Manifest:
    def __init__(self, project_dir):
        self.root = Path(project_dir)
        self.path = self.root / "manifest.json"
        self.data = load_json(self.path, default={"schema_version": "1.0", "assets": []})

    def save(self):
        save_json(self.path, self.data)

    @property
    def assets(self):
        return self.data["assets"]

    def _next_number(self, folder: Path) -> int:
        nums = [int(p.name[:2]) for p in folder.glob("[0-9][0-9]-*") if p.name[:2].isdigit()]
        return max(nums, default=0) + 1

    def add(self, src, role: str, scene: int | None = None, origin: str = "usuario", license: str | None = None,
            permission: str | None = None, copy: bool = True, dest: str = "assets/originals", **extra) -> dict:
        """Copia (nunca mueve) el archivo a la carpeta numerada del proyecto y lo registra."""
        src = Path(src).resolve()
        if not src.is_file():
            raise FileNotFoundError(str(src))
        inside = src.is_relative_to(self.root.resolve())  # comparación por ruta, no por prefijo de texto
        if copy and not inside:
            folder = self.root / dest
            folder.mkdir(parents=True, exist_ok=True)
            n = self._next_number(folder)
            target = folder / f"{n:02d}-{slugify(extra.get('label') or role or 'recurso', 24)}{src.suffix.lower()}"
            shutil.copy2(src, target)
        else:
            target = src
        return self.register(target, role, scene, origin, license, permission, **extra)

    def register(self, path, role: str, scene: int | None = None, origin: str = "render", license: str | None = None,
                 permission: str | None = None, **extra) -> dict:
        path = Path(path)
        rpath = rel(path, self.root)
        previous = next((a for a in self.assets if a["path"] == rpath), None)
        self.data["assets"] = [a for a in self.assets if a["path"] != rpath]
        next_n = max([int(a["id"][1:]) for a in self.assets if a["id"][1:].isdigit()] or [0]) + 1
        asset_id = previous["id"] if previous else f"a{next_n:03d}"
        entry = {"id": asset_id, "path": rpath, "role": role, "scene": scene, "kind": path.suffix.lower().lstrip("."),
                 "origin": origin, "license": license, "permission": permission, "sha256": sha256(path), "bytes": path.stat().st_size,
                 "created": now_iso(), **_metadata(path), **{k: v for k, v in extra.items() if v is not None}}
        self.assets.append(entry)
        self.save()
        return entry

    def for_scene(self, scene: int, roles=("render", "scene_visual")):
        for role in roles:
            hit = next((a for a in reversed(self.assets) if a.get("scene") == scene and a.get("role") == role), None)
            if hit:
                return hit
        return None

    def verify(self) -> list[dict]:
        issues = []
        ids = set()
        for a in self.assets:
            if a["id"] in ids:
                issues.append({"asset": a["id"], "issue": "id duplicado"})
            ids.add(a["id"])
            p = self.root / a["path"]
            if Path(a["path"]).is_absolute() or ":" in a["path"]:
                issues.append({"asset": a["id"], "issue": "ruta absoluta en manifest"})
            if not p.is_file():
                issues.append({"asset": a["id"], "issue": "archivo faltante", "path": a["path"]})
            elif sha256(p) != a["sha256"]:
                issues.append({"asset": a["id"], "issue": "hash distinto (archivo modificado)", "path": a["path"]})
        return issues

    def rights(self) -> list[dict]:
        out = []
        for a in self.assets:
            perm, lic = a.get("permission"), a.get("license")
            if perm == "bloqueado":
                status = "bloqueado"
            elif perm in (None, "", "desconocido") or not lic:
                status = "incierto"
            else:
                status = "ok"
            out.append({"asset": a["id"], "path": a["path"], "origin": a.get("origin"), "license": lic, "permission": perm,
                        "attribution": a.get("attribution"), "status": status,
                        "note": "SCME registra procedencia; no certifica legalidad." if status != "ok" else ""})
        return out
