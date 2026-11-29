"""M32, M24."""
import unittest

from _helpers import HAS_PIL, workdir
from scme.platforms import reframe, spec


class PlatformTests(unittest.TestCase):
    def test_specs_declare_verification(self):
        s = spec("instagram", "reel")
        self.assertEqual((s["width"], s["height"]), (1080, 1920))
        self.assertEqual(s["verified"]["dimensions"]["source"], "SCME-MAESTRO-v1.0.0 §9")
        self.assertEqual(s["verified"]["caption_limit"], "por_verificar")
        c = spec("instagram", "carrusel")
        self.assertEqual((c["width"], c["height"], c["slides_default"]), (1080, 1350, 7))
        self.assertIn("warning", spec("mastodon", "reel"))
        self.assertEqual(spec("youtube", "reel")["format"], "short")

    @unittest.skipUnless(HAS_PIL, "Pillow no disponible")
    def test_reframe(self):
        from PIL import Image
        d = workdir("reframe")
        Image.new("RGB", (1080, 1920), "#3A6EA5").save(d / "v.png")
        for mode in ("cover", "fit_blur"):
            out = reframe(d / "v.png", d / f"{mode}.png", 1080, 1350, mode)
            with Image.open(out) as im:
                self.assertEqual(im.size, (1080, 1350))


if __name__ == "__main__":
    unittest.main()
