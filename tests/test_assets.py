"""M26, M29."""
import unittest

from _helpers import HAS_PIL, workdir
from scme.assets import Manifest


@unittest.skipUnless(HAS_PIL, "Pillow no disponible")
class AssetTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        self.root = workdir("assets")
        self.src = workdir("assets-src") / "foto del usuario.png"
        Image.new("RGB", (1080, 1920), "#FF9258").save(self.src)

    def test_add_copies_numbered_and_relative(self):
        m = Manifest(self.root)
        a = m.add(self.src, "scene_visual", 1, "usuario", "propia", "propio", label="gancho")
        self.assertEqual(a["path"], "assets/originals/01-gancho.png")
        self.assertTrue(self.src.exists())  # el original del usuario no se mueve
        self.assertEqual((a["width"], a["height"]), (1080, 1920))
        b = m.add(self.src, "scene_visual", 2, "usuario", "propia", "propio", label="contexto")
        self.assertTrue(b["path"].startswith("assets/originals/02-"))
        self.assertEqual(m.verify(), [])

    def test_verify_detects_changes(self):
        m = Manifest(self.root)
        a = m.add(self.src, "scene_visual", 1, label="x")
        (self.root / a["path"]).write_bytes(b"modificado")
        self.assertTrue(any("hash" in i["issue"] for i in m.verify()))

    def test_rights(self):
        m = Manifest(self.root)
        m.add(self.src, "scene_visual", 1, "tercero", None, None, label="sin-licencia")
        m.add(self.src, "scene_visual", 2, "usuario", "propia", "propio", label="ok")
        m.add(self.src, "scene_visual", 3, "tercero", "desconocida", "bloqueado", label="bloq")
        status = [r["status"] for r in m.rights()]
        self.assertEqual(status, ["incierto", "ok", "bloqueado"])
        self.assertIn("no certifica", m.rights()[0]["note"])


if __name__ == "__main__":
    unittest.main()
