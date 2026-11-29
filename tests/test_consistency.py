"""M05, M36, M37."""
import copy
import unittest

from _helpers import HAS_PIL, load, workdir
from scme.consistency import check, check_images, contrast_ratio


class ConsistencyTests(unittest.TestCase):
    def test_valid_brief(self):
        self.assertTrue(check(load("brief.example.json"), load("plan.example.json"))["ok"])

    def test_missing_storyboard_and_subject(self):
        brief, plan = copy.deepcopy(load("brief.example.json")), copy.deepcopy(load("plan.example.json"))
        brief["storyboard"] = brief["storyboard"][:2]
        plan["scenes"][0]["subjects"] = ["personaje_inexistente"]
        errs = " ".join(check(brief, plan)["errors"])
        self.assertIn("sin fila de storyboard", errs)
        self.assertIn("biblia visual", errs)

    def test_contrast(self):
        self.assertGreater(contrast_ratio("#000000", "#FFFFFF"), 20)
        brief = copy.deepcopy(load("brief.example.json"))
        brief["art_direction"]["contrast_pairs"] = [{"text": "#777777", "background": "#888888"}]
        self.assertFalse(check(brief, load("plan.example.json"))["ok"])

    @unittest.skipUnless(HAS_PIL, "Pillow no disponible")
    def test_palette_distance(self):
        from PIL import Image
        d = workdir("consistency")
        Image.new("RGB", (64, 64), "#16191F").save(d / "ok.png")
        Image.new("RGB", (64, 64), "#00FF00").save(d / "off.png")
        res = {r["image"]: r["status"] for r in check_images([d / "ok.png", d / "off.png"], ["#16191F", "#F7F4EF"])}
        self.assertEqual(res, {"ok.png": "ok", "off.png": "aviso"})


if __name__ == "__main__":
    unittest.main()
