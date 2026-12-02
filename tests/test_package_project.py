"""R11: empaquetado del proyecto (nombre del ZIP, investigación y destino externo)."""
import os
import unittest
import zipfile

from _helpers import load, make_project, workdir
from scme.packager import package_project


class PackageProjectTests(unittest.TestCase):
    def setUp(self):
        self.root = make_project("paquete", load("plan_educativo.json"))

    def test_dot_uses_folder_name(self):
        old = os.getcwd()
        os.chdir(self.root)
        try:
            rep = package_project(".")
        finally:
            os.chdir(old)
        self.assertEqual(rep["zip"], f"deliverables/{self.root.resolve().name}-paquete.zip")
        with zipfile.ZipFile(self.root / rep["zip"]) as z:
            self.assertNotIn(rep["zip"], z.namelist(), "el ZIP no se incluye a sí mismo")

    def test_research_in_subfolder_is_included_and_root_wins(self):
        (self.root / "research").mkdir(exist_ok=True)
        (self.root / "research" / "research.json").write_text("{}", encoding="utf-8")
        with zipfile.ZipFile(self.root / package_project(self.root)["zip"]) as z:
            self.assertIn("research/research.json", z.namelist())
        (self.root / "research.json").write_text("{}", encoding="utf-8")
        with zipfile.ZipFile(self.root / package_project(self.root)["zip"]) as z:
            self.assertIn("research.json", z.namelist())
            self.assertNotIn("research/research.json", z.namelist())

    def test_out_outside_project(self):
        out = workdir("paquete-fuera") / "nuevo" / "x.zip"
        rep = package_project(self.root, out)
        self.assertTrue(out.is_file())
        self.assertEqual(rep["zip"], str(out.resolve()))


if __name__ == "__main__":
    unittest.main()
