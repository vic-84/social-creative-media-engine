"""M07: montaje real con FFmpeg sobre recursos compuestos (sin voz, rápido)."""
import json
import unittest

from _helpers import HAS_FFMPEG, HAS_PIL, add_composed_images, load, make_project
from scme.adapters import ffmpeg as ff
from scme.render import render_reel, write_srt


class SrtTests(unittest.TestCase):
    def test_srt_blocks(self):
        import tempfile
        from pathlib import Path
        out = Path(tempfile.mkdtemp()) / "x.srt"
        path, blocks = write_srt(load("plan_educativo.json"), out)
        self.assertEqual(blocks, 5)
        self.assertIn("00:00:04,000 --> ", path.read_text(encoding="utf-8").split("\n\n")[1])


@unittest.skipUnless(HAS_FFMPEG and HAS_PIL, "Requiere FFmpeg y Pillow")
class RenderTests(unittest.TestCase):
    def test_render_silent_reel(self):
        plan = load("plan_educativo.json")
        root = make_project("render-silent", plan, ["tema=cielo azul", "objetivo=guardados"])
        add_composed_images(root, plan)
        res = render_reel(root)
        info = res["media"]
        self.assertEqual((info["width"], info["height"]), (1080, 1920))
        self.assertAlmostEqual(info["duration"], 30, delta=0.25)
        self.assertTrue(info["has_audio"])
        self.assertEqual(res["srt_blocks"], 5)
        ck = json.loads((root / "checkpoint.json").read_text(encoding="utf-8"))
        self.assertEqual(ck["items"]["scene-02"]["kind"], "camera_move_on_still")
        self.assertEqual(ck["items"]["scene-05"]["kind"], "still")
        clip = ff.media_info(root / "renders" / "scene-03.mp4")
        self.assertAlmostEqual(clip["duration"], 8, delta=0.1)


if __name__ == "__main__":
    unittest.main()
