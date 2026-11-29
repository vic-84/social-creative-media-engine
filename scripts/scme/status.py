"""Bloque de estado de cada entrega (R16): ejecutado · verificado · pendiente · bloqueado · aprobaciones."""
from __future__ import annotations

from pathlib import Path

from .approvals import Approvals
from .budget import Budget
from .checkpoint import Checkpoint
from .util import load_json


def status(project_dir) -> dict:
    root = Path(project_dir)
    project = load_json(root / "project.json", default={})
    ck = Checkpoint(root)
    qa = load_json(root / "qa.json", default=None)
    done = sorted(k for k, v in ck.data["items"].items() if v.get("status") == "done" and ck.is_valid(k))
    failed = sorted(k for k, v in ck.data["items"].items() if v.get("status") == "failed")
    verified = [c["check"] for c in (qa or {}).get("checks", []) if c["status"] == "ok"]
    pending = [c["check"] for c in (qa or {}).get("checks", []) if c["status"] in ("revision_humana", "aviso")]
    if qa is None:
        pending.append("validate-deliverables no se ha ejecutado")
    pending += [f"{k} (falló)" for k in failed] + [f"falta: {m}" for m in project.get("missing", [])]
    blocked = [f"{d['capability']}: pedido {d.get('requested')} → entregado {d.get('delivered')} ({d.get('reason', '')})" for d in project.get("degradations", [])]
    blocked += [f"{r['capability']}: {r['reason']}" for r in project.get("routes", []) if r.get("blocked")]
    approvals = Approvals(root).data["approvals"]
    return {"executed": done, "verified": verified, "pending": pending, "blocked_or_degraded": blocked,
            "approvals": approvals, "publication": "no publicado (SCME v1.0.0 no publica)",
            "budget": Budget(root).report(), "qa_ok": (qa or {}).get("ok")}


def to_markdown(st: dict) -> str:
    lines = ["**Estado**", ""]
    for title, key in (("Ejecutado", "executed"), ("Verificado", "verified"), ("Pendiente", "pending"), ("Bloqueado / degradado", "blocked_or_degraded")):
        items = st[key]
        lines.append(f"- **{title}:** " + ("; ".join(items) if items else "nada"))
    ap = st["approvals"]
    lines.append("- **Aprobaciones:** " + ("; ".join(f"{a['piece']} en {a['platform']} ({a['when']}, por {a['by']})" for a in ap) if ap else "ninguna registrada; publicar requiere tu aprobación explícita"))
    lines.append(f"- **Publicación:** {st['publication']}")
    b = st["budget"]
    lines.append(f"- **Presupuesto:** autorizado {b['authorized_total']} {b['currency']}, gastado {b['spent']}")
    return "\n".join(lines)
