"""Perfil base: se pregunta una vez, sirve en todos los proyectos y no limita los temas."""
import contextlib
import io
import os
import unittest
from unittest import mock

from _helpers import SKILL, workdir
from scme import base_profile as bp
from scme.cli import main
from scme.errors import PrivacyViolation, ValidationFailed


def cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(args))
    return code, out.getvalue() + err.getvalue()


class BaseProfileTests(unittest.TestCase):
    def setUp(self):
        self.home = workdir("perfil")
        env = mock.patch.dict(os.environ, {"SCME_HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)

    def test_asks_only_the_first_time(self):
        code, out = cli("config", "tema=El medio ambiente")
        self.assertEqual(code, 0)          # preguntar nunca bloquea el trabajo
        self.assertIn("PRIMERA VEZ", out)
        self.assertEqual(cli("perfil", "guardar", "nicho=Repostería casera", "condiciones=mínimo 12")[0], 0)
        for args in (("config", "tema=El medio ambiente"), ("config",)):
            _, out = cli(*args)
            self.assertNotIn("PRIMERA VEZ", out)
            self.assertIn("Repostería casera", out)

    def test_other_topics_are_not_changed_by_the_niche(self):
        project = self.home / "pieza"
        before = cli("config", "tema=El medio ambiente", "--json")[1]
        cli("perfil", "guardar", "nicho=Repostería casera")
        after = cli("config", "tema=El medio ambiente", "--json", "--project", str(project))[1]
        drop = lambda s: [x for x in s.splitlines() if '"created"' not in x]  # noqa: E731
        self.assertEqual(drop(before), drop(after))
        for path in project.rglob("*.json"):
            self.assertNotIn("Repostería", path.read_text(encoding="utf-8"))   # privado: no viaja en el proyecto

    def test_skip_is_remembered_and_can_be_changed(self):
        self.assertEqual(cli("perfil", "omitir")[0], 0)
        self.assertNotIn("PRIMERA VEZ", cli("config", "tema=La lluvia")[1])
        bp.save({"nicho": "Jardinería"})
        self.assertNotIn("omitido", bp.get())
        self.assertEqual(bp.skip()["nicho"], "Jardinería")   # omitir no borra lo ya guardado

    def test_update_keeps_the_rest_and_versions(self):
        bp.save({"nicho": "Gorras", "tono": "cercano", "redes": "Facebook"})
        data = bp.save({"tono": "directo", "redes": ""}, "lo pidió")
        self.assertEqual((data["nicho"], data["tono"], data["version"]), ("Gorras", "directo", 2))
        self.assertNotIn("redes", data)
        self.assertIn("sin dato", bp.summary(data))
        self.assertIn("no supongas el país", bp.summary(data))
        self.assertNotIn("no supongas el país", bp.summary(bp.save({"zona": "Lima, Perú, en español"})))
        self.assertTrue(bp.forget())
        self.assertIsNone(bp.get())

    def test_errors(self):
        for values in ({"tono": "cercano"}, {"nicho": "x", "clave_rara": "y"}):
            with self.assertRaises(ValidationFailed):
                bp.save(values)
        self.assertEqual(cli("perfil", "guardar", "sin-igual")[0], 3)
        with mock.patch.dict(os.environ, {"SCME_HOME": str(SKILL / "x")}), self.assertRaises(PrivacyViolation):
            bp.folder()
        self.assertEqual(cli("perfil")[0], 2)


if __name__ == "__main__":
    unittest.main()
