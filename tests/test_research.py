"""M01, M20 · R01, R02."""
import copy
import unittest

from _helpers import load
from scme.research import validate_research


class ResearchTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(validate_research(load("research_hipotetico.json"))["ok"])

    def test_fact_without_source(self):
        r = copy.deepcopy(load("research_hipotetico.json"))
        r["claims"][0]["source_ids"] = []
        self.assertFalse(validate_research(r)["ok"])

    def test_comparables(self):
        r = {"sources": [], "claims": [], "comparables": [
            {"profile": "@x", "url": "https://www.instagram.com/reel/abc/", "date_checked": "2026-11-24", "profile_median": {"value": 1000, "n": 9}, "observed_from": "video"},
            {"profile": "@y", "date_checked": "2026-11-24", "observed_from": "descripcion", "hook_transcript": "texto"},
            {"profile": "@z", "date_checked": "2026-11-24", "observed_from": "video", "followers_gained": 500}]}
        rep = validate_research(r)
        errs = " ".join(rep["errors"])
        self.assertIn("excluir fijados", errs)
        self.assertIn("transcripción del gancho", errs)
        self.assertIn("no es público", errs)

    def test_trends(self):
        r = {"trends": [{"name": "audio viral", "date_observed": "2026-11-28", "evidence": [{"url": "https://a.example"}], "confidence": "alta", "metric": None}]}
        errs = " ".join(validate_research(r)["errors"])
        self.assertIn("2 evidencias", errs)
        self.assertIn("viralidad", errs)


if __name__ == "__main__":
    unittest.main()
