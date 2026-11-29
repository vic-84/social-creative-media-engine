"""M04: voz sintética genérica local (SAPI). Prueba real; se omite con motivo si no hay motor."""
import unittest

from _helpers import HAS_SAPI, workdir
from scme.adapters import sapi_tts


class SsmlTests(unittest.TestCase):
    def test_pauses_and_actions(self):
        ssml = sapi_tts.to_ssml("Hola / mira [deja oír el film] así <quedó>", "es-MX", "low")
        self.assertIn('<break time="400ms"/>', ssml)
        self.assertIn('<break time="700ms"/>', ssml)
        self.assertNotIn("deja oír", ssml)
        self.assertIn("&lt;quedó&gt;", ssml)
        self.assertIn('pitch="low"', ssml)


@unittest.skipUnless(HAS_SAPI, "SAPI no disponible (no es Windows o SCME_TEST_REAL=0)")
class SapiRealTests(unittest.TestCase):
    def test_synthesize_and_rate_control(self):
        d = workdir("tts")
        text = "La luz del Sol es blanca. / ¿Por qué el cielo no?"
        normal = sapi_tts.synthesize(text, d / "normal.wav", rate=0)
        fast = sapi_tts.synthesize(text, d / "rapida.wav", rate=4)
        self.assertEqual(normal["origin"], "sintetica_generica")
        self.assertGreater(normal["duration"], 1.0)
        self.assertLess(fast["duration"], normal["duration"])  # el control rate es real


if __name__ == "__main__":
    unittest.main()
