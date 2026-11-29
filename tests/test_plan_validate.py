"""M03, M13–M19, M34, M38 · R01, R03–R05, R08."""
import copy
import unittest

from _helpers import load
from scme.plan_validate import validate_plan


class PlanValidateTests(unittest.TestCase):
    def setUp(self):
        self.plan = load("plan_educativo.json")

    def assertError(self, plan, fragment):
        rep = validate_plan(plan)
        self.assertFalse(rep["ok"], rep)
        self.assertTrue(any(fragment in e for e in rep["errors"]), rep["errors"])

    def test_valid_plans(self):
        for name in ("plan_educativo.json", "plan_hipotetico.json", "plan.example.json", "carousel.example.json"):
            with self.subTest(name):
                self.assertTrue(validate_plan(load(name))["ok"], validate_plan(load(name))["errors"])

    def test_hooks(self):
        p = copy.deepcopy(self.plan); p["hooks"] = p["hooks"][:2]
        self.assertError(p, "al menos 3 ganchos")
        p = copy.deepcopy(self.plan); p["hooks"][1]["line"] = "No vas a creer lo que pasa"
        self.assertError(p, "clickbait")
        p = copy.deepcopy(self.plan); p["chosen_hook_reason"] = ""
        self.assertError(p, "chosen_hook_reason")
        p = copy.deepcopy(self.plan); p["scenes"][0]["role"] = "contexto"
        self.assertError(p, "escena 1 debe ser el gancho")

    def test_timing(self):
        p = copy.deepcopy(self.plan); p["duration"] = 31
        self.assertError(p, "no coincide")
        p = copy.deepcopy(self.plan); p["scenes"][1]["seconds"] = 3; p["duration"] = 26
        self.assertError(p, "fuera de 4–40")
        p = copy.deepcopy(self.plan); p["scenes"][2]["narration"] = " ".join(["palabra"] * 30)
        self.assertError(p, "no se pueden decir")

    def test_structure(self):
        p = copy.deepcopy(self.plan); p["scenes"][-1]["role"] = "desarrollo"
        self.assertError(p, "última escena")

    def test_problem_or_answer(self):
        p = copy.deepcopy(self.plan); p.pop("problem"); p.pop("answer")
        self.assertError(p, "problem")
        p = copy.deepcopy(self.plan); p["problem"]["causes"] = []
        self.assertError(p, "causes")

    def test_promise(self):
        p = copy.deepcopy(self.plan); p["promise"] = ""
        self.assertError(p, "promise")
        p = copy.deepcopy(self.plan); p["resolution"]["scene"] = 1
        self.assertError(p, "resolution.scene")

    def test_retention(self):
        p = copy.deepcopy(self.plan); p["retention_forecast"]["type"] = "dato"
        self.assertError(p, "hipotesis")
        p = copy.deepcopy(self.plan); p["scenes"][1]["reveal"] = ""
        self.assertError(p, "reveal")
        p = copy.deepcopy(self.plan); p["scenes"][1]["open_loop"] = {"question": "¿y?", "closes_at": 1}
        self.assertError(p, "open_loop")

    def test_visuals(self):
        p = copy.deepcopy(self.plan); p["scenes"][0]["visual"]["kind"] = "foto"
        self.assertError(p, "visual.kind")
        p = copy.deepcopy(self.plan); p.pop("illustration_notice"); p["scenes"][0].pop("label")
        self.assertError(p, "etiqueta de recreación")

    def test_motion_has_function_and_kind(self):
        p = copy.deepcopy(self.plan); p["scenes"][0]["motion"]["purpose"] = ""
        self.assertError(p, "purpose")
        p = copy.deepcopy(self.plan); p["scenes"][0]["motion"]["kind"] = "real_animation"
        self.assertError(p, "zoom no es animación")

    def test_cta(self):
        p = copy.deepcopy(self.plan); p["cta"]["goal"] = "cotizaciones"
        self.assertError(p, "CTA persigue")
        p = copy.deepcopy(self.plan); p["cta"]["text"] = ""
        self.assertError(p, "cta.text")

    def test_claims_need_sources(self):
        p = copy.deepcopy(self.plan); p["claims"][0]["source_ids"] = []
        self.assertError(p, "sin fuente")
        p = copy.deepcopy(self.plan); p["sources"][0].pop("date_accessed")
        self.assertError(p, "date_accessed")

    def test_vfx_justified(self):
        p = copy.deepcopy(self.plan); p["scenes"][2]["vfx"] = [{"effect": "particulas", "justification": ""}]
        self.assertError(p, "justification")


if __name__ == "__main__":
    unittest.main()
