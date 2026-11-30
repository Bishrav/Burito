#!/usr/bin/env python3
"""Benchmark installed Whisper decoding on disposable, locally synthesized speech."""

import hashlib
from array import array
import json
import random
import re
import resource
import shutil
import statistics
import subprocess
import tempfile
import time
import wave
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.benchmark_local_asr import edit_distance, percentile
from burito.speech import DEFAULT_MODEL, _configured_file, _default_whisper_cli, transcribe
from burito.synthesis import VOICE, _load_voice


UTTERANCES = (
    ("casual", "Hey, how are you doing today?"),
    ("casual", "Please remind me what we planned for tomorrow."),
    ("casual", "I finished the first draft; let's review it together."),
    ("casual", "Could you explain that in simpler terms?"),
    ("casual", "Good morning, Burito. Let's get started."),
    ("technical", "Check whether the local model is responding."),
    ("technical", "The RTX 5070 has twelve gigabytes of VRAM."),
    ("technical", "Use PipeWire and WirePlumber to inspect the microphone."),
    ("technical", "SQLite stores the project records with FTS5 retrieval."),
    ("technical", "Hyprland exposes window state through its IPC interface."),
    ("speech", "The Whisper CLI converts recorded speech into text."),
    ("speech", "Piper generates speech locally with ONNX Runtime."),
    ("names", "Burito is spelled B-u-r-i-t-o, not burrito."),
    ("names", "Mira Patel created the Lantern project."),
    ("names", "The USB headset microphone is selected as the system default."),
    ("programming", "Open the Git repository and inspect the current feature branch."),
    ("programming", "Run the Python tests before changing the database schema."),
    ("programming", "Please create a TypeScript function for an HTTP request."),
    ("programming", "The build failed because the lockfile is inconsistent."),
    ("programming", "Search the logs for a database migration error."),
    ("requests", "I need a short summary of the last conversation."),
    ("requests", "Compare cache behavior before and after restarting the service."),
    ("requests", "Find the file named conversation_api.py in the repository."),
    ("requests", "This command should not overwrite an existing configuration."),
    ("requests", "What should we verify before enabling local speech synthesis?"),
    ("requests", "Cancel the recording, edit the transcript, and then press Send."),
    ("security", "The model can suggest a plan but cannot approve its own actions."),
    ("evaluation", "This is only a synthetic evaluation sample."),
    ("evaluation", "We have not tested this feature after a physical reboot."),
    ("evaluation", "Compare accuracy on held-out speech before changing the model."),
)

DECODERS = {
    "en_default": ["-l", "en"],
    "en_no_fallback": ["-l", "en", "-nf"],
    "en_greedy": ["-l", "en", "-bs", "1", "-bo", "1", "-nf"],
    "auto_default": ["-l", "auto"],
}


def _mix_background_noise(path, seed):
    with wave.open(str(path), "rb") as source:
        if source.getsampwidth() != 2 or source.getnchannels() != 1:
            raise ValueError("Expected Piper's mono 16-bit WAV output.")
        rate = source.getframerate()
        samples = array("h", source.readframes(source.getnframes()))
    rng = random.Random(seed)
    signal_rms = (sum(sample * sample for sample in samples) / len(samples)) ** 0.5
    noise_rms = signal_rms * 0.08
    mixed = array("h", (
        max(-32768, min(32767, round(sample + rng.gauss(0, noise_rms)))) for sample in samples
    ))
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(mixed.tobytes())


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _metrics(rows):
    word_errors = sum(row["word_errors"] for row in rows)
    character_errors = sum(row["character_errors"] for row in rows)
    return {
        "utterances": len(rows),
        "wer": word_errors / max(1, sum(row["reference_words"] for row in rows)),
        "cer": character_errors / max(1, sum(row["reference_characters"] for row in rows)),
        "median_latency_seconds": statistics.median(row["latency"] for row in rows),
        "median_route_latency_seconds": statistics.median(row["route_latency"] for row in rows),
        "p95_latency_seconds": percentile([row["latency"] for row in rows], 0.95),
        "median_real_time_factor": statistics.median(row["rtf"] for row in rows),
        "median_route_real_time_factor": statistics.median(row["route_rtf"] for row in rows),
        "child_cpu_seconds": sum(row["cpu"] for row in rows),
    }


def benchmark():
    if len({text for _, text in UTTERANCES}) != 30:
        raise AssertionError("The fixed benchmark corpus must contain 30 unique utterances.")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required for the existing ASR conversion path.")
    cli = _default_whisper_cli()
    if not cli:
        raise RuntimeError("The installed whisper-cli was not found.")
    model = _configured_file("BURITO_WHISPER_MODEL", "", default_path=DEFAULT_MODEL)
    voice = _load_voice()
    from piper.config import SynthesisConfig

    cases = []
    with tempfile.TemporaryDirectory(prefix="burito-asr-synthetic-") as directory:
        root = Path(directory)
        for index, (category, text) in enumerate(UTTERANCES):
            wav = root / f"{index:02}.wav"
            length_scale = 0.88 if index in {4, 10, 16, 22, 28} else 1.12 if index in {5, 11, 17, 23, 29} else 1.0
            with wave.open(str(wav), "wb") as output:
                voice.synthesize_wav(text, output, SynthesisConfig(length_scale=length_scale))
            if index in {7, 13, 19, 25, 29}:
                _mix_background_noise(wav, seed=1000 + index)
            capture = "clean_wav" if index % 2 == 0 else "opus_webm"
            source = wav
            if capture == "opus_webm":
                source = root / f"{index:02}.webm"
                subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                                "-i", str(wav), "-c:a", "libopus", "-ar", "48000", str(source)],
                               check=True, timeout=10, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            canonical = root / f"{index:02}-16k.wav"
            conversion_started = time.perf_counter()
            subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                            "-i", str(source), "-t", "15", "-ac", "1", "-ar", "16000",
                            "-c:a", "pcm_s16le", str(canonical)], check=True, timeout=12,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            conversion_latency = time.perf_counter() - conversion_started
            with wave.open(str(canonical), "rb") as decoded:
                duration = decoded.getnframes() / decoded.getframerate()
            cases.append((category, capture, text, canonical, duration, conversion_latency))

        results = {}
        peak_rss = 0
        version = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=5).stdout.strip()
        for profile, options in DECODERS.items():
            rows = []
            for index, (category, capture, reference, audio, duration, conversion_latency) in enumerate(cases):
                prefix = root / f"{profile}-{index}"
                before = resource.getrusage(resource.RUSAGE_CHILDREN)
                started = time.perf_counter()
                subprocess.run([cli, "-m", model, "-f", str(audio), *options,
                                "-nt", "-np", "-otxt", "-of", str(prefix)],
                               check=True, timeout=45, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                latency = time.perf_counter() - started
                after = resource.getrusage(resource.RUSAGE_CHILDREN)
                peak_rss = max(peak_rss, after.ru_maxrss)
                transcript = prefix.with_suffix(".txt").read_text(encoding="utf-8").strip()
                words = lambda value: re.findall(r"\w+", value.casefold())
                expected_words, actual_words = words(reference), words(transcript)
                expected_chars = re.sub(r"\s+", "", reference.casefold())
                actual_chars = re.sub(r"\s+", "", transcript.casefold())
                rows.append({
                    "category": category, "capture": capture,
                    "word_errors": edit_distance(expected_words, actual_words),
                    "reference_words": len(expected_words),
                    "character_errors": edit_distance(expected_chars, actual_chars),
                    "reference_characters": len(expected_chars),
                    "latency": latency, "rtf": latency / duration,
                    "route_latency": latency + conversion_latency,
                    "route_rtf": (latency + conversion_latency) / duration,
                    "cpu": (after.ru_utime + after.ru_stime) - (before.ru_utime + before.ru_stime),
                })
            results[profile] = {
                "overall": _metrics(rows),
                "by_capture": {capture: _metrics([row for row in rows if row["capture"] == capture])
                               for capture in ("clean_wav", "opus_webm")},
                "by_category": {category: _metrics([row for row in rows if row["category"] == category])
                                for category in sorted({row["category"] for row in rows})},
            }

        negative_controls = {}
        noise = random.Random(42)
        for name, samples in (("silence", array("h", [0] * 32000)),
                              ("noise_only", array("h", (noise.randint(-300, 300) for _ in range(32000))))):
            control = root / f"{name}.wav"
            with wave.open(str(control), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(16000)
                output.writeframes(samples.tobytes())
            prefix = root / f"{name}-transcript"
            subprocess.run([cli, "-m", model, "-f", str(control), "-l", "en", "-nt", "-np",
                            "-otxt", "-of", str(prefix)], check=True, timeout=45,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            negative_controls[name] = {
                "direct_whisper_nonempty": bool(prefix.with_suffix(".txt").read_text(encoding="utf-8").strip()),
                "burito_route_nonempty": bool(transcribe(control.read_bytes(), "audio/wav", "en")),
            }

    return {
        "corpus": "30 unique Piper-generated English utterances; no owner audio",
        "voice_sha256": _sha256(VOICE),
        "whisper_model": {"file": Path(model).name, "bytes": Path(model).stat().st_size,
                          "sha256": _sha256(model)},
        "whisper_cli_version": version,
        "preprocessing": "ffmpeg mono 16 kHz signed 16-bit PCM; route latency includes conversion and Whisper, excludes encoding/UI; no prompt or expected-text hints",
        "audio_variants": "15 direct WAV, 15 Opus WebM; five fast, five slow and five light-noise clips",
        "peak_child_rss_mib": peak_rss / 1024,
        "benchmark_process_peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
        "decoders": results,
        "negative_controls": negative_controls,
    }


if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2, sort_keys=True))
