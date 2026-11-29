"""R11, RV6, RV7: el paquete distribuible no lleva audio privado, credenciales ni rutas absolutas."""
import shutil
import unittest
import zipfile

from _helpers import SKILL, workdir
from scme.errors import PrivacyViolation
from scme.packager import package_skill, scan, skill_files


class PackagerTests(unittest.TestCase):
    def test_clean_skill_has_no_findings(self):
        self.assertEqual(scan(SKILL, skill_files(SKILL)), [])

    def test_package_zip(self):
        res = package_skill(workdir("pkg"))
        with zipfile.ZipFile(res["zip"]) as z:
            names = z.namelist()
        self.assertIn("social-creative-media-engine/SKILL.md", names)
        self.assertIn("social-creative-media-engine/private-data-schema/consent/.gitkeep", names)
        self.assertFalse([n for n in names if n.endswith((".wav", ".mp3", ".pyc"))])

    def test_dirty_copy_is_rejected(self):
        work = workdir("pkg-dirty")
        copy = work / "skill"
        shutil.copytree(SKILL, copy, ignore=shutil.ignore_patterns("__pycache__", "references"))
        (copy / "voz-privada.wav").write_bytes(b"RIFF0000WAVE")
        (copy / ".env").write_text("TOKEN=x", encoding="utf-8")
        (copy / "notas.md").write_text("clave " + "sk-" + "Z" * 30 + "\nruta C:" + "\\Users\\alguien\\x", encoding="utf-8")
        (copy / "private-data-schema" / "consent" / "consent.json").write_text("{}", encoding="utf-8")
        (copy / "profiles").mkdir()
        (copy / "profiles" / "voice-profile.json").write_text("{}", encoding="utf-8")
        issues = {f["issue"] for f in scan(copy, skill_files(copy))}
        self.assertTrue(any("audio" in i for i in issues))
        self.assertTrue(any("credenciales" in i for i in issues))
        self.assertTrue(any("secreto" in i for i in issues))
        self.assertTrue(any("ruta absoluta" in i for i in issues))
        self.assertTrue(any("dato privado" in i for i in issues))
        with self.assertRaises(PrivacyViolation):
            package_skill(work / "out", copy)


if __name__ == "__main__":
    unittest.main()
