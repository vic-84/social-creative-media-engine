"""Memoria de resultados: cualquier nicho, sin mezclar cuentas ni inventar patrones."""
import json
import os
import random
import unittest
from datetime import datetime, timedelta
from unittest import mock

from _helpers import workdir
from scme import results
from scme.errors import ValidationFailed
from test_base_profile import cli


def day(ago):
    return (datetime.now() - timedelta(days=ago)).strftime("%Y-%m-%d")


def post(i, account, hook, saves, topic="tema", **extra):
    return {"pieza": f"{account}-{i}", "cuenta": account, "plataforma": "instagram", "corte": "7d", "formato": "reel", "gancho": hook,
            "tema": topic, "alcance": 1000 + i, "guardados": saves, **extra}


class ResultsTests(unittest.TestCase):
    def setUp(self):
        self.home = workdir("resultados")
        env = mock.patch.dict(os.environ, {"SCME_HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)

    def two_accounts(self):
        """En la cuenta de cocina gana la pregunta; en la de fitness, el error."""
        for i in range(16):
            results.record(post(i, "cocina", "pregunta" if i % 2 else "error", 60 + i if i % 2 else 10 + i))
            results.record(post(i, "fitness", "pregunta" if i % 2 else "error", 10 + i if i % 2 else 60 + i))

    def test_each_account_learns_its_own_winner(self):
        self.two_accounts()
        for (account, _), group in results.groups(results.load()).items():
            best = [h for h in results.analyze(group, "guardados")["hallazgos"] if h["efecto"] == "mejor"]
            self.assertEqual([(h["valor"], h["nivel"]) for h in best], [("pregunta" if account == "cocina" else "error", "patron")])

    def test_next_piece_receives_the_lessons_without_changing_parameters(self):
        before = json.loads(cli("config", "tema=La lluvia", "--json")[1])
        self.two_accounts()
        out = cli("config", "tema=La lluvia")[1]
        self.assertIn("cuenta cocina", out)
        self.assertIn("Lo que pida el usuario manda", out)
        self.assertEqual(before["params"], json.loads(cli("config", "tema=La lluvia", "--json")[1])["params"])

    def test_random_data_rarely_becomes_a_pattern(self):
        rng, false = random.Random(3), 0
        for _ in range(30):
            posts = [{"pieza": str(i), "formato": rng.choice(("reel", "post")), "gancho": rng.choice("abc"), "tema": rng.choice("xyz"),
                      "medidas": {"7d": {"alcance": rng.randint(100, 5000), "guardados": rng.randint(0, 40)}}} for i in range(15)]
            false += any(h["nivel"] == "patron" for h in results.analyze(posts)["hallazgos"])
        self.assertLessEqual(false, 5)

    def test_few_posts_give_no_conclusions(self):
        for i in range(4):
            results.record(post(i, "nueva", "pregunta" if i % 2 else "error", 100 * (i % 2)))
        self.assertIn("No inventar conclusiones", results.text(results.load()))
        self.assertEqual(results.record({"pieza": "otra", "plataforma": "instagram"})["cuenta"], "nueva")

    def test_ads_and_ages_are_not_mixed(self):
        for i in range(4):
            results.record(post(i, "a", "x", 10 + i))
        results.record(post(8, "a", "x", 900, pagada="si"))
        results.record({**post(9, "a", "x", 900), "corte": "24h"})
        a = results.analyze(results.load())
        self.assertEqual((a["corte"], a["analizadas"], a["pagadas"]), ("7d", 4, 1))

    def test_record_completes_and_keeps_previous(self):
        results.record({"pieza": "r1", "plataforma": "Instagram", "formato": "Reel", "fecha": day(8)})
        self.assertEqual(results.pending(results.load()), ["r1 (7 días)"])
        results.record({"pieza": "r1", "plataforma": "instagram", "corte": "7d", "vistas": "1,200"})
        (only,) = results.load()
        self.assertEqual((only["formato"], only["medidas"]["7d"]["vistas"]), ("reel", 1200))
        self.assertEqual(results.pending(results.load()), [])
        self.assertEqual(results.remove("r1"), 1)
        self.assertTrue((self.home / "resultados.anterior.json").exists())

    def test_pending_is_recognizable(self):
        results.record({"pieza": "AbC123xyz", "plataforma": "instagram", "formato": "carrusel", "tema": "humor", "fecha": day(8)})
        self.assertEqual(results.pending(results.load()), [f"carrusel de humor del {day(8)} [AbC123xyz] (7 días)"])

    def test_two_viewers_do_not_beat_a_real_audience(self):
        for i, (reach, likes) in enumerate(((2, 1), (2, 0), (3, 0), (1000, 60), (900, 20), (800, 10))):
            results.record({"pieza": f"p{i}", "plataforma": "instagram", "corte": "7d", "alcance": reach, "likes": likes})
        for goal in (None, "likes"):
            order = [p["pieza"] for p in results.analyze(results.load(), goal)["publicaciones"]]
            self.assertEqual(order[:3], ["p3", "p4", "p5"])

    def test_public_numbers_without_reach_are_ranked_as_counts(self):
        for i in range(6):
            results.record({"pieza": f"p{i}", "plataforma": "instagram", "corte": "total", "likes": i, "comentarios": 0})
        a = results.analyze(results.load())
        self.assertEqual((a["base"], a["analizadas"], a["publicaciones"][0]["pieza"]), (None, 6, "p5"))
        self.assertIn("sin alcance", results.text(results.load()))

    def test_traits_come_from_the_project(self):
        p = self.home / "pieza"
        cli("init", str(p), "tema=Cómo se forma un arcoíris", "formato=carrusel", "plataforma=instagram")
        (p / "plan.json").write_text(json.dumps({"hooks": [{"type": "pregunta"}], "chosen_hook": 0}), encoding="utf-8")
        self.assertEqual(cli("resultados", "registrar", "--project", str(p), "corte=24h", "alcance=50")[0], 0)
        (only,) = results.load()
        self.assertEqual((only["pieza"], only["formato"], only["gancho"]), ("pieza", "carrusel", "pregunta"))

    def test_import_export_file(self):
        f = self.home / "meta.csv"
        f.write_text("Identificador de la publicación,Hora de publicación,Tipo de publicación,Alcance,Me gusta,Veces que se guardó,Otra\n"
                     f"1,{day(20)},Reel,900,30,5,x\n2,{day(2)},Reel,100,3,0,x\n3,{day(30)},Carrusel,-4,3,0,x\n", encoding="utf-8")
        rep = results.import_csv(f, platform="instagram")
        self.assertEqual((rep["guardadas"], len(rep["omitidas"]), rep["columnas_no_usadas"]), (1, 2, ["Otra"]))
        self.assertEqual(results.load()[0]["medidas"], {"total": {"alcance": 900, "likes": 30, "guardados": 5}})

    def test_bad_input(self):
        for bad in ({"pieza": "x"}, {"rara": "1", "pieza": "x", "plataforma": "y"}, {"pieza": "x", "plataforma": "y", "alcance": "9"},
                    {"pieza": "x", "plataforma": "y", "corte": "7d", "alcance": "-9"}, {"pieza": "x", "plataforma": "y", "fuente": "fixture"},
                    {"pieza": "x", "plataforma": "y", "fecha": "mañana"}):
            with self.subTest(bad), self.assertRaises(ValidationFailed):
                results.record(bad)
        self.assertEqual(results.load(), [])


if __name__ == "__main__":
    unittest.main()
