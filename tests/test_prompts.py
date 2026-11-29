"""M22, M35, M36."""
import copy
import unittest

from _helpers import load
from scme.prompts import build


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.brief = copy.deepcopy(load("brief.example.json"))
        self.brief["style"] = {"id": "voxel_clasico"}
        self.brief["continuity_bible"]["subjects"]["robot"] = {"descriptors": ["robot de bloques naranja", "ojos cuadrados azules", "antena corta", "cuerpo cúbico"], "seed": 77}
        self.plan = copy.deepcopy(load("plan_educativo.json"))
        for s in self.plan["scenes"]:
            s["visual"]["kind"] = "generada"
            s["subjects"] = ["robot"]
        self.plan["scenes"][0]["camera"] = {"shot": "macro", "lens_mm": 50, "lighting": "lateral_suave", "composition": "tercios"}

    def test_descriptors_repeated(self):
        out = build(self.brief, self.plan, "flux")
        self.assertEqual(len(out["scenes"]), len(self.plan["scenes"]))
        for p in out["scenes"]:
            self.assertIn("robot de bloques naranja", p["positive"])
            self.assertIn("blocky voxel world", p["positive"])
            self.assertIn("no official game or franchise assets", p["positive"])
            self.assertEqual(p["seed"], 77)
            self.assertEqual(p["negative"], "")
        self.assertEqual(out["width"] % 8, 0)
        self.assertEqual(out["height"] % 8, 0)

    def test_camera_in_prompt(self):
        out = build(self.brief, self.plan, "flux")
        self.assertIn("50mm lens", out["scenes"][0]["positive"])
        self.assertIn("lateral suave lighting", out["scenes"][0]["positive"])

    def test_sd_negative(self):
        self.assertTrue(build(self.brief, self.plan, "sdxl")["scenes"][0]["negative"])


if __name__ == "__main__":
    unittest.main()
