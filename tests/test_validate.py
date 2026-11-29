"""T10, M09: validador de entregables."""
import json
import unittest

from _helpers import HAS_FFMPEG, HAS_PIL, add_composed_images, load, make_project
from scme.render import render_reel
from scme.validate import validate_deliverables


class ValidateTests(unittest.TestCase):
    def test_status_without_qa(self):
        """Regresión hallada en evals: `status` en modo guion (sin qa.json) no debe fallar."""
        from scme.status import status, to_markdown
        root = make_project("status-sin-qa", load("plan_educativo.json"), ["tema=cielo azul", "objetivo=guardados"])
        st = status(root)
        self.assertIn("validate-deliverables no se ha ejecutado", st["pending"])
        self.assertIn("**Estado**", to_markdown(st))

    def test_missing_final_is_error(self):
        plan = load("plan_educativo.json")
        root = make_project("validate-empty", plan, ["tema=cielo azul", "objetivo=guardados"])
        rep = validate_deliverables(root)
        self.assertFalse(rep["ok"])
        self.assertTrue((root / "qa.json").exists())
        self.assertGreater(rep["human_review"], 0)

    @unittest.skipUnless(HAS_FFMPEG and HAS_PIL, "Requiere FFmpeg y Pillow")
    def test_rendered_reel_passes_and_tampering_fails(self):
        plan = load("plan_educativo.json")
        root = make_project("validate-reel", plan, ["tema=cielo azul", "objetivo=guardados"])
        add_composed_images(root, plan)
        render_reel(root)
        rep = validate_deliverables(root)
        self.assertTrue(rep["ok"], [c for c in rep["checks"] if c["status"] == "error"])
        plan["duration"] = 31
        (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        self.assertFalse(validate_deliverables(root)["ok"])
        plan["duration"] = 30
        (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        final = next(a for a in json.loads((root / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["role"] == "final")
        with open(root / final["path"], "ab") as fh:
            fh.write(b"0")
        rep = validate_deliverables(root)
        self.assertTrue(any("hash" in c["check"] for c in rep["checks"] if c["status"] == "error"))


if __name__ == "__main__":
    unittest.main()
