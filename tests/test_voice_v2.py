import tempfile
import unittest
import zipfile
from pathlib import Path

from _helpers import HAS_FFMPEG
from scme import voice_v2 as v
from scme.errors import ConsentRequired
from scme.packager import package_project
from scme.util import save_json
from scme.voice_profile import VoiceStore


class VoiceV2(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.store = VoiceStore(self.root / ".scme-private")
        self.store.init()

    def test_memory(self):
        s = self.store
        s.consent(["escritura"], True)
        change = "pronuncia SCME=ese ce eme e"
        s.feedback(change, "propuesta", False)
        self.assertEqual(v.say("SCME", s.profile()), "SCME")
        s.feedback(change, "aprobado", True)
        reopened = VoiceStore(s.root)
        self.assertEqual(v.say("scme SCME2", reopened.profile()), "ese ce eme e SCME2")
        s.rollback(1)
        self.assertEqual(v.say("SCME", s.profile()), "SCME")
        s.revoke()
        with self.assertRaises(ConsentRequired):
            v.preferences(s, True)
        with self.assertRaises(ConsentRequired):
            s.erase_profile(False)
        s.erase_profile(True)
        self.assertFalse(s.versions())
        self.assertFalse(s.profile_file.exists())

    def test_private_zip(self):
        for name in (
            "audio/raw.wav",
            "assets/voice-profile.json",
            "deliverables/old.zip",
            "assets/transcriptions/text.txt",
            "assets/private.mp3",
            "assets/.env",
        ):
            p = self.root / name
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(b"fixture")
        with zipfile.ZipFile(self.root / package_project(self.root)["zip"]) as z:
            self.assertEqual(z.namelist(), [])

    def test_bounds(self):
        with self.assertRaises(ValueError):
            v.settings({"tp": 2})
        with self.assertRaises(ValueError):
            v.settings({"noise": "unknown"})

    @unittest.skipUnless(HAS_FFMPEG, "FFmpeg")
    def test_mix_and_consent(self):
        from scme.mastering import ff
        from scme.util import sha256

        wav = self.root / "take.wav"
        ff("-f", "lavfi", "-i", "sine=frequency=440:duration=2", wav)
        before = sha256(wav)
        save_json(
            self.root / "plan.json",
            {"scenes": [{"n": 1, "seconds": 4, "narration": "Prueba"}]},
        )
        cfg = {
            "engine": "propia",
            "takes": {"1": str(wav)},
            "music": str(wav),
            "effects": [{"file": str(wav), "at": 1, "gain_db": -18}],
        }
        with self.assertRaises(ConsentRequired):
            v.produce(self.root, cfg, self.store)
        cfg["recording_consent"] = True
        result = v.produce(self.root, cfg, self.store)
        out = Path(result["folder"])
        self.assertEqual(sha256(wav), before)
        for f in (
            "master.wav",
            "master.mp3",
            "voz.srt",
            "manifest.json",
            "scene-01.wav",
        ):
            self.assertTrue((out / f).stat().st_size)
        self.assertAlmostEqual(
            v.media_info(out / "master.wav")["duration"], 4, places=2
        )
        self.assertIn("00:00:02,000", (out / "voz.srt").read_text(encoding="utf8"))
        cfg["resume"] = out.name
        self.assertEqual(v.produce(self.root, cfg, self.store)["reused"], [1])
        cfg["tp"] = -3
        with self.assertRaises(ValueError):
            v.produce(self.root, cfg, self.store)

    def test_routing_and_styles(self):
        tools = {"piper": True, "kokoro": True, "sapi": True}
        self.assertEqual(v.choose({}, tools), "piper")
        self.assertEqual(v.choose({"allow": ["kokoro"]}, tools), "kokoro")
        with self.assertRaises(v.ToolUnavailable):
            v.choose({"engine": "neural"}, {"sapi": True})
        for name in v.PRESETS:
            self.assertTrue(v.interpretation(name, {}, {})["reading"])
        self.assertEqual(
            v.interpretation("natural", {"pause_ms": 650}, {})["pause_ms"], 650
        )

    def test_qwen_routing_and_voices(self):
        tools = {"piper": True, "kokoro": True, "sapi": True, "qwen": True}
        # Qwen nunca entra solo en auto ni en neural sin allow.
        self.assertEqual(v.choose({}, tools), "piper")
        self.assertEqual(v.choose({"engine": "neural"}, tools), "piper")
        self.assertEqual(v.choose({"engine": "qwen"}, tools), "qwen")
        self.assertEqual(v.choose({"engine": "neural", "allow": ["qwen"]}, tools), "qwen")
        with self.assertRaises(v.ToolUnavailable):
            v.choose({"engine": "qwen"}, {"qwen": False})
        self.assertEqual(
            set(v.QWEN_VOICES),
            {"qwen-serena", "qwen-aiden", "qwen-vd-cdmx", "qwen-vd-guadalajara", "qwen-vd-narrador"},
        )
        with self.assertRaises(ValueError):
            v.qwen_voice("Ryan")
        self.assertEqual(v.qwen_voice("qwen-aiden")["seed"], 42)
        scenes = [{"narration": "Un panel / con espejos"}]
        self.assertEqual(v.watch_review("qwen", "qwen-aiden", scenes), ["revisar a oído: panel"])
        self.assertEqual(v.watch_review("qwen", "qwen-vd-narrador", scenes), [])
        self.assertEqual(v.watch_review("piper", "es_MX-ald-medium", scenes), [])

    def test_qwen_detect_needs_env_and_weights(self):
        home = self.root / "voz"
        (home / "qwen" / "verified").mkdir(parents=True)
        save_json(home / "qwen" / "meta.json",
                  {"siblings": [{"rfilename": "model.safetensors", "lfs": {"sha256": "ab", "size": 3}}]})
        self.assertFalse(v.qwen_detect(home)["qwen"])
        (home / "qwen" / "verified" / "model.safetensors").write_bytes(b"abc")
        exe = v.qwen_python(home)
        exe.parent.mkdir(parents=True)
        exe.write_bytes(b"")
        found = v.qwen_detect(home)
        self.assertTrue(found["qwen"])
        self.assertEqual(found["qwen_voices"], ["qwen-serena", "qwen-aiden"])
        self.assertEqual(v.qwen_weights(home, "custom"), {"qwen/verified/model.safetensors": "ab"})
        (home / "qwen" / "verified" / "model.safetensors").write_bytes(b"abcd")
        with self.assertRaises(v.ToolUnavailable):
            v.qwen_weights(home, "custom")

    def test_no_export_without_approval(self):
        with self.assertRaises(ConsentRequired):
            from scme.adapters.inkwave import export_bundle
            export_bundle(self.root, "0" * 32, None, False)

    def test_same_sample_name_preserves_both(self):
        self.store.consent(["muestras"], True)
        f = self.root / "take.txt"
        for text in ["uno", "dos"]:
            f.write_text(text)
            self.store.add_sample(f)
        self.assertEqual(len(list((self.store.root / "samples").glob("*.txt"))), 2)
