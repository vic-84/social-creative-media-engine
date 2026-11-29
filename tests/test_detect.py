"""T01, M08: detección sin inventar disponibilidad."""
import unittest

import _helpers  # noqa: F401  (agrega scripts/ al path)
from unittest import mock

from scme import detect


class DetectTests(unittest.TestCase):
    def test_report_shape(self):
        rep = detect.detect_all(skip_slow=True)
        for key in ("ffmpeg", "ffprobe", "python", "sapi_local", "comfyui_local", "faster_whisper_local", "ai_video", "publication"):
            self.assertIn(key, rep["tools"])
            self.assertIn(rep["tools"][key]["status"], ("disponible", "detectado_no_iniciado", "contrato", "ausente"))
        self.assertEqual(rep["tools"]["publication"]["status"], "contrato")
        self.assertFalse(rep["tools"]["ai_video"]["available"])
        self.assertIsInstance(detect.summarize(rep), str)

    def test_missing_tool_is_absent(self):
        with mock.patch.object(detect, "which", return_value=None):
            res = detect.detect_ffmpeg()
        self.assertEqual(res["ffmpeg"]["status"], "ausente")
        self.assertFalse(res["ffmpeg"]["available"])

    def test_comfy_down_not_available(self):
        with mock.patch.object(detect, "comfyui_url", return_value="http://127.0.0.1:9"):
            info = detect.detect_comfyui()
        self.assertNotEqual(info["status"], "disponible")


if __name__ == "__main__":
    unittest.main()
