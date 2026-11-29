"""Brand Memory (M23): perfiles de marca separados y versionados en el directorio privado."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .util import load_json, now_iso, save_json

HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
REQUIRED = ("name", "tone", "palette")


def validate(brand: dict) -> list[str]:
    e = [f"Falta {k}" for k in REQUIRED if not brand.get(k)]
    for c in brand.get("palette", []):
        if not HEX.match(str(c)):
            e.append(f"Color inválido: {c}")
    for ch in brand.get("channels", []):
        if "confirmed" not in ch:
            e.append(f"Canal {ch.get('type')}: indica confirmed true/false.")
    for k in ("techniques", "products", "prices", "delivery_times"):
        for item in brand.get(k, []):
            if isinstance(item, dict) and "confirmed" not in item:
                e.append(f"{k}: «{item.get('name')}» sin confirmed (lo no confirmado queda por_confirmar).")
    return e


class BrandStore:
    def __init__(self, private_dir):
        self.root = Path(private_dir) / "brands"

    def _dir(self, bid):
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,40}", bid):
            raise ValueError("id de marca: minúsculas, números, guion o guion bajo.")
        return self.root / bid

    def versions(self, bid) -> list[int]:
        return sorted(int(p.stem.split("-v")[-1]) for p in (self._dir(bid) / "versions").glob("brand-v*.json"))

    def _write(self, bid, data, reason, by):
        d = self._dir(bid)
        v = max(self.versions(bid) or [0]) + 1
        data = {**data, "id": bid, "version": v, "updated": now_iso(), "change": {"reason": reason, "approved_by": by}}
        save_json(d / "versions" / f"brand-v{v}.json", data)
        save_json(d / "brand.json", data)
        return data

    def create(self, bid, data: dict, by: str = "usuario") -> dict:
        if (self._dir(bid) / "brand.json").exists():
            raise FileExistsError(f"La marca {bid} ya existe; usa update.")
        errors = validate(data)
        if errors:
            raise ValueError("; ".join(errors))
        return self._write(bid, data, "creación", by)

    def get(self, bid) -> dict:
        return load_json(self._dir(bid) / "brand.json")

    def update(self, bid, sets: dict, reason: str, by: str) -> dict:
        data = json.loads(json.dumps(self.get(bid)))
        for k, v in sets.items():
            data[k] = v
        errors = validate(data)
        if errors:
            raise ValueError("; ".join(errors))
        return self._write(bid, data, reason, by)

    def rollback(self, bid, v: int, by: str = "usuario") -> dict:
        data = load_json(self._dir(bid) / "versions" / f"brand-v{v}.json")
        data["restored_from"] = v
        return self._write(bid, data, f"rollback a v{v}", by)

    def list(self) -> list[str]:
        return sorted(p.name for p in self.root.glob("*") if (p / "brand.json").exists()) if self.root.exists() else []
