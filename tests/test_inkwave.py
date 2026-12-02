"""Adaptador InkWave: idioma, generación en la app y visuales sin archivo."""
import copy
import unittest

from _helpers import HAS_INKWAVE, HAS_PIL, add_composed_images, load, make_project
from scme.adapters import inkwave
from scme.errors import ValidationFailed


class InkwaveTests(unittest.TestCase):
    def setUp(self):
        self.plan = copy.deepcopy(load("plan_educativo.json"))
        self.root = make_project("inkwave", self.plan)

    def build(self, **kw):
        pkg, path = inkwave.build_package(self.plan, self.root, **kw)
        return pkg, path, inkwave.validate_package(pkg, path.parent)

    def app_import(self, path):
        if not HAS_INKWAVE:
            return None
        res = inkwave.verify_import(path, path.parent)
        self.assertTrue(res["ok"], res)
        return res

    def test_language_codes(self):
        self.assertEqual([inkwave.language_code(x) for x in (None, "es", "es-MX", "en", "en_GB")], [None, "es-MX", "es-MX", "en-US", "en-US"])
        with self.assertRaises(ValidationFailed):
            inkwave.language_code("fr-FR")

    @unittest.skipUnless(HAS_PIL, "Requiere Pillow")
    def test_language_in_package(self):
        add_composed_images(self.root, self.plan)
        pkg, path, errors = self.build(language="en")
        self.assertEqual((pkg["language"], errors), ("en-US", []))
        res = self.app_import(path)
        if res:
            self.assertEqual(set(res["languages"]), {"en-US"})

    def test_generate_missing_only_for_generated_scenes(self):
        for s in self.plan["scenes"]:
            s["visual"]["kind"] = "generada"
        self.plan["scenes"][1]["visual"]["kind"] = "diagrama"
        pkg, path, errors = self.build(generate_missing="flux")
        self.assertEqual([s.get("image_generation") for s in pkg["scenes"]], ["flux", None, "flux", "flux", "flux"])
        self.assertEqual(len(errors), 1)
        self.assertIn("Escena 2: falta image", errors[0])
        self.assertEqual(pkg["scenes"][0]["visual_description"], self.plan["scenes"][0]["visual"]["prompt"])
        self.plan["scenes"][1]["inkwave"] = {"visual": "steps", "labels": ["Luz", "Prisma", "Colores"]}
        pkg, path, errors = self.build(generate_missing="flux", production="explainer")
        self.assertEqual(errors, [])
        self.app_import(path)
        self.plan["scenes"][2]["inkwave"] = {"image_generation": "continuity", "reference_scene": 1}
        pkg, path, errors = self.build(generate_missing="flux", production="ai_video")
        self.assertEqual(errors, [])
        res = self.app_import(path)
        if res:
            self.assertEqual(res["visuals"], ["ai_video", "steps", "ai_video", "ai_video", "ai_video"])
            self.assertEqual(res["generation"], ["flux", None, "continuity", "flux", "flux"])

    @unittest.skipUnless(HAS_PIL, "Requiere Pillow")
    def test_default_behaviour_is_unchanged(self):
        self.assertEqual(sum("falta image" in e for e in self.build()[2]), len(self.plan["scenes"]))
        add_composed_images(self.root, self.plan)
        pkg, path, errors = self.build(generate_missing="flux")
        self.assertEqual(errors, [])
        self.assertTrue(all(s["image"] and "image_generation" not in s for s in pkg["scenes"]))
        pkg, path, errors = self.build(production="ai_video")
        self.assertEqual(errors, [])
        self.app_import(path)

    @unittest.skipUnless(HAS_PIL, "Requiere Pillow")
    def test_bad_values(self):
        add_composed_images(self.root, self.plan)
        self.plan["scenes"][0]["inkwave"] = {"inventado": 1}
        with self.assertRaises(ValidationFailed):
            self.build()
        self.plan["scenes"][0].pop("inkwave")
        base = self.build()[0]
        for change in ({"language": "fr-FR"}, {"visual": "holograma"}, {"image_generation": "flux"}, {"animation_quality": "ultra"},
                       {"visual": "steps", "image": "", "labels": ["a"]}, {"visual": "steps"},
                       {"image_generation": "continuity", "image": "", "reference_scene": 1},
                       {"image_generation": "flux", "image": "", "visual_description": " "}):
            with self.subTest(change=change):
                pkg = copy.deepcopy(base)
                pkg["scenes"][0].update(change)
                self.assertTrue(inkwave.validate_package(pkg))


if __name__ == "__main__":
    unittest.main()
