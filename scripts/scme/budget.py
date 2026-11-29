"""Control de gasto (M28, T06, R12). Presupuesto 0 por defecto."""
from __future__ import annotations

from pathlib import Path

from .errors import BudgetBlocked
from .util import load_json, now_iso, save_json

LOCAL_ENGINES = {"ffmpeg", "ffprobe", "blender", "sapi_local", "faster_whisper_local", "comfyui_local", "pillow", "user_assets", "inkwave_export"}


class Budget:
    def __init__(self, project_dir):
        self.path = Path(project_dir) / "budget.json"
        self.data = load_json(self.path, default={"schema_version": "1.0", "currency": "MXN", "authorized_total": 0.0,
                                                  "authorizations": [], "estimates": [], "charges": []})

    def save(self):
        save_json(self.path, self.data)

    @property
    def spent(self) -> float:
        return round(sum(c["amount"] for c in self.data["charges"]), 6)

    @property
    def remaining(self) -> float:
        return round(self.data["authorized_total"] - self.spent, 6)

    def estimate(self, engine: str, units: float, unit_cost, scope: str = "") -> dict:
        total = None if unit_cost is None else round(float(units) * float(unit_cost), 6)
        entry = {"date": now_iso(), "engine": engine, "units": units, "unit_cost": unit_cost, "total": total,
                 "scope": scope, "status": "desconocido" if total is None else "estimado"}
        self.data["estimates"].append(entry)
        self.save()
        return entry

    def authorize(self, amount: float, scope: str, by: str) -> dict:
        """Solo debe llamarse cuando el usuario lo dijo explícitamente en la conversación."""
        if amount <= 0:
            raise ValueError("La autorización debe ser mayor que 0.")
        if not by or not scope:
            raise ValueError("Indica quién autoriza y para qué (scope).")
        entry = {"date": now_iso(), "amount": float(amount), "scope": scope, "by": by}
        self.data["authorizations"].append(entry)
        self.data["authorized_total"] = round(self.data["authorized_total"] + float(amount), 6)
        self.save()
        return entry

    def charge(self, engine: str, amount, scope: str) -> dict:
        """Registrar un gasto ANTES de ejecutar. Bloquea si no está cubierto."""
        if engine in LOCAL_ENGINES and (amount in (None, 0, 0.0)):
            return {"engine": engine, "amount": 0.0, "status": "local_sin_costo"}
        if amount is None:
            raise BudgetBlocked(f"Costo desconocido para {engine}.", action="Consulta la tarifa del proveedor y estima antes de ejecutar.")
        if amount > self.remaining:
            raise BudgetBlocked(
                f"Gasto de {amount} {self.data['currency']} en {engine} no autorizado (disponible: {self.remaining}).",
                action="Pide al usuario una autorización explícita con monto y alcance, o usa una ruta local.")
        entry = {"date": now_iso(), "engine": engine, "amount": float(amount), "scope": scope}
        self.data["charges"].append(entry)
        self.save()
        return entry

    def report(self) -> dict:
        return {"currency": self.data["currency"], "authorized_total": self.data["authorized_total"],
                "spent": self.spent, "remaining": self.remaining, "estimates": len(self.data["estimates"]),
                "charges": len(self.data["charges"])}
