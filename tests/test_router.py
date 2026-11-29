"""M27 Model Router, M21 fallback de video IA, T02."""
import json
import unittest

from _helpers import workdir
from scme.router import record, route


def tools(**status):
    base = {k: {"status": "ausente"} for k in ("comfyui_local", "py_PIL", "blender", "ffmpeg", "sapi_local", "faster_whisper_local", "ai_video")}
    base["ai_video"] = {"status": "contrato"}
    base.update({k: {"status": v} for k, v in status.items()})
    return {"tools": base}


class RouterTests(unittest.TestCase):
    def test_first_available(self):
        r = route("image", tools(comfyui_local="disponible", py_PIL="disponible"))
        self.assertEqual(r["engine"], "comfyui_local")
        self.assertFalse(r["degraded"])

    def test_degradation_declared(self):
        r = route("image", tools(comfyui_local="detectado_no_iniciado", py_PIL="disponible"))
        self.assertEqual(r["engine"], "pillow")
        self.assertTrue(r["degraded"])
        self.assertEqual(r["delivered"], "composed_graphic")

    def test_ai_video_fallback(self):
        r = route("image_to_video", tools(ffmpeg="disponible"))
        self.assertEqual(r["engine"], "ffmpeg_camera_move")
        self.assertEqual(r["delivered"], "camera_move_on_still")
        # Regresión hallada en evals: sin escena aplicable, Blender no es un fallback honesto (p. ej. un dragón sobre una ciudad).
        r = route("image_to_video", tools(ffmpeg="disponible", blender="disponible"))
        self.assertEqual(r["delivered"], "camera_move_on_still")
        self.assertIn({"engine": "blender", "status": "sin_escena_aplicable"}, r["tried"])
        r = route("image_to_video", tools(ffmpeg="disponible", blender="disponible"), blender_scene="planet_system")
        self.assertEqual(r["delivered"], "real_animation_3d")

    def test_terminal_fallbacks(self):
        r = route("edit_video", tools())
        self.assertEqual(r["engine"], "partial_package")
        self.assertTrue(r["blocked"])
        self.assertEqual(route("tts", tools())["engine"], "recording_guide")

    def test_record(self):
        d = workdir("router-record")
        (d / "project.json").write_text("{}", encoding="utf-8")
        record(d, route("image", tools(py_PIL="disponible")))
        data = json.loads((d / "project.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["degradations"]), 1)


if __name__ == "__main__":
    unittest.main()
