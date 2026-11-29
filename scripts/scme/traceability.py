"""Matriz de trazabilidad M01–M42 / T01–T10 / R01–R18 → instrucciones, ejecución y prueba."""
from __future__ import annotations

from .modules import registry
from .util import SKILL_ROOT

TECH = [
    ("T01", "Tool Detection", "core/technical.md", "scripts/scme/detect.py", "tests/test_detect.py"),
    ("T02", "Fallback System", "core/technical.md", "scripts/scme/router.py", "tests/test_router.py"),
    ("T03", "Error Recovery", "core/technical.md", "scripts/scme/errors.py", "tests/test_errors.py"),
    ("T04", "Progress Checkpoint", "core/technical.md", "scripts/scme/checkpoint.py", "tests/test_acceptance.py"),
    ("T05", "Token Optimization", "SKILL.md", "scripts/scme/modules.py", "tests/test_structure.py"),
    ("T06", "Budget Control", "core/technical.md", "scripts/scme/budget.py", "tests/test_budget.py"),
    ("T07", "Cross-Agent Compatibility", "adapters/agents.md", "agents/openai.yaml", "tests/test_structure.py"),
    ("T08", "Update Manager", "core/technical.md", "scripts/scme/versioning.py", "tests/test_versioning.py"),
    ("T09", "Production Logger", "core/technical.md", "scripts/scme/logger.py", "tests/test_logger.py"),
    ("T10", "Deliverable Validator", "core/deliverables.md", "scripts/scme/validate.py", "tests/test_validate.py"),
]
RULES = [
    ("R01", "Verificar hechos con fuentes", "scripts/scme/plan_validate.py", "tests/test_plan_validate.py"),
    ("R02", "No inventar datos ni resultados", "scripts/scme/research.py", "tests/test_research.py"),
    ("R03", "Ganchos específicos", "scripts/scme/plan_validate.py", "tests/test_plan_validate.py"),
    ("R04", "Resolver pregunta o problema", "scripts/scme/plan_validate.py", "tests/test_plan_validate.py"),
    ("R05", "Retención honesta", "scripts/scme/plan_validate.py", "tests/test_plan_validate.py"),
    ("R06", "Continuidad visual y sonora", "scripts/scme/consistency.py", "tests/test_consistency.py"),
    ("R07", "Archivos reales o limitaciones explícitas", "scripts/scme/validate.py", "tests/test_validate.py"),
    ("R08", "Movimiento con función", "scripts/scme/plan_validate.py", "tests/test_plan_validate.py"),
    ("R09", "Conservar originales y versiones", "scripts/scme/versioning.py", "tests/test_versioning.py"),
    ("R10", "Procedencia, derechos y permisos", "scripts/scme/assets.py", "tests/test_assets.py"),
    ("R11", "Privacidad y credenciales", "scripts/scme/packager.py", "tests/test_packager.py"),
    ("R12", "No gastar sin autorización", "scripts/scme/budget.py", "tests/test_budget.py"),
    ("R13", "No publicar sin aprobación", "scripts/scme/approvals.py", "tests/test_approvals.py"),
    ("R14", "Independencia de aplicaciones", "scripts/scme/adapters/__init__.py", "tests/test_structure.py"),
    ("R15", "Eficiencia", "scripts/scme/modules.py", "tests/test_structure.py"),
    ("R16", "Reportar ejecutado/verificado/pendiente", "scripts/scme/status.py", "tests/test_acceptance.py"),
    ("R17", "Aprender de evidencia documentada", "scripts/scme/metrics.py", "tests/test_metrics.py"),
    ("R18", "Recuperación desde último estado válido", "scripts/scme/checkpoint.py", "tests/test_acceptance.py"),
]


def rows() -> list[tuple]:
    out = [(m["id"], m["name"], m["file"], m["implementation"], m["test"]) for m in registry()["modules"]]
    out += TECH
    out += [(r[0], r[1], "core/rules.md", r[2], r[3]) for r in RULES]
    return out


def markdown() -> str:
    lines = ["# Matriz de trazabilidad", "", "Generada con `python scripts/scme.py traceability` desde `modules/registry.json` y las tablas de `scripts/scme/traceability.py`. "
             "El estado de cada capacidad (documentado, implementado, probado con fixture, probado realmente, bloqueado) se informa en el informe de pruebas, no aquí.", "",
             "| ID | Capacidad | Instrucciones | Ejecución | Prueba |", "|---|---|---|---|---|"]
    lines += [f"| {i} | {n} | `{d}` | `{e}` | `{t}` |" for i, n, d, e, t in rows()]
    return "\n".join(lines) + "\n"


def missing_paths() -> list[str]:
    bad = []
    for i, _, d, e, t in rows():
        for p in (d, e, t):
            if not (SKILL_ROOT / p.split("::")[0]).exists():
                bad.append(f"{i}: {p}")
    return bad


def write():
    (SKILL_ROOT / "references" / "traceability.md").write_text(markdown(), encoding="utf-8", newline="\n")
