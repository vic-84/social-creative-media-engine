"""M02: calendario experimental equilibrado."""
import unittest

from _helpers import SKILL, workdir
from scme import content_calendar as cal


class CalendarTests(unittest.TestCase):
    def test_generate_balanced(self):
        rows = cal.generate("2026-11-30", 30, {"A": "13:00", "B": "19:30"}, "America/Mexico_City")
        rep = cal.validate(rows)
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["slots"], {"A": 15, "B": 15})
        for wd in cal.DAYS_ES:
            self.assertEqual({r["franja"] for r in rows if r["dia_semana"] == wd}, {"A", "B"})
        self.assertTrue(all(r["base_horario"] == "Prueba sin Insights" for r in rows))
        self.assertTrue(all(r[c] == "" for r in rows for c in cal.METRIC_COLS))

    def test_reference_calendar_is_compatible(self):
        rows = cal.read_csv(SKILL / "tests" / "fixtures" / "calendario-ejemplo.csv")
        self.assertEqual(list(rows[0].keys()), cal.COLUMNS)
        self.assertTrue(cal.validate(rows)["ok"])

    def test_unbalanced(self):
        rows = cal.generate("2026-11-30", 10)
        for r in rows:
            r["franja"] = "A"
        rows[0]["franja"] = "B"
        self.assertFalse(cal.validate(rows)["ok"])

    def test_write(self):
        out = workdir("calendar") / "cal.csv"
        cal.write_csv(cal.generate("2026-12-01", 7), out)
        self.assertEqual(len(cal.read_csv(out)), 7)


if __name__ == "__main__":
    unittest.main()
