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

    WIDE = ("id,dia,plataforma,formato,objetivo,duracion_seg,franja,corte,alcance,alcance_24h,vistas_24h,tiempo_medio_24h_seg,likes_24h,"
            "alcance_no_seguidores_24h,retencion_24h,vistas_7d,guardados_rotos_7d\n")

    def wide(self, *rows):
        d = workdir("metrics-wide")
        (d / "m.csv").write_text(self.WIDE + "\n".join(rows) + "\n", encoding="utf-8")
        return d / "m.csv"

    def test_wide_calendar_keeps_every_metric(self):
        path = self.wide("G01,01,Instagram,Reel,Tiempo medio,20,A,,,1000,1500,9,40,600,45%,,", "L01,,,Reel,Compartidos y guardados,16,,,,,80,,,,,90,")
        rows = metrics.load_csv(path)
        a = metrics.enrich(rows[0])
        self.assertEqual((a["pieza"], a["tiempo_medio_seg"], a["likes"], a["alcance_no_seguidores"], a["retencion"]), ("G01", 9, 40, 600, 45))
        self.assertEqual((a["retencion_media"], a["likes_por_mil"], a["no_seguidores_pct"]), (0.45, 40.0, 60.0))
        self.assertEqual([(r["pieza"], r["corte"], r["vistas"], r["plataforma"]) for r in rows[1:]],
                         [("L01", "24h", 80, "sin_plataforma"), ("L01", "7d", 90, "sin_plataforma")])
        rep = metrics.report(rows)
        self.assertTrue(any("sin plataforma" in n for n in rep["notes"]))
        self.assertEqual(rep["platforms"]["sin_plataforma"]["comparaciones"][0]["metrica"], "compartidos_por_mil")
        self.assertTrue(any("Sin datos para medir" in n for n in rep["notes"]))
        self.assertIn("| G01 | 24h | 1000 | 1500 | 9 |", metrics.to_markdown(rep))
        self.assertEqual(metrics.unrecognized_columns(path), ["guardados_rotos_7d"])

    def test_unsuffixed_values_need_explicit_cut(self):
        self.assertEqual(metrics.load_csv(self.wide("G01,01,Instagram,Reel,Guardados,20,A,,500,,,,,,,,")), [])
        rows = metrics.load_csv(self.wide("G01,01,Instagram,Reel,Guardados,20,A,7d,500,,,,,,,,"))
        self.assertEqual([(r["corte"], r["alcance"]) for r in rows], [("7d", 500)])

    def test_negative_values_rejected(self):
        d = workdir("metrics-neg")
        (d / "m.csv").write_text("pieza,plataforma,objetivo,corte,fuente,alcance\n1,instagram,guardados,24h,manual,-5\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            metrics.load_csv(d / "m.csv")


if __name__ == "__main__":
    unittest.main()
