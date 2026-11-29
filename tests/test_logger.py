"""T09: registro sin secretos."""
import json
import unittest
from pathlib import Path

from _helpers import workdir
from scme.logger import ProductionLogger, redact


class LoggerTests(unittest.TestCase):
    def test_redaction(self):
        fake_key = "sk-" + "a1B2c3D4e5F6g7H8i9J0k1L2"  # construido en tiempo de ejecución
        home = str(Path.home())
        data = redact({"api_key": "valor", "nota": f"usa {fake_key} y Bearer abc.def", "ruta": home + "\\Documents\\x.png", "lista": [{"token": "t"}]})
        text = json.dumps(data)
        self.assertNotIn(fake_key, text)
        self.assertNotIn("abc.def", text)
        self.assertNotIn(home.replace("\\", "\\\\"), text)
        self.assertEqual(data["api_key"], "[REDACTADO]")
        self.assertEqual(data["lista"][0]["token"], "[REDACTADO]")

    def test_jsonl(self):
        log = ProductionLogger(workdir("logger"))
        log.log("render", scene=1, password="secreto")
        rec = log.read()[0]
        self.assertEqual(rec["event"], "render")
        self.assertEqual(rec["password"], "[REDACTADO]")


if __name__ == "__main__":
    unittest.main()
