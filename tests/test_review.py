"""Revisores independientes: revisión visual (M06/M09) y definiciones de subagentes opcionales."""
import json
import re
import unittest

from _helpers import HAS_PIL, SKILL, add_composed_images, load, make_project
from scme.review import checks_for_validator, prepare, validate_review


@unittest.skipUnless(HAS_PIL, "Requiere Pillow")
class VisualReviewTests(unittest.TestCase):
    def setUp(self):
        self.plan = load("plan_educativo.json")
        self.root = make_project("review-visual", self.plan, ["tema=cielo azul", "objetivo=guardados"])
        add_composed_images(self.root, self.plan)

    def write(self, items):
        (self.root / "review" / "visual-review.json").write_text(
            json.dumps({"reviewer": "prueba", "items": items}, ensure_ascii=False), encoding="utf-8")

    def test_prepare_lists_every_scene(self):
        todo = prepare(self.root)
        self.assertEqual([i["scene"] for i in todo["items"]], [1, 2, 3, 4, 5])
        self.assertIn("texto ilegible o inventado", todo["checks"])
        self.assertTrue(all((self.root / i["file"]).is_file() for i in todo["items"]))

    def test_incomplete_or_unjustified_review_fails(self):
        prepare(self.root)
        self.assertFalse(validate_review(self.root)["ok"])  # sin dictamen
        self.write([{"scene": 1, "verdict": "ok", "evidence": "cielo azul sin texto"}])
        self.assertTrue(any("sin dictamen" in e for e in validate_review(self.root)["errors"]))
        self.write([{"scene": n, "verdict": "regenerar", "evidence": "letras inventadas"} for n in range(1, 6)])
        self.assertTrue(any("sin issues" in e for e in validate_review(self.root)["errors"]))

    def test_regenerar_blocks_delivery(self):
        from scme.validate import validate_deliverables
        prepare(self.root)
        items = [{"scene": n, "verdict": "ok", "issues": [], "evidence": "coincide con lo esperado"} for n in range(1, 6)]
        items[2] = {"scene": 3, "verdict": "regenerar", "issues": ["texto inventado en el fondo"], "evidence": "letras sin sentido arriba"}
        self.write(items)
        self.assertTrue(validate_review(self.root)["ok"])
        visual = checks_for_validator(self.root)
        self.assertEqual([c["status"] for c in visual].count("error"), 1)
        rep = validate_deliverables(self.root)
        self.assertTrue(any("revisión visual regenerar" in c["check"] and c["status"] == "error" for c in rep["checks"]))


class AgentDefinitionTests(unittest.TestCase):
    def test_agent_files_are_valid(self):
        files = sorted((SKILL / "agents" / "claude").glob("*.md"))
        self.assertEqual([f.stem for f in files], ["scme-investigador", "scme-revisor-guion", "scme-revisor-visual"])
        for f in files:
            text = f.read_text(encoding="utf-8")
            m = re.match(r"^---\nname: (.+)\ndescription: (.+)\ntools: (.+)\n---\n", text)
            self.assertIsNotNone(m, f.name)
            self.assertEqual(m.group(1), f.stem)
            self.assertIn("review/" if "revisor" in f.stem else "research.json", text)
            self.assertNotIn("Edit", m.group(3), "los revisores no editan los archivos que revisan")


if __name__ == "__main__":
    unittest.main()
