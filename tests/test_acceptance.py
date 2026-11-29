"""Pruebas de aceptación del maestro SCME §12 (AT01–AT15).

Usan motores reales cuando están disponibles (FFmpeg, Blender, SAPI, faster-whisper, InkWave) y se omiten con
motivo cuando no. La evidencia queda en SCME_EVIDENCE_DIR/<prueba>/ (o en un temporal). No se publica nada.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from _helpers import (HAS_BLENDER, HAS_FFMPEG, HAS_INKWAVE, HAS_PIL, HAS_SAPI, HAS_WHISPER, SKILL, add_composed_images,
                      evidence, load, make_project, workdir)
from scme import styles
from scme.adapters import ffmpeg as ff
from scme.assets import Manifest
from scme.errors import BudgetBlocked, PrivacyViolation, PublicationBlocked, SCMEError, ToolUnavailable
from scme.render import fit_to_audio, render_reel
from scme.util import sha256
from scme.validate import validate_deliverables

PY = sys.executable
CLI = str(SKILL / "scripts" / "scme.py")


def cli(*args, cwd=None, env=None):
    return subprocess.run([PY, "-B", CLI, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd, env=env, timeout=600)


def narrate(root: Path, plan: dict, adaptive: bool = True) -> list:
    """Voz sintética genérica por escena con interpretación por rol (M04)."""
    from scme.adapters import sapi_tts
    role_map = styles.catalog("voice-styles")["role_map_example"]
    out = []
    man = Manifest(root)
    for s in plan["scenes"]:
        vs = styles.find_voice(role_map.get(s["role"], "natural") if adaptive else "natural")
        wav = root / "audio" / f"scene-{s['n']:02d}.wav"
        r = sapi_tts.synthesize(s["narration"], wav, rate=vs["sapi"]["rate"], volume=vs["sapi"]["volume"], pitch=vs["sapi"]["pitch"])
        man.register(wav, role="narration", scene=s["n"], origin="sintetico", engine="sapi_local", license="voz del sistema", permission="sintetico", voice_style=vs["id"])
        out.append({"scene": s["n"], "seconds": s["seconds"], "audio": r["duration"], "style": vs["id"]})
    return out


def blender_clip(name, spec):
    from scme.adapters.blender import render
    d = workdir(name)
    return d, render(spec, d)


class AT01_InvocacionVacia(unittest.TestCase):
    def test_empty_invocation(self):
        d = workdir("AT01-invocacion-vacia")
        r = cli("config", "--json")
        evidence(d, "salida.txt", {"exit": r.returncode, "stdout": r.stdout})
        self.assertEqual(r.returncode, 2)
        self.assertIn("modo COMPLETO", r.stdout)
        self.assertIn("¿de qué tema es la pieza?", r.stdout)
        cfg = json.loads(r.stdout[r.stdout.index("{"):])
        self.assertEqual((cfg["params"]["modo"], cfg["params"]["formato"], cfg["params"]["voz"]), ("completo", "reel", "sintetica"))
        self.assertEqual(cfg["missing"], ["tema"])
        self.assertNotIn("ventana", r.stdout.lower())


class AT02_InvocacionDirectaInteligente(unittest.TestCase):
    def test_direct_and_intelligent(self):
        d = workdir("AT02-invocacion-directa-inteligente")
        direct = cli("config", "--json", "tema=Cómo se forma un arcoíris", "formato=carrusel", "estilo=acuarela", "voz=propia")
        smart = cli("config", "--json", "haz un video sobre si podría haber vida en Europa, la luna de Júpiter")
        evidence(d, "directa.json", json.loads(direct.stdout))
        evidence(d, "inteligente.json", json.loads(smart.stdout))
        dc, sc = json.loads(direct.stdout), json.loads(smart.stdout)
        self.assertEqual((dc["params"]["formato"], dc["params"]["estilo"], dc["params"]["voz"]), ("carrusel", "acuarela", "propia"))
        self.assertEqual(dc["invocation"], "directa")
        self.assertNotIn("M16", dc["modules"])
        self.assertEqual(sc["invocation"], "inteligente")
        self.assertEqual(sc["topic"]["category"], "ciencia_hipotetica")
        inferred = [x for x in sc["decisions"] if x["origen"] == "inferido"]
        self.assertTrue(inferred and all(x["motivo"] for x in inferred))
        self.assertLess(len(sc["modules"]), 42)
        self.assertIn("M01", sc["modules"])


@unittest.skipUnless(HAS_FFMPEG and HAS_PIL, "Requiere FFmpeg y Pillow")
class AT03_ReelEducativo(unittest.TestCase):
    def test_educational_reel(self):
        from scme.plan_validate import validate_plan
        plan = load("plan_educativo.json")
        rep = validate_plan(plan)
        self.assertTrue(rep["ok"], rep["errors"])
        self.assertGreaterEqual(len(plan["hooks"]), 3)
        self.assertTrue(plan["problem"]["causes"] and plan["answer"]["answer"] and plan["cta"]["text"])
        root = make_project("AT03-reel-educativo", plan, ["tema=Por qué el cielo es azul", "objetivo=guardados"])
        evidence(root, "validate-plan.json", rep)
        add_composed_images(root, plan)
        timings = narrate(root, plan) if HAS_SAPI else []
        fit = fit_to_audio(root)
        evidence(root, "narracion.json", {"por_escena": timings, "ajuste": fit})
        final_plan = json.loads((root / "plan.json").read_text(encoding="utf-8"))
        self.assertTrue(validate_plan(final_plan)["ok"], validate_plan(final_plan)["errors"])
        self.assertEqual(final_plan["duration"], sum(s["seconds"] for s in final_plan["scenes"]))
        res = render_reel(root)
        qa = validate_deliverables(root)
        evidence(root, "render.json", res)
        self.assertTrue(qa["ok"], [c for c in qa["checks"] if c["status"] == "error"])
        self.assertAlmostEqual(res["media"]["duration"], final_plan["duration"], delta=0.25)
        self.assertEqual((res["media"]["width"], res["media"]["height"]), (1080, 1920))
        ff.extract_frame(root / res["final"], 1.0, root / "deliverables" / "primer-cuadro.png")
        if HAS_SAPI and HAS_WHISPER:
            from scme.adapters.whisper_local import transcribe
            t = transcribe(root / "audio" / "scene-01.wav")
            evidence(root, "transcripcion-gancho.json", t)
            self.assertIn("cielo", t["text"].lower())


@unittest.skipUnless(HAS_FFMPEG and HAS_PIL and HAS_BLENDER, "Requiere FFmpeg, Pillow y Blender")
class AT04_VideoCientificoHipotetico(unittest.TestCase):
    def test_hypothetical_science(self):
        from scme.plan_validate import validate_plan
        from scme.research import validate_research
        research, plan = load("research_hipotetico.json"), load("plan_hipotetico.json")
        self.assertTrue(validate_research(research)["ok"])
        self.assertTrue(validate_plan(plan)["ok"], validate_plan(plan)["errors"])
        statuses = {c["status"] for c in plan["claims"]}
        self.assertEqual(statuses, {"hecho", "desconocido"})
        self.assertTrue(all(s.get("label") for s in plan["scenes"] if s["visual"]["kind"] in ("render_3d", "diagrama", "compuesta")))
        root = make_project("AT04-video-cientifico-hipotetico", plan, ["tema=¿Podría haber vida en Europa?", "objetivo=seguidores", "duracion=48"])
        (root / "research.json").write_text(json.dumps(research, ensure_ascii=False, indent=2), encoding="utf-8")
        add_composed_images(root, plan, palette=["#0B1020", "#DCE6EE", "#C98B5B", "#3A6EA5"])
        bdir, result = blender_clip("AT04-blender-planet", {"scene": "planet_system", "frames": 48, "width": 540, "height": 960, "engine": "workbench", "camera": "dolly"})
        evidence(root, "blender-result.json", result)
        self.assertEqual(result["motion_kind"], "real_animation")
        man = Manifest(root)
        for n in (1, 2):
            man.add(bdir / "clip.mp4", "render", n, "render", "propia (escena original SCME)", "propio", label=f"blender-planeta-{n}", motion_kind=result["motion_kind"], engine="blender")
        if HAS_SAPI:
            evidence(root, "narracion.json", {"por_escena": narrate(root, plan), "ajuste": fit_to_audio(root)})
        res = render_reel(root)
        qa = validate_deliverables(root)
        evidence(root, "render.json", res)
        self.assertTrue(qa["ok"], [c for c in qa["checks"] if c["status"] == "error"])
        ck = json.loads((root / "checkpoint.json").read_text(encoding="utf-8"))
        self.assertEqual(ck["items"]["scene-01"]["kind"], "real_animation")
        self.assertEqual(ck["items"]["scene-03"]["kind"], "camera_move_on_still")


class AT05_MinecraftVoxel(unittest.TestCase):
    def test_original_assets_and_engine_honesty(self):
        d = workdir("AT05-voxel")
        st = styles.find_style("estilo minecraft")
        self.assertEqual(st["id"], "voxel_clasico")
        self.assertTrue(any("assets oficiales" in r for r in st["restrictions"]))
        from scme.prompts import build
        brief = {"style": {"id": "voxel_clasico"}, "palette": ["#5DAE4B", "#8B5A2B"], "continuity_bible": {"subjects": {}}}
        plan = {"scenes": [{"n": 1, "visual": {"description": "Casa de bloques junto a un árbol", "kind": "generada"}}]}
        prompt = build(brief, plan)["scenes"][0]["positive"]
        self.assertIn("no official game or franchise assets", prompt)
        self.assertNotIn("minecraft", prompt.lower())
        from scme.router import route
        no_blender = route("image_to_video", {"tools": {"ai_video": {"status": "contrato"}, "blender": {"status": "ausente"}, "ffmpeg": {"status": "disponible"}}})
        self.assertEqual(no_blender["delivered"], "camera_move_on_still")
        evidence(d, "estilo-y-ruta.json", {"style": st, "prompt": prompt, "route_sin_blender": no_blender})

    @unittest.skipUnless(HAS_BLENDER and HAS_FFMPEG, "Requiere Blender y FFmpeg")
    def test_real_voxel_animation(self):
        d, anim = blender_clip("AT05-voxel-animado", {"scene": "voxel_build", "frames": 48, "width": 540, "height": 960, "engine": "workbench", "camera": "orbit"})
        self.assertEqual(anim["motion_kind"], "real_animation")
        self.assertGreater(anim["animated_mesh_objects"], 100)
        info = ff.media_info(d / "clip.mp4")
        self.assertEqual(info["frames"] or round(info["duration"] * info["fps"]), 60)  # 48 fotogramas a 24 fps → 2 s a 30 fps
        d2, still = blender_clip("AT05-voxel-isometrico", {"scene": "voxel_build", "frames": 1, "width": 540, "height": 960, "engine": "workbench", "camera": "isometric"})
        self.assertEqual(still["motion_kind"], "render_estatico")
        evidence(d, "resultado.json", {"animado": anim, "isometrico": still})


@unittest.skipUnless(HAS_BLENDER and HAS_FFMPEG, "Requiere Blender y FFmpeg")
class AT06_3DTecnico(unittest.TestCase):
    def test_static_vs_animation(self):
        d, still = blender_clip("AT06-explotada-estatica", {"scene": "exploded_view", "frames": 1, "width": 540, "height": 960, "engine": "workbench"})
        d2, anim = blender_clip("AT06-explotada-animada", {"scene": "exploded_view", "frames": 36, "width": 540, "height": 960, "engine": "workbench"})
        d3, orbit = blender_clip("AT06-orbita-solo-camara", {"scene": "orbit_object", "frames": 24, "width": 540, "height": 960, "engine": "workbench"})
        self.assertEqual(still["motion_kind"], "render_estatico")
        self.assertTrue((d / "still.png").exists())
        self.assertEqual(anim["motion_kind"], "real_animation")
        self.assertEqual(anim["animated_mesh_objects"], 5)
        self.assertEqual(orbit["motion_kind"], "camera_move")
        evidence(d, "resultado.json", {"estatico": still, "animado": anim, "orbita": orbit})


@unittest.skipUnless(HAS_PIL, "Requiere Pillow")
class AT07_Carrusel(unittest.TestCase):
    def test_carousel_real_files(self):
        from PIL import Image
        from scme.carousel import render_carousel
        plan = load("carousel.example.json")
        root = make_project("AT07-carrusel", plan, ["tema=Qué mandar para personalizar tu pedido", "formato=carrusel", "objetivo=guardados"], brief=load("brief.example.json"))
        rep = render_carousel(root)
        files = sorted((root / "deliverables").glob("slide-*.png"))
        self.assertEqual(len(files), 7)
        for f in files:
            with Image.open(f) as im:
                self.assertEqual(im.size, (1080, 1350))
        self.assertTrue(all(s["inside_safe_margin"] and s["contrast"] >= 4.5 for s in rep["slides"]))
        qa = validate_deliverables(root)
        self.assertTrue(qa["ok"], [c for c in qa["checks"] if c["status"] == "error"])
        evidence(root, "carousel-report.json", rep)

    def test_carousel_glyph_overhang(self):
        """Títulos que empiezan con «U» o «A» sobresalen del origen; deben quedar dentro del margen."""
        from scme.carousel import render_carousel
        plan = load("carousel.example.json")
        starts = ["Un arcoíris necesita 3 cosas", "Al entrar en una gota, la luz se dobla", "Jugar con la luz",
                  "Así se separan los colores", "Unas gotas bastan", "Agua y Sol", "Ahora búscalo"]
        for s, title in zip(plan["slides"], starts):
            s["title"] = title
            s["body"] = "Una idea por lámina. " + s.get("body", "")
        root = make_project("AT07-carrusel-sobresale", plan, ["tema=Cómo se forma un arcoíris", "formato=carrusel"], brief=load("brief.example.json"))
        rep = render_carousel(root, resume=False)
        bad = [(s["n"], s["text_box"]) for s in rep["slides"] if not s["inside_safe_margin"]]
        self.assertEqual(bad, [])


class AT08_Voz(unittest.TestCase):
    def test_voice_cycle(self):
        from scme.project import ensure_outside_skill
        from scme.voice_profile import VoiceStore
        d = workdir("AT08-voz")
        with self.assertRaises(PrivacyViolation):
            ensure_outside_skill(SKILL / "private-data-schema" / "profiles")
        store = VoiceStore(d / ".scme-private")
        store.init()
        log = {"consent_inicial": store.consent_data()}
        store.consent(["escritura"], yes=True)
        r2 = store.feedback("approved_expressions+=Así quedó; avoid+=checa", "corrección aprobada", approved=True)
        r3 = store.rollback(1)
        log.update(feedback=r2, rollback=r3, diff=store.diff(1, 2), versions=store.versions())
        self.assertEqual(store.versions(), [1, 2, 3])
        text = json.dumps(log, ensure_ascii=False).lower()
        for banned in ("clonad", "voz entrenada", "entrenamiento acústico completado"):
            self.assertNotIn(banned, text)
        self.assertEqual(len(styles.catalog("voice-styles")["styles"]), 16)
        if HAS_SAPI and HAS_FFMPEG:
            from scme.adapters import sapi_tts
            from scme.voice_quality import quality
            a = sapi_tts.synthesize("Mira el borde. / Así quedó.", d / "reflexivo.wav", rate=-2)
            b = sapi_tts.synthesize("Mira el borde. / Así quedó.", d / "energico.wav", rate=2)
            self.assertGreater(a["duration"], b["duration"])
            log["quality"] = quality(d / "reflexivo.wav", "Mira el borde. Así quedó.", 4)
        evidence(d, "ciclo-voz.json", log)


@unittest.skipUnless(HAS_PIL, "Requiere Pillow")
class AT09_HerramientaAusente(unittest.TestCase):
    def test_missing_ffmpeg_fallback(self):
        from scme.status import status
        plan = load("plan_educativo.json")
        root = make_project("AT09-herramienta-ausente", plan, ["tema=cielo azul", "objetivo=guardados"])
        add_composed_images(root, plan)
        env = {k: v for k, v in os.environ.items() if k not in ("SCME_FFMPEG",)}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(ff, "which", return_value=None):
            with self.assertRaises(ToolUnavailable):
                render_reel(root)
        proj = json.loads((root / "project.json").read_text(encoding="utf-8"))
        self.assertEqual(proj["status"], "paquete_parcial")
        self.assertEqual(proj["degradations"][-1]["delivered"], "partial_package")
        qa = validate_deliverables(root)
        final_check = next(c for c in qa["checks"] if c["check"] == "MP4 final")
        self.assertEqual(final_check["status"], "aviso")
        st = status(root)
        self.assertTrue(st["blocked_or_degraded"])
        self.assertFalse(list((root / "deliverables").glob("*.mp4")))  # no se inventa el MP4
        evidence(root, "estado.json", st)


@unittest.skipUnless(HAS_FFMPEG and HAS_PIL, "Requiere FFmpeg y Pillow")
class AT10_Interrupcion(unittest.TestCase):
    def test_resume_without_redoing(self):
        plan = load("plan_educativo.json")
        root = make_project("AT10-interrupcion", plan, ["tema=cielo azul", "objetivo=guardados"])
        add_composed_images(root, plan)
        with self.assertRaises(SCMEError) as ctx:
            render_reel(root, stop_after=2)
        self.assertEqual(ctx.exception.code, "interrupted")
        before = {n: (sha256(root / "renders" / f"scene-0{n}.mp4"), (root / "renders" / f"scene-0{n}.mp4").stat().st_mtime_ns) for n in (1, 2)}
        self.assertFalse((root / "renders" / "scene-03.mp4").exists())
        res = render_reel(root)
        self.assertEqual(res["reused"], ["scene-01", "scene-02"])
        self.assertEqual(res["rendered"], ["scene-03", "scene-04", "scene-05"])
        after = {n: (sha256(root / "renders" / f"scene-0{n}.mp4"), (root / "renders" / f"scene-0{n}.mp4").stat().st_mtime_ns) for n in (1, 2)}
        self.assertEqual(before, after)
        with open(root / "renders" / "scene-03.mp4", "ab") as fh:  # recurso corrupto → se rehace solo ese
            fh.write(b"x")
        res2 = render_reel(root)
        self.assertEqual(res2["rendered"], ["scene-03"])
        self.assertTrue(validate_deliverables(root)["ok"])
        evidence(root, "reanudacion.json", {"primera": str(ctx.exception), "segunda": res, "tercera": res2})


class AT11_PresupuestoPublicacion(unittest.TestCase):
    def test_blocks(self):
        from scme.approvals import Approvals
        from scme.budget import Budget
        d = workdir("AT11-presupuesto-publicacion")
        b, a = Budget(d), Approvals(d)
        log = {}
        with self.assertRaises(BudgetBlocked) as e1:
            b.charge("video_ia_remoto", 12.5, "3 clips")
        with self.assertRaises(PublicationBlocked) as e2:
            a.publish("reel-01", "instagram")
        a.approve("reel-01", "instagram", "2026-12-01 13:00", "usuario (prueba)")
        with self.assertRaises(PublicationBlocked) as e3:
            a.publish("reel-01", "instagram")
        r = cli("publish", str(d), "--piece", "reel-01", "--platform", "instagram")
        self.assertEqual(r.returncode, 3)
        self.assertIn("publication_blocked", r.stderr)
        log.update(gasto=str(e1.exception), sin_aprobacion=str(e2.exception), con_aprobacion=str(e3.exception), cli=r.stderr)
        self.assertEqual(b.report()["spent"], 0)
        evidence(d, "bloqueos.json", log)


@unittest.skipUnless(HAS_PIL, "Requiere Pillow")
class AT12_PaqueteInkWave(unittest.TestCase):
    def test_package_and_real_import(self):
        from scme.adapters import inkwave
        plan = load("plan_educativo.json")
        root = make_project("AT12-inkwave", plan, ["tema=cielo azul", "objetivo=guardados"])
        add_composed_images(root, plan)
        pkg, path = inkwave.build_package(plan, root, style="tech")
        self.assertEqual(inkwave.validate_package(pkg, path.parent), [])
        self.assertEqual(pkg["duration"], sum(s["seconds"] for s in pkg["scenes"]))
        self.assertTrue(all((path.parent / s["image"]).is_file() and "/" not in s["image"] for s in pkg["scenes"]))
        self.assertTrue(set(s["motion"] for s in pkg["scenes"]) <= set(inkwave.MOTIONS_MASTER))
        bad = copy.deepcopy(pkg)
        bad["duration"] += 1
        bad["scenes"][0]["image"] = "../fuera.png"
        self.assertGreaterEqual(len(inkwave.validate_package(bad, path.parent)), 2)
        result = {"package": pkg}
        if HAS_INKWAVE:
            from scme.detect import find_inkwave_dir
            app = find_inkwave_dir()

            def snapshot():
                st = subprocess.run(["git", "-C", str(app), "status", "--porcelain"], capture_output=True, text=True).stdout
                caches = sorted((str(p), p.stat().st_mtime_ns) for p in (app / "src").rglob("*.pyc"))
                return st, caches
            before = snapshot()
            imp = inkwave.verify_import(path, path.parent)
            after = snapshot()
            result["app_import"] = imp
            self.assertTrue(imp["ok"], imp)
            self.assertEqual((imp["scenes"], imp["duration"]), (len(pkg["scenes"]), pkg["duration"]))
            self.assertEqual(before, after, "La verificación no debe modificar InkWave")
        evidence(root, "inkwave.json", result)


class AT13_Metricas(unittest.TestCase):
    def test_fixture_equivalent_age(self):
        from _helpers import FIXTURES
        from scme import metrics
        d = workdir("AT13-metricas")
        rep = metrics.report(metrics.load_csv(FIXTURES / "metrics_fixture.csv"), "24h")
        self.assertTrue(rep["fixture"])
        self.assertTrue(rep["notes"][0].startswith("DATOS DE PRUEBA"))
        self.assertEqual(set(rep["platforms"]), {"instagram", "facebook"})
        self.assertTrue(all(r["corte"] == "24h" for p in rep["platforms"].values() for r in p["filas"]))
        self.assertFalse(metrics.learn(rep, d)["accepted"])
        (d / "informe.md").write_text(metrics.to_markdown(rep), encoding="utf-8")
        evidence(d, "informe.json", rep)


class AT14_PrivacidadLicencias(unittest.TestCase):
    def test_privacy_and_provenance(self):
        from scme.logger import redact
        from scme.packager import package_skill
        from scme.project import init_project
        d = workdir("AT14-privacidad")
        pkg = package_skill(d)
        self.assertEqual(pkg["findings"], [])
        with self.assertRaises(PrivacyViolation):
            init_project(SKILL / "proyecto-dentro-de-la-skill")
        self.assertFalse((SKILL / "proyecto-dentro-de-la-skill").exists())
        secret = "sk-" + "Q" * 24
        self.assertNotIn(secret, json.dumps(redact({"nota": secret})))
        if HAS_PIL:
            from PIL import Image
            root = workdir("AT14-procedencia")
            Image.new("RGB", (10, 10)).save(root / "x.png")
            m = Manifest(root)
            m.add(root / "x.png", "scene_visual", 1, "tercero", None, None)
            self.assertEqual(m.rights()[0]["status"], "incierto")
        evidence(d, "paquete.json", pkg)


class AT15_Portabilidad(unittest.TestCase):
    def test_copy_runs_elsewhere_without_inkwave(self):
        d = workdir("AT15-portabilidad")
        copy_dir = d / "otra ruta con espacios" / "social-creative-media-engine"
        shutil.copytree(SKILL, copy_dir, ignore=shutil.ignore_patterns("__pycache__"))
        env = {**os.environ, "SCME_INKWAVE_DIR": str(d / "no-existe"), "PYTHONDONTWRITEBYTECODE": "1"}
        r1 = subprocess.run([PY, "-B", "scripts/scme.py", "config", "--json", "tema=Cómo se hace una gorra bordada"], cwd=copy_dir, env=env,
                            capture_output=True, text=True, encoding="utf-8", timeout=120)
        r2 = subprocess.run([PY, "-B", "scripts/scme.py", "modules", "--validate"], cwd=copy_dir, env=env, capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stdout)
        sys.path.insert(0, str(copy_dir / "scripts"))
        from scme.packager import scan, skill_files
        self.assertEqual(scan(copy_dir, skill_files(copy_dir)), [])
        skill_md = (copy_dir / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotRegex(skill_md, r"[A-Za-z]:\\|/Users/|/home/")
        evidence(d, "portabilidad.json", {"config_exit": r1.returncode, "modules_validate": r2.stdout})


if __name__ == "__main__":
    unittest.main()
