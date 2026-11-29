"""Puntos de control por etapa y escena (T04, R18)."""
from __future__ import annotations

from pathlib import Path

from .util import load_json, now_iso, rel, save_json, sha256

STATUSES = ("pending", "running", "done", "failed", "skipped")


class Checkpoint:
    def __init__(self, project_dir):
        self.root = Path(project_dir)
        self.path = self.root / "checkpoint.json"
        self.data = load_json(self.path, default={"schema_version": "1.0", "stages": {}, "items": {}})

    def save(self):
        save_json(self.path, self.data)

    # Etapas -------------------------------------------------------------
    def stage(self, name: str, status: str, note: str = ""):
        assert status in STATUSES, status
        self.data["stages"][name] = {"status": status, "updated": now_iso(), "note": note}
        self.save()

    def stage_status(self, name: str) -> str:
        return self.data["stages"].get(name, {}).get("status", "pending")

    # Elementos (escenas, recursos) -----------------------------------------
    def is_valid(self, key: str) -> bool:
        """Válido = marcado done, el archivo existe y su hash coincide."""
        item = self.data["items"].get(key)
        if not item or item.get("status") != "done":
            return False
        output = self.root / item["output"]
        return output.is_file() and sha256(output) == item.get("sha256")

    def done(self, key: str, output, **meta):
        output = Path(output)
        self.data["items"][key] = {"status": "done", "output": rel(output, self.root), "sha256": sha256(output),
                                   "bytes": output.stat().st_size, "updated": now_iso(), **meta}
        self.save()

    def failed(self, key: str, error: str):
        self.data["items"][key] = {"status": "failed", "error": error, "updated": now_iso()}
        self.save()

    def summary(self) -> dict:
        items = self.data["items"]
        counts = {s: 0 for s in STATUSES}
        for item in items.values():
            counts[item.get("status", "pending")] = counts.get(item.get("status", "pending"), 0) + 1
        invalid = [k for k, v in items.items() if v.get("status") == "done" and not self.is_valid(k)]
        return {"stages": self.data["stages"], "counts": counts, "invalid_done": invalid}
