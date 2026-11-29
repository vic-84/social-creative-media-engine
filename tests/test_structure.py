"""Estructura, carga bajo demanda (T05), portabilidad (T07, R14) y trazabilidad."""
import re
import unittest

from _helpers import SKILL
from scme import modules, traceability


class StructureTests(unittest.TestCase):
    def test_required_layout(self):
        for p in ("SKILL.md", "README.md", "CHANGELOG.md", "VERSION", "agents/openai.yaml", "modules/registry.json", "core/rules.md",
                  "styles/visual-styles.json", "styles/animations.json", "styles/voice-styles.json", "workflows/completo.md",
                  "templates/plan.example.json", "adapters/README.md", "scripts/scme.py", "references/REFERENCE-MAP.md",
                  "references/traceability.md", "private-data-schema/README.md", "examples/README.md"):
            self.assertTrue((SKILL / p).exists(), p)

    def test_skill_md_frontmatter_and_size(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\nname: (.+)\ndescription: (.+?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1).strip(), "social-creative-media-engine")
        self.assertLess(len(m.group(2)), 1024)
        self.assertLess(len(text.splitlines()), 200, "SKILL.md debe ser breve (T05)")

    def test_every_mode_has_workflow(self):
        from scme.invocation import ENUMS
        for mode in ENUMS["modo"]:
            self.assertTrue((SKILL / "workflows" / f"{mode}.md").exists(), mode)

    def test_modules_complete(self):
        self.assertEqual(modules.validate_modules(), [])

    def test_partial_load(self):
        full = modules.activation("completo", "reel")
        self.assertLess(len(full), 42)
        self.assertNotIn("M11", full)  # métricas solo con datos
        self.assertLess(len(modules.activation("guion", "reel")), len(full))
        carousel = modules.activation("completo", "carrusel")
        self.assertNotIn("M04", carousel)

    def test_traceability(self):
        ids = [r[0] for r in traceability.rows()]
        self.assertEqual(len(ids), 42 + 10 + 18)
        self.assertEqual(traceability.missing_paths(), [])
        self.assertEqual((SKILL / "references" / "traceability.md").read_text(encoding="utf-8"), traceability.markdown())

    def test_core_independent_of_inkwave(self):
        """Ningún módulo del núcleo importa InkWave; solo cli.py lo carga bajo demanda y detect.py busca su carpeta."""
        imports = re.compile(r"^\s*(from|import)\s+[\w.]*inkwave", re.M)
        for p in (SKILL / "scripts" / "scme").rglob("*.py"):
            if p.name in ("cli.py", "inkwave.py"):
                continue
            self.assertIsNone(imports.search(p.read_text(encoding="utf-8")), p.name)
        cli = (SKILL / "scripts" / "scme" / "cli.py").read_text(encoding="utf-8")
        self.assertNotRegex(cli.split("def cmd_inkwave")[0], r"^from \.adapters import inkwave", "InkWave solo se importa dentro de su comando")

    def test_style_markdown_in_sync(self):
        from scme import styles
        for name in ("visual-styles", "animations", "voice-styles"):
            self.assertEqual((SKILL / "styles" / f"{name}.md").read_text(encoding="utf-8"), styles.markdown(name), name)

    def test_originals_untouched(self):
        if not (SKILL / "references" / "originals.sha256").exists():
            self.skipTest("Distribución sin documentos originales (versión pública).")
        from scme.util import sha256
        for line in (SKILL / "references" / "originals.sha256").read_text(encoding="utf-8").splitlines():
            digest, name = line.split(" *", 1)
            self.assertEqual(sha256(SKILL / "references" / "originals" / name), digest, name)


if __name__ == "__main__":
    unittest.main()
