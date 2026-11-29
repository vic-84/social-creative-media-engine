"""M39, M40, M42 · RV1–RV8."""
import unittest

from _helpers import workdir
from scme.errors import ConsentRequired
from scme.voice_profile import VoiceStore


class VoiceProfileTests(unittest.TestCase):
    def setUp(self):
        self.store = VoiceStore(workdir("voice") / ".scme-private")
        self.store.init()

    def test_consent_required(self):
        sample = workdir("voice-sample") / "muestra.txt"
        sample.write_text("Mira el borde. Así quedó.", encoding="utf-8")
        with self.assertRaises(ConsentRequired):
            self.store.add_sample(sample)
        with self.assertRaises(ConsentRequired):
            self.store.feedback("avoid+=checa", "x", approved=True)
        with self.assertRaises(ConsentRequired):
            self.store.consent(["escritura"], yes=False)

    def test_feedback_and_rollback(self):
        self.store.consent(["escritura", "muestras"], yes=True)
        self.assertEqual(self.store.profile()["version"], 1)
        prop = self.store.feedback("avoid+=checa", "propuesta", approved=False)
        self.assertEqual(prop["status"], "propuesta")
        self.assertEqual(self.store.profile()["version"], 1)
        res = self.store.feedback("avoid+=checa; habitual_words+=revisa", "corrección del usuario", approved=True)
        self.assertEqual(res["version"], 2)
        self.assertIn("no es entrenamiento", res["message"])
        self.assertNotIn("entrenad", res["message"].replace("no es entrenamiento", ""))
        diff = self.store.diff(1, 2)
        self.assertIn("habitual_words", diff)
        rb = self.store.rollback(1)
        self.assertEqual(rb["version"], 3)
        cur = self.store.profile()
        self.assertNotIn("revisa", cur["habitual_words"])
        self.assertEqual(cur["restored_from"], 1)
        self.assertEqual(self.store.versions(), [1, 2, 3])

    def test_disable_delete_revoke(self):
        self.store.consent(["escritura", "muestras"], yes=True)
        sample = workdir("voice-sample2") / "toma.txt"
        sample.write_text("muestra", encoding="utf-8")
        self.store.add_sample(sample)
        self.assertTrue(sample.exists())  # copia, no mueve
        self.store.disable()
        with self.assertRaises(ConsentRequired):
            self.store.feedback("avoid+=x", "y", approved=True)
        self.store.enable()
        with self.assertRaises(ConsentRequired):
            self.store.delete_samples(yes=False)
        self.assertEqual(self.store.delete_samples(yes=True)["removed"], 1)
        self.store.revoke()
        with self.assertRaises(ConsentRequired):
            self.store.require("escritura")

    def test_analyze(self):
        a = VoiceStore.analyze("Aquí se ve cómo quedó. Todo empezó con este archivo. Mira el borde. ¿Lo ves?")
        self.assertEqual(a["sentences"], 4)
        self.assertGreater(a["second_person_markers"], 0)


if __name__ == "__main__":
    unittest.main()
