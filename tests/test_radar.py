"""Radar de nicho: evidencia obligatoria, sin repetir ideas y para cualquier nicho."""
import contextlib
import copy
import io
import json
import os
import unittest
from datetime import date, timedelta
from unittest import mock

from _helpers import workdir
from scme import base_profile as bp, radar, results
from scme.cli import main
from scme.errors import ValidationFailed


def day(offset=0):
    return (date.today() + timedelta(days=offset)).isoformat()


def idea(title, **kw):
    return {"titulo": title, "tema": "curiosidad", "gancho": "¿Lo ves?", "formato": "reel", "por_que": "Lo preguntan mucho.", "fuentes": ["S1"], **kw}


def research(*ideas):
    return {"sources": [{"id": "S1", "title": "Foro", "url": "https://example.org/a", "date_accessed": day()}], "ideas": list(ideas)}


def cli(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = main(list(args))
    return code, out.getvalue()


class RadarTests(unittest.TestCase):
    def setUp(self):
        self.home = workdir("radar")
        env = mock.patch.dict(os.environ, {"SCME_HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)
        bp.save({"nicho": "Repostería casera", "zona": "Mérida, México", "cuentas": "instagram @pan"})

    def test_brief_first_then_ideas(self):
        out = radar.text()
        self.assertIn("nunca revisado", out)
        self.assertIn("Mérida", out)
        radar.save(research(idea("Por qué se hunde el pastel")))
        out = radar.text()
        self.assertIn("Por qué se hunde el pastel", out)
        self.assertIn("https://example.org/a", out)
        self.assertNotIn("TOCA INVESTIGAR", out)

    def test_no_repeats(self):
        radar.save(research(idea("Por qué se hunde el pastel")))
        radar.mark(1, "descartada")
        results.record({"pieza": "Galletas que cambian de color", "plataforma": "instagram"})
        rep = radar.save(research(idea("¿Por qué se hunden los pasteles?"), idea("Galletas que cambian de color"),
                                  idea("Betún sin batidora"), idea("Betún sin la batidora")))
        self.assertEqual([i["titulo"] for i in rep["nuevas"]], ["Betún sin batidora"])
        self.assertEqual(len(rep["repetidas"]), 3)
        self.assertEqual(rep["nuevas"][0]["id"], 2)

    def test_different_ideas_are_kept(self):
        self.assertFalse(radar.same("Playera con ilusión de un hoyo", "Playera con ilusión de un cubo flotante"))
        self.assertFalse(radar.same("Cómo lavar una gorra", "Cómo lavar una playera blanca"))

    def test_evidence_is_required_and_nothing_is_half_saved(self):
        bad = [research(idea("Buena"), idea("Sin fuente", fuentes=[])), research(idea("Buena"), idea("Fuente falsa", fuentes=["S9"])),
               research(idea("Buena"), idea("Sin gancho", gancho=" ")), research(idea("Dato raro", viral=True)),
               research(idea("Fecha mala", caduca="pronto")), research()]
        old = research(idea("Vieja"))
        old["sources"][0]["date_accessed"] = day(-8)
        nodate = copy.deepcopy(old)
        nodate["sources"][0].pop("date_accessed")
        for r in (*bad, old, nodate):
            with self.subTest(r=r), self.assertRaises(ValidationFailed):
                radar.save(r)
        self.assertEqual(radar.load()["ideas"], [])

    def test_expired_and_old_review(self):
        radar.save(research(idea("Pastel de Navidad", caduca=day(-1))))
        out = radar.text()
        self.assertIn("No hay ideas sin usar", out)
        self.assertIn("No repetir: Pastel de Navidad", out)
        radar.save(research(idea("Pan sin horno")))
        data = radar.load()
        data["revisiones"] = {k: day(-9) for k in data["revisiones"]}
        radar._save(data)
        self.assertIn("hace 9 días", radar.text())
        self.assertIn("TOCA INVESTIGAR", radar.text())

    def test_other_niche_is_separate_and_ignores_my_profile(self):
        radar.save(research(idea("Pan sin horno")))
        out = radar.text("Gimnasios")
        self.assertNotIn("Pan sin horno", out)
        self.assertNotIn("Mérida", out)
        self.assertEqual(len(radar.save(research(idea("Pan sin horno")), "Gimnasios")["nuevas"]), 1)

    def test_no_niche(self):
        bp.forget()
        self.assertEqual(radar.notice(), "")
        with self.assertRaises(ValidationFailed):
            radar.text()

    def test_asks_and_stops_without_account_data(self):
        bp.forget()
        f = self.home / "i.json"
        f.write_text(json.dumps(research(idea("Pan sin horno"))), encoding="utf-8")
        for args in (("radar",), ("radar", "--nicho", "Personalización"), ("radar", "guardar", str(f), "--nicho", "Personalización")):
            code, out = cli(*args)
            self.assertEqual(code, 2)
            self.assertIn("ALTO", out)
            self.assertIn("país", out)
        self.assertEqual(radar.load()["ideas"], [])
        cli("perfil", "omitir")
        self.assertEqual(cli("radar", "--nicho", "Personalización")[0], 0)  # si no quiere responder, no se le bloquea

    def test_asks_which_account_and_how_to_see_it(self):
        self.assertIn("SIN NÚMEROS", radar.text())
        results.record({"pieza": "r1", "plataforma": "instagram", "corte": "7d", "alcance": 5})
        self.assertNotIn("SIN NÚMEROS", radar.text())
        self.assertIn("@pan", radar.text())
        self.assertNotIn("@pan", radar.text("Gimnasios"))
        bp.save({"cuentas": ""})
        code, out = cli("radar")
        self.assertEqual(code, 2)
        self.assertIn("capturas", out)
        self.assertIn("contraseña", out)
        self.assertEqual(cli("radar", "--nicho", "Gimnasios")[0], 0)
        bp.save({"cuentas": "ninguna"})
        code, out = cli("radar")
        self.assertEqual((code, "SIN NÚMEROS" in out), (0, False))

    def test_card(self):
        code, out = cli("perfil", "tarjeta")
        self.assertEqual(code, 0)
        self.assertIn("nicho: Repostería casera | zona: Mérida, México", out)
        bp.forget()
        self.assertNotEqual(cli("perfil", "tarjeta")[0], 0)

    def test_cli(self):
        f = self.home / "i.json"
        f.write_text(json.dumps(research(idea("Pan sin horno"))), encoding="utf-8")
        self.assertIn("Ideas nuevas: 1", cli("radar", "guardar", str(f))[1])
        self.assertIn("RADAR: 1 ideas", cli("config", "tema=Volcanes")[1])
        self.assertIn("usada", cli("radar", "usar", "1")[1])
        self.assertNotIn("RADAR:", cli("config", "tema=Volcanes")[1])
        self.assertIn("nueva", cli("radar", "recuperar", "1")[1])
        self.assertNotEqual(cli("radar", "usar", "99")[0], 0)


if __name__ == "__main__":
    unittest.main()
