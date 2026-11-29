"""M41: medidas objetivas de una narración real."""
import unittest

from _helpers import HAS_FFMPEG, HAS_SAPI, HAS_WHISPER, workdir
from scme.adapters import sapi_tts
from scme.voice_quality import quality


@unittest.skipUnless(HAS_SAPI and HAS_FFMPEG, "Requiere SAPI y FFmpeg")
class VoiceQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = workdir("voice-quality")
        cls.text = "Todo empezó con este archivo. / Lo centré antes de estampar."
        cls.wav = cls.dir / "toma.wav"
        sapi_tts.synthesize(cls.text, cls.wav)

    def test_measures(self):
        rep = quality(self.wav, self.text, seconds=8)
        for k in ("duration", "mean_db", "peak_db", "silences", "words_per_second", "fits_scene"):
            self.assertIn(k, rep)
        self.assertTrue(rep["fits_scene"])
        self.assertIn("naturalidad y entonación", rep["human_review"])

    def test_does_not_fit(self):
        rep = quality(self.wav, self.text, seconds=1)
        self.assertFalse(rep["fits_scene"])
        self.assertFalse(rep["ok"])

    @unittest.skipUnless(HAS_WHISPER, "faster-whisper sin modelo local")
    def test_transcript_match(self):
        from scme.adapters.whisper_local import transcribe
        t = transcribe(self.wav, "small", "es")
        rep = quality(self.wav, self.text, seconds=8, transcript=t["text"])
        self.assertGreaterEqual(rep["transcript_match"], 0.6, t["text"])


if __name__ == "__main__":
    unittest.main()
