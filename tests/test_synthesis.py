import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch

from burito import synthesis


class SpeechSynthesisTests(unittest.TestCase):
    def test_unconfigured_engine_is_optional_and_does_not_fall_back(self):
        with patch.object(synthesis, "PYTHON_PACKAGES", synthesis.ROOT / ".missing-tts"), \
                patch.object(synthesis, "ENGINE", synthesis.ROOT / ".missing-tts/piper"), \
                patch.object(synthesis, "VOICE", synthesis.ROOT / ".missing-voice.onnx"):
            self.assertFalse(synthesis.available())
            with self.assertRaises(synthesis.SynthesisUnavailable):
                synthesis.synthesize("Hello.")

    def test_rejects_invalid_or_oversized_text_before_loading_voice(self):
        with patch.object(synthesis, "_load_voice") as load:
            for text in ("", "  ", "x" * (synthesis.MAX_TEXT_BYTES + 1), "bad\x00text", None):
                with self.subTest(text=repr(text)), self.assertRaises(ValueError):
                    synthesis.synthesize(text)
            load.assert_not_called()

    def test_voice_model_errors_are_reported_without_affecting_chat(self):
        with patch.object(synthesis, "_load_voice", side_effect=synthesis.SynthesisUnavailable("voice missing")):
            with self.assertRaisesRegex(synthesis.SynthesisUnavailable, "voice missing"):
                synthesis.synthesize("Hello.")

    def test_readiness_requires_engine_and_voice_artifacts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            packages = root / "site-packages"
            engine = packages / "piper"
            engine.mkdir(parents=True)
            voice_dir = root / "voices"
            voice_dir.mkdir()
            voice = voice_dir / "voice.onnx"
            voice.write_bytes(b"synthetic")
            Path(f"{voice}.json").write_text("{}", encoding="utf-8")
            (voice_dir / "MODEL_CARD").write_text("synthetic license evidence", encoding="utf-8")
            with patch.object(synthesis, "TTS_ROOT", root), \
                    patch.object(synthesis, "PYTHON_PACKAGES", packages), \
                    patch.object(synthesis, "ENGINE", engine), \
                    patch.object(synthesis, "VOICE", voice):
                self.assertTrue(synthesis.available())
                engine.rmdir()
                self.assertFalse(synthesis.available())


if __name__ == "__main__":
    unittest.main()
