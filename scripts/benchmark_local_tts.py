#!/usr/bin/env python3
"""Measure cold and warm CPU Piper synthesis without writing audio or text."""

import argparse
import json
import resource
import sys
from pathlib import Path
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".tools/local-tts/site-packages"))

MODEL = ROOT / ".tools/local-tts/voices/en_US-ljspeech-medium.onnx"
DEFAULT_TEXT = "Hello there. This is a local speech synthesis check. The response uses three short sentences."


def measure(voice, text):
    start = perf_counter()
    cpu_start = process_time()
    first_ms = None
    total_samples = 0
    sample_rate = None
    for chunk in voice.synthesize(text):
        if first_ms is None:
            first_ms = (perf_counter() - start) * 1000
        sample_rate = chunk.sample_rate
        total_samples += len(chunk.audio_int16_array)
    wall = perf_counter() - start
    return {
        "first_audio_ms": round(first_ms or wall * 1000, 2),
        "audio_seconds": round(total_samples / sample_rate if sample_rate else 0, 3),
        "synthesis_wall_seconds": round(wall, 3),
        "synthesis_cpu_seconds": round(process_time() - cpu_start, 3),
        "rtf": round(wall / (total_samples / sample_rate), 3) if total_samples and sample_rate else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", default=DEFAULT_TEXT, help="Synthetic/owner-authorized text; never printed.")
    args = parser.parse_args()
    if not args.text.strip() or len(args.text.encode("utf-8")) > 2400:
        parser.error("text must be non-empty and no larger than 2,400 UTF-8 bytes")
    if not MODEL.is_file() or MODEL.is_symlink():
        parser.error("run bash scripts/setup-local-tts.sh first")

    process_start = perf_counter()
    from piper import PiperVoice
    voice = PiperVoice.load(MODEL, use_cuda=False)
    startup_ms = (perf_counter() - process_start) * 1000
    first = measure(voice, args.text)
    first["first_audio_from_process_start_ms"] = round(startup_ms + first["first_audio_ms"], 2)
    warm = measure(voice, args.text)
    print(json.dumps({
        "engine": "piper-tts 1.3.0", "voice": "en_US-ljspeech-medium", "device": "CPUExecutionProvider",
        "model_bytes": MODEL.stat().st_size, "import_and_model_load_ms": round(startup_ms, 2),
        "cold_request": first, "warm_request": warm,
        "process_peak_rss_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        "process_cpu_seconds": round(process_time(), 3),
        "note": "Single process, 3-sentence synthetic fixture, no audio file or input text emitted.",
    }, indent=2))


if __name__ == "__main__":
    main()
