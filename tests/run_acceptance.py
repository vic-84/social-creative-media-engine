#!/usr/bin/env python3
"""Ejecuta pruebas unitarias y de aceptación y guarda resultados con evidencia.

Uso: python tests/run_acceptance.py --out <carpeta-de-evidencia>   (fuera de la carpeta de la skill)
"""
import argparse
import json
import os
import platform
import sys
import time
import unittest
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True


class Collector(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.records, self._t = [], {}

    def startTest(self, test):
        self._t[test.id()] = time.time()
        super().startTest(test)

    def _add(self, test, status, detail=""):
        self.records.append({"id": test.id(), "status": status, "seconds": round(time.time() - self._t.get(test.id(), time.time()), 2),
                             "detail": detail[-1500:] if detail else ""})

    def addSuccess(self, test):
        super().addSuccess(test); self._add(test, "aprobada")

    def addFailure(self, test, err):
        super().addFailure(test, err); self._add(test, "fallida", self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err); self._add(test, "error", self._exc_info_to_string(err, test))

    def addSkip(self, test, reason):
        super().addSkip(test, reason); self._add(test, "omitida", reason)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", choices=["unit", "acceptance", "all"], default="all")
    args = ap.parse_args()
    out = Path(args.out).resolve()
    skill = HERE.parent.resolve()
    if out.is_relative_to(skill):
        sys.exit("La evidencia debe guardarse fuera de la carpeta de la skill.")
    out.mkdir(parents=True, exist_ok=True)
    os.environ["SCME_EVIDENCE_DIR"] = str(out / "evidencia")
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    if args.only in ("unit", "all"):
        for f in sorted(HERE.glob("test_*.py")):
            if f.stem != "test_acceptance":
                suite.addTests(loader.loadTestsFromName(f.stem))
    if args.only in ("acceptance", "all"):
        suite.addTests(loader.loadTestsFromName("test_acceptance"))
    start = time.time()
    runner = unittest.TextTestRunner(resultclass=Collector, verbosity=1, stream=sys.stderr)
    result = runner.run(suite)
    summary = {s: sum(r["status"] == s for r in result.records) for s in ("aprobada", "fallida", "error", "omitida")}
    from scme.detect import detect_all
    report = {"date": datetime.now().astimezone().isoformat(timespec="seconds"), "python": sys.version.split()[0], "os": platform.platform(),
              "skill_version": (skill / "VERSION").read_text(encoding="utf-8").strip(), "seconds": round(time.time() - start, 1),
              "summary": summary, "tests": result.records, "tools": detect_all()["tools"]}
    (out / "resultados.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"# Resultados de pruebas SCME {report['skill_version']}", "", f"{report['date']} · Python {report['python']} · {report['os']} · {report['seconds']} s", "",
             "| Estado | Cantidad |", "|---|---|"] + [f"| {k} | {v} |" for k, v in summary.items()] + ["", "| Prueba | Estado | s | Detalle |", "|---|---|---|---|"]
    for r in result.records:
        detail = r["detail"].strip().splitlines()[-1] if r["detail"] else ""
        lines.append(f"| `{r['id'].split('.', 1)[-1]}` | {r['status']} | {r['seconds']} | {detail.replace('|', '/')[:160]} |")
    (out / "resultados.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary, "out": str(out)}, ensure_ascii=False))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
