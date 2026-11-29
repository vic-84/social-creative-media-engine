"""Aprobaciones de publicación (M10, R13). v1.0.0 no incluye adaptador de publicación."""
from __future__ import annotations

from pathlib import Path

from .errors import PublicationBlocked
from .util import load_json, now_iso, rel, save_json, sha256

PUBLISH_ADAPTERS: dict = {}  # vacío a propósito en v1.0.0


class Approvals:
    def __init__(self, project_dir):
        self.path = Path(project_dir) / "approvals.json"
        self.data = load_json(self.path, default={"schema_version": "1.0", "approvals": []})

    def approve(self, piece: str, platform: str, when: str, by: str, note: str = "", file=None) -> dict:
        """Registra la aprobación explícita del usuario (pieza, plataforma, fecha) de una versión que ya revisó.

        Con `file`, la aprobación queda ligada al hash de ese archivo: si el archivo cambia, deja de valer.
        """
        for field, value in (("piece", piece), ("platform", platform), ("when", when), ("by", by)):
            if not value:
                raise ValueError(f"Falta '{field}' en la aprobación.")
        entry = {"recorded": now_iso(), "piece": piece, "platform": platform, "when": when, "by": by, "note": note}
        if file is not None:
            f = Path(file)
            if not f.is_file():
                raise ValueError(f"No existe el archivo aprobado: {f.name}")
            entry.update(file=rel(f, self.path.parent), sha256=sha256(f))
        self.data["approvals"].append(entry)
        save_json(self.path, self.data)
        return entry

    def find(self, piece: str, platform: str):
        return next((a for a in reversed(self.data["approvals"]) if a["piece"] == piece and a["platform"] == platform), None)

    def publish(self, piece: str, platform: str) -> dict:
        approval = self.find(piece, platform)
        if not approval:
            raise PublicationBlocked(
                f"Sin aprobación registrada para publicar '{piece}' en {platform}.",
                action="El usuario debe aprobar explícitamente pieza, plataforma y fecha (scme.py approve).")
        if approval.get("sha256"):
            current = self.path.parent / approval["file"]
            if not current.is_file() or sha256(current) != approval["sha256"]:
                raise PublicationBlocked(
                    f"La versión de '{piece}' cambió después de aprobarse (o ya no existe).",
                    action="Muestra la versión nueva al usuario y registra otra aprobación con --file.")
        adapter = PUBLISH_ADAPTERS.get(platform)
        if adapter is None:
            raise PublicationBlocked(
                f"Aprobado por {approval['by']} para {approval['when']}, pero SCME v1.0.0 no publica: no hay adaptador de publicación.",
                action="Publicación manual por el usuario (Edits, Meta Business Suite, Metricool); registra la fecha real para M11.",
                details={"approval": approval})
        return adapter(piece, approval)  # pragma: no cover - sin adaptadores en v1.0.0
