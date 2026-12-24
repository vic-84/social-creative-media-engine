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

    # --- P5: motores programados y selección híbrida (la decide InkWave; SCME solo los declara) ---

    OCEAN = {"version": 1, "template": "ocean_light", "subject": "red_fish", "action": "descend", "camera": "static",
             "seed": 3, "params": {"depth": 0.3, "depth_end": 0.9}}

    def engines_app_import(self, path):
        """Importación real solo si la app instalada ya trae los motores de P5 (SCME_INKWAVE_DIR puede señalarla)."""
        folder = inkwave.find_inkwave_dir()
        if not HAS_INKWAVE or not (folder / "src" / "inkwave_studio" / "creator" / "engine_select.py").is_file():
            return None
        return self.app_import(path)

    def test_programmed_engines_without_files(self):
        self.plan["scenes"][0]["inkwave"] = {"visual": "3d_scene", "scene3d_quality": "fast"}
        self.plan["scenes"][2]["inkwave"] = {"visual": "procedural_2d", "scene2d": self.OCEAN}
        self.plan["scenes"][2]["motion"] = {"params": {"motion": "zoom_out"}}
        for n in (1, 3, 4):
            self.plan["scenes"][n]["inkwave"] = {"visual": "card"}
        pkg, path, errors = self.build()
        self.assertEqual(errors, [])
        self.assertEqual((pkg["scenes"][2]["motion"], pkg["scenes"][2]["image"]), ("still", ""))
        self.assertNotIn("engine_policy", pkg)
        res = self.engines_app_import(path)
        if res:
            self.assertEqual(res["visuals"], ["3d_scene", "card", "procedural_2d", "card", "card"])
            self.assertEqual(res["scene2d"][2], "descend")

    def test_hybrid_policy_lets_inkwave_choose_and_explain(self):
        self.plan["scenes"][2]["narration"] = "Un pez rojo baja al mar profundo: el agua absorbe la luz roja."
        self.plan["scenes"][1]["inkwave"] = {"visual": "steps", "labels": ["Luz blanca", "Colores", "Ondas"]}
        pkg, path, errors = self.build(engine_policy="hybrid")
        self.assertEqual((pkg["engine_policy"], errors), ("hybrid", []))
        self.assertNotIn("visual", pkg["scenes"][2])
        res = self.engines_app_import(path)
        if res:
            self.assertEqual(res["visuals"][1:3], ["steps", "procedural_2d"])
            self.assertEqual(res["engines"][1:3], [None, "procedural_2d"])  # la elección explícita no se toca
            self.assertTrue(all(r for i, r in enumerate(res["reasons"]) if i != 1))
        with self.assertRaises(ValidationFailed):
            self.build(engine_policy="magic")

    @unittest.skipUnless(HAS_PIL, "Requiere Pillow")
    def test_auto_keeps_own_photo_for_inkwave(self):
        add_composed_images(self.root, self.plan)
        self.plan["scenes"][0]["inkwave"] = {"visual": "auto"}
        pkg, path, errors = self.build()
        self.assertEqual(errors, [])
        self.assertTrue(pkg["scenes"][0]["image"])
        res = self.engines_app_import(path)
        if res:
            self.assertEqual((res["visuals"][0], res["engines"][0]), ("file", "file"))

    # --- JSON autónomo: InkWave genera todo y no pide archivos ---

    def test_standalone_needs_no_files(self):
        self.plan["scenes"][1]["visual"]["kind"] = "generada"
        self.plan["scenes"][1]["motion"]["prompt"] = "El prisma gira despacio."
        self.plan["scenes"][2]["inkwave"] = {"visual": "steps", "labels": ["Luz", "Prisma", "Colores"]}
        self.plan["scenes"][3]["inkwave"] = {"image_generation": "continuity", "reference_scene": 1, "narration_voice": "cdmx", "caption_style": "box"}
        if HAS_PIL:
            add_composed_images(self.root, self.plan)  # aunque existan imágenes, no las pide
        before = copy.deepcopy(self.plan)
        pkg, path, errors = self.build(standalone=True, production="ai_video")
        self.assertEqual((errors, self.plan), ([], before))
        self.assertTrue(all(not s["image"] for s in pkg["scenes"]))
        self.assertEqual([s["visual"] for s in pkg["scenes"]], ["ai_video", "ai_video", "steps", "ai_video", "ai_video"])
        self.assertEqual(pkg["scenes"][1]["animation_prompt"], "El prisma gira despacio.")
        self.assertEqual(pkg["scenes"][0]["motion"], "still")
        self.assertEqual(len(inkwave.standalone_notes(pkg)), 1)  # hay continuidad; faltan movimientos en 1, 4 y 5
        self.assertIn("Escenas 1, 4, 5", inkwave.standalone_notes(pkg)[0])
        del self.plan["scenes"][3]["inkwave"]
        self.assertEqual(len(inkwave.standalone_notes(self.build(standalone=True)[0])), 2)
        self.assertEqual([p.name for p in path.parent.iterdir()], ["inkwave-1.json"])
        self.app_import(path)

    def test_standalone_never_fakes_real_material(self):
        self.plan["scenes"][2]["inkwave"] = {"visual": "card"}
        for kind in ("foto_real", "clip_real", "diagrama", "texto"):
            self.plan["scenes"][1]["visual"]["kind"] = kind
            with self.subTest(kind=kind), self.assertRaises(ValidationFailed) as ctx:
                self.build(standalone=True)
            self.assertIn(f"2 ({kind})", str(ctx.exception))
        self.plan["scenes"][1]["visual"]["kind"] = "render_3d"
        self.plan["scenes"][1]["inkwave"] = {"visual": "3d_scene", "scene3d": {"objects": [{"kind": "model", "file": "x.glb"}]}}
        with self.assertRaises(ValidationFailed):
            self.build(standalone=True)

    def test_bad_engine_values(self):
        base = self.build(production="animation3d")[0]
        self.assertEqual(inkwave.validate_package(base), [])  # animation3d: 3d_scene por defecto, sin archivo
        two_d = {"visual": "procedural_2d", "image": "", "motion": "still", "scene2d": dict(self.OCEAN)}
        for change in ({**two_d, "image": "01.png"}, {**two_d, "motion": "zoom_in"}, {**two_d, "scene2d": None},
                       {**two_d, "scene2d": {**self.OCEAN, "version": 2}}, {**two_d, "animation_prompt": "gira"},
                       {**two_d, "image_generation": "flux", "visual_description": "pez"},
                       {"visual": "3d_scene", "image": "01.png"}, {"visual": "3d_scene", "scene3d_voice": "sí"},
                       {"visual": "3d_scene", "scene3d_quality": "ultra"}, {"visual": "auto", "image": "../x.png"}):
            with self.subTest(change=change):
                pkg = copy.deepcopy(base)
                pkg["scenes"][0].update(change)
                self.assertTrue(inkwave.validate_package(pkg))
        pkg = copy.deepcopy(base)
        pkg["scenes"][0].update(two_d)
        self.assertEqual(inkwave.validate_package(pkg), [])
        pkg["engine_policy"] = "magic"
        self.assertEqual(inkwave.validate_package(pkg), ["engine_policy debe ser manual o hybrid."])


if __name__ == "__main__":
    unittest.main()
