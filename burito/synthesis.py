"""Optional, local Piper speech synthesis for the web console."""

import io
from pathlib import Path
import sys
import threading
import wave

ROOT = Path(__file__).resolve().parents[1]
TTS_ROOT = ROOT / ".tools/local-tts"
PYTHON_PACKAGES = TTS_ROOT / "site-packages"
ENGINE = PYTHON_PACKAGES / "piper"
VOICE = TTS_ROOT / "voices/en_US-ljspeech-medium.onnx"
MAX_TEXT_BYTES = 2400
_LOAD_LOCK = threading.Lock()
_SYNTHESIS_LOCK = threading.Lock()
_VOICE = None


class SynthesisUnavailable(RuntimeError):
    """The optional local TTS engine or voice is unavailable."""


def available():
    return (PYTHON_PACKAGES.is_dir() and not PYTHON_PACKAGES.is_symlink() and
            ENGINE.is_dir() and not ENGINE.is_symlink() and
            not TTS_ROOT.is_symlink() and not VOICE.parent.is_symlink() and VOICE.is_file() and
            Path(f"{VOICE}.json").is_file() and
            (VOICE.parent / "MODEL_CARD").is_file() and
            not VOICE.is_symlink() and not Path(f"{VOICE}.json").is_symlink() and
            not (VOICE.parent / "MODEL_CARD").is_symlink())


def _load_voice():
    global _VOICE
    with _LOAD_LOCK:
        if _VOICE is not None:
            return _VOICE
        if not available() or VOICE.is_symlink() or Path(f"{VOICE}.json").is_symlink():
            raise SynthesisUnavailable("Local speech synthesis is not configured. Run scripts/setup-local-tts.sh.")
        if str(PYTHON_PACKAGES) not in sys.path:
            sys.path.insert(0, str(PYTHON_PACKAGES))
        try:
            from piper import PiperVoice
            _VOICE = PiperVoice.load(VOICE, use_cuda=False)
            return _VOICE
        except Exception as error:
            raise SynthesisUnavailable("Piper could not load its local voice. Check the isolated TTS setup.") from error


def synthesize(text):
    """Return a bounded WAV response; audio is kept in memory only."""
    if (not isinstance(text, str) or not text.strip() or
            len(text.encode("utf-8")) > MAX_TEXT_BYTES or "\x00" in text):
        raise ValueError("Provide a non-empty sentence of at most 2,400 UTF-8 bytes.")
    try:
        voice = _load_voice()
        output = io.BytesIO()
        with _SYNTHESIS_LOCK, wave.open(output, "wb") as wav:
            voice.synthesize_wav(text.strip(), wav)
        data = output.getvalue()
        if len(data) <= 44 or len(data) > 8 * 1024 * 1024:
            raise SynthesisUnavailable("Piper returned empty or oversized audio.")
        return data
    except ValueError:
        raise
    except SynthesisUnavailable:
        raise
    except Exception as error:
        raise SynthesisUnavailable("Local speech synthesis failed; text chat is still available.") from error
