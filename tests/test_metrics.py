"""M11, M30 · R17."""
import unittest

from _helpers import FIXTURES, SKILL, workdir
from scme import metrics


class MetricsTests(unittest.TestCase):
    def setUp(self):
        self.rows = metrics.load_csv(FIXTURES / "metrics_fixture.csv")

    def test_report_separates_platforms_and_ages(self):
        rep = metrics.report(self.rows)
        self.assertTrue(rep["fixture"])
        self.assertIn("fixture", rep["notes"][0])
        self.assertEqual(set(rep["platforms"]), {"instagram", "facebook"})
        cortes = {c["corte"] for c in rep["platforms"]["instagram"]["comparaciones"]}
        self.assertEqual(cortes, {"24h", "7d"})
        r24 = metrics.report(self.rows, "24h")
        ig = r24["platforms"]["instagram"]["comparaciones"][0]
        self.assertEqual(ig["metrica"], "guardados_por_mil")
        self.assertEqual(ig["variantes"]["A"]["n"], 2)
        self.assertEqual(ig["nivel"], "observacion")
        row = metrics.enrich(self.rows[0])
        self.assertEqual(row["guardados_por_mil"], 12.0)
        self.assertAlmostEqual(row["retencion_media"], 9 / 17, places=3)

    def test_learning_rejects_fixture(self):
        res = metrics.learn(metrics.report(self.rows), workdir("learn"))
        self.assertFalse(res["accepted"])

    def test_learning_from_real_rows_is_proposal_only(self):
        real = [dict(r, fuente="insights") for r in self.rows]
        res = metrics.learn(metrics.report(real, "24h"), workdir("learn-real"))
        self.assertTrue(res["accepted"])
        self.assertTrue(all(p["approved"] is False for p in res["proposals"]))

    def test_reference_calendar_without_data(self):
        self.assertEqual(metrics.load_csv(SKILL / "tests" / "fixtures" / "calendario-ejemplo.csv"), [])

    def test_negative_values_rejected(self):
        d = workdir("metrics-neg")
        (d / "m.csv").write_text("pieza,plataforma,objetivo,corte,fuente,alcance\n1,instagram,guardados,24h,manual,-5\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            metrics.load_csv(d / "m.csv")


if __name__ == "__main__":
    unittest.main()
