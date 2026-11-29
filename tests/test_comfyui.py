"""M06: generación de imágenes local (real si ComfyUI responde) y fallback declarado."""
import json
import unittest

from _helpers import HAS_FFMPEG, HAS_PIL, HAS_SAPI, comfy_up, load, make_project
from scme.adapters.comfyui import workflow
from scme.images import generate_images


class WorkflowTests(unittest.TestCase):
    def test_flux_profile(self):
        wf = workflow("prompt", 864, 1536, 7, "flux1-schnell-fp8.safetensors")
        self.assertEqual(wf["5"]["class_type"], "EmptySD3LatentImage")
        self.assertEqual((wf["3"]["inputs"]["steps"], wf["3"]["inputs"]["cfg"]), (4, 1.0))
        self.assertEqual(wf["7"]["inputs"]["text"], "")

    def test_sd_profile(self):
        wf = workflow("prompt", 1024, 1024, 7, "sdxl_base.safetensors", negative="text")
        self.assertEqual(wf["5"]["class_type"], "EmptyLatentImage")
        self.assertEqual(wf["7"]["inputs"]["text"], "text")


def _generated_plan():
    plan = load("plan_educativo.json")
    for s in plan["scenes"]:
        s["visual"]["kind"] = "generada"
    return plan


@unittest.skipUnless(HAS_PIL, "Pillow no disponible")
class GenerateTests(unittest.TestCase):
    def test_fallback_when_requested_or_server_down(self):
        root = make_project("images-fallback", _generated_plan(), ["tema=cielo azul", "objetivo=guardados"], brief=load("brief.example.json"))
        res = generate_images(root, scenes=[1, 2], engine_hint="pillow")
        self.assertTrue(res["route"]["degraded"])
        self.assertEqual({p["engine"] for p in res["produced"]}, {"pillow"})
        man = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(all(a["origin"] == "compuesto" for a in man["assets"]))
        proj = json.loads((root / "project.json").read_text(encoding="utf-8"))
        self.assertTrue(proj["degradations"])

    @unittest.skipUnless(comfy_up(), "ComfyUI no está encendido en este momento (no se inicia sin autorización)")
    def test_real_generation(self):
        root = make_project("images-comfyui", _generated_plan(), ["tema=cielo azul", "objetivo=guardados"], brief=load("brief.example.json"))
        res = generate_images(root, scenes=[1])
        self.assertEqual(res["route"]["engine"], "comfyui_local")
        man = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        a = man["assets"][0]
        self.assertEqual((a["width"], a["height"]), (1080, 1920))
        self.assertIn("seed", a)
        self.assertIn("model", a)

    @unittest.skipUnless(comfy_up() and HAS_FFMPEG, "Requiere ComfyUI encendido y FFmpeg")
    def test_real_reel_with_generated_images(self):
        """M06 + M22 + M07: Reel completo con una imagen generada por escena, voz, ajuste al audio y validación."""
        from scme.render import fit_to_audio, render_reel
        from scme.validate import validate_deliverables
        brief = load("brief.example.json")
        brief["style"] = {"id": "visualizacion_cientifica"}
        brief["palette"] = ["#0B1020", "#3A6EA5", "#9CC9F5", "#F7F4EF"]
        brief["continuity_bible"] = {"subjects": {}}
        root = make_project("images-comfyui-reel", _generated_plan(), ["tema=Por qué el cielo es azul", "objetivo=guardados"], brief=brief)
        res = generate_images(root)
        self.assertEqual(res["route"]["engine"], "comfyui_local")
        self.assertEqual(len(res["produced"]), 5)
        if HAS_SAPI:
            from test_acceptance import narrate
            narrate(root, json.loads((root / "plan.json").read_text(encoding="utf-8")))
            fit_to_audio(root)
        out = render_reel(root)
        qa = validate_deliverables(root)
        self.assertTrue(qa["ok"], [c for c in qa["checks"] if c["status"] == "error"])
        man = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        gen = [a for a in man["assets"] if a.get("engine") == "comfyui_local"]
        self.assertEqual(len(gen), 5)
        self.assertTrue(all(a["permission"] == "modelo_generativo" and a["prompt"] and a["seed"] for a in gen))
        (root / "evidencia.json").write_text(json.dumps({"route": res["route"], "render": out}, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
