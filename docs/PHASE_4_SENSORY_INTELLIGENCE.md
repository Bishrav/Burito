# Phase 4: sensory intelligence

## Scope and starting point

Phase 3 was integrated into `main` at `6dc83b685498c55d2ce62b8bb6b8f0c38a6247f`.
This branch starts from that commit. Phase 4 adds opt-in local audio and visual
input while retaining Qwen3 8B as the text conversation baseline. It does not
claim human perception, consciousness, or continuous awareness.

The repository already provides loopback-only Eve/Ollama chat, bounded
conversation context, an optional approval-gated one-shot screen OCR flow,
Hyprland/KWin window adapters, and explicit project/experience/Academy context
scopes. Reuse these boundaries. Screen capture remains a separate capability
from observation and from permission to act.

## Hardware and model constraints

Host evidence in the project records: i9-14900K, 32 GB RAM, RTX 5070 with
12 GB VRAM, and Qwen3 8B Q4_K_M using about 6.3 GB at 8K context. That leaves
limited VRAM for a second model and transient buffers. Do not assume ASR, TTS,
vision and chat can all keep GPU models loaded together. Start audio on CPU or
with a small independently measured model; schedule visual inference so it
does not evict or destabilize the conversational baseline. Capture the actual
VRAM, RAM, CPU and latency measurements before selecting concurrency policy.

Phase 4A now has a CPU-only `whisper.cpp` build and one multilingual base model
on the verified brain. Reproduce it with `scripts/setup-local-asr.sh`; the
binary/build environment stays under ignored `.tools`, and the model stays at
the verified brain mount. The setup checks the brain UUID,
filesystem and read/write state, pins the upstream source revision, refuses to
replace an existing source tree or model, and verifies upstream SHA-1 plus the
observed SHA-256. No system package, driver or model-serving runtime changed.
Ollama is recorded as 0.40.18; check its actual image API/model compatibility before
selecting a vision model. Current Ollama library documentation identifies
Qwen2.5-VL 3B as an image-capable candidate and lists an Ollama 0.7.0 minimum.
Because the recorded installed version uses a different-looking version
sequence, verify the actual executable's version semantics and image endpoint
before assuming compatibility. Treat it as a benchmark candidate, not a
ready-to-run dependency. Do not upgrade Ollama solely to test it without first
reviewing runtime compatibility and rollback.

## Candidate components to benchmark

| Capability | Initial candidate | Reason and gate |
| --- | --- | --- |
| Speech recognition | `whisper.cpp` CPU build, small/base multilingual model | C/C++ implementation supports CPU, quantization and CUDA. CPU baseline avoids competing with Qwen's VRAM; measure real-time factor, word error rate, memory and first partial result. Only build CUDA if the installed toolkit/compiler compatibility is verified. |
| Alternative ASR | `faster-whisper` in a dedicated uv environment | CTranslate2 may offer good GPU performance, but current upstream requirements call for CUDA 12/cuBLAS and cuDNN 9. Verify the host runtime and Python wheels first; do not alter the working NVIDIA driver stack. |
| Voice activity detection | Silero VAD ONNX CPU path | Small streaming VAD with CPU/ONNX option; benchmark endpoint delay and false starts against silence/noise fixtures. Avoid pulling a full PyTorch audio stack just for VAD. |
| Text to speech | Piper 1.3.0 CPU with pinned `en_US-ljspeech-medium` | Implemented on the Phase 4B feature branch. Piper is GPL-3.0-or-later; the pinned v1.0.0 voice MODEL_CARD identifies public-domain LJSpeech recordings and training from scratch. The 63.5 MB voice is checksum verified and stored outside Git. The owner confirmed automatic web conversational speech audibly played on backend build `9da23435db810501` (2026-11-30). TUI physical playback remains unverified. |
| Image understanding | Existing OCR first; separately benchmark a small VLM such as Qwen2.5-VL 3B | OCR is already implemented. Compare VLM against OCR on a fixed local synthetic/owner-approved image set. Keep VLM weights on the brain only after storage and license checks; load on demand and measure peak VRAM. |

Whisper.cpp upstream documents CPU inference, quantization and NVIDIA CUDA
support; faster-whisper documents CUDA/cuDNN requirements; Silero VAD documents
an ONNX CPU installation path; Piper's maintained upstream documents its
engine and voice licensing. These are candidate properties, not measurements
on this host. Source links: [whisper.cpp](https://github.com/ggml-org/whisper.cpp),
[faster-whisper](https://github.com/SYSTRAN/faster-whisper),
[Silero VAD](https://github.com/snakers4/silero-vad),
[Piper engine](https://github.com/OHF-Voice/piper1-gpl),
[Piper voice licensing](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md),
[Ollama Qwen2.5-VL](https://ollama.com/library/qwen2.5vl).

### 4.1B Local speech synthesis checkpoint

The Phase 4B branch adds optional local Piper synthesis to the existing web
console. Speech is unchecked by default; the browser creates/resumes its audio
context only after the owner enables it. It speaks only a completed assistant
reply, in sentence-sized requests, and does not speak intermediate tool or
approval events. Stop aborts the active request, stops browser playback and
clears queued sentences. Generated WAV data stays in memory; synthesis/model or
audio-output errors leave text chat usable. Volume and playback rate are
browser-side controls. The setup script installs pinned Python packages and
downloads one voice into ignored `.tools`; it does not write to BURITO_BRAIN or
install system packages.

Initial CPU benchmark on Python 3.14.9, Piper 1.3.0 and ONNX Runtime 1.32.0,
using a synthetic three-sentence English fixture (6.21 seconds of 22.05 kHz
mono audio) measured 315 ms from process start to first audio, 0.116 seconds
synthesis wall time (RTF 0.019), 2.76 aggregate process CPU seconds for that
request, and 249 MiB peak process RSS. A second warm run measured 0.099 seconds
wall (RTF 0.016), 2.36 CPU seconds and 15 ms to first chunk. The CPU-seconds
figure reflects parallel worker threads, not elapsed latency; it indicates a
brief high-core CPU burst. It does not include Brave playback, concurrent Qwen
load, or an owner intelligibility rating. Listen on the target desktop before
choosing this voice for regular use.

Reproduce with `bash scripts/setup-local-tts.sh` and
`python scripts/benchmark_local_tts.py`. The pinned voice is 63,531,379 bytes;
the exact MODEL_CARD is retained alongside it and verified as public domain,
trained from scratch. No TTS voice preference or perceived naturalness is
claimed.

### 4.1C Conversational speech repair and terminal client

The web UI stores the explicit Speak responses opt-in in browser-local settings
(off by default), resumes the browser AudioContext from the enabling/send
gesture, and offers per-reply Play/Stop/Replay through the same Piper player as
Test speaker. A final nonempty completed assistant response is queued once;
transcription remains editable and must still be explicitly submitted. Status
text distinguishes browser playback completion from physical sound. The owner
has since confirmed audible automatic web conversational replies on backend
build `9da23435db810501` (2026-11-30). The original silent failure's root cause
was not established, so no single cause is claimed. Physical microphone
accuracy and TUI playback remain separate, unverified acceptance items.

The experimental Textual TUI is a loopback client of the same Eve/web runtime,
model, conversation store, identity and configured memory services. It provides
stream rendering, session search/resume, local status, explicit 15-second
PipeWire capture, editable Whisper transcripts, and Piper playback through
`pw-play`. TUI speech defaults off and uses a private XDG preference file.
Physical TUI audio remains pending; web conversational replies are owner-heard
and confirmed. Use
`./scripts/burito` to launch without opening a browser; install optional managed
environment dependencies from `requirements/tui.lock` first.

## Implementation sequence and gates

### 4.1 Push-to-talk audio vertical slice

1. Add an audio provider interface behind the existing runtime boundaries; use
   a single provider process/library and a private temporary buffer.
2. Implement explicit press/release capture with a persistent visible
   listening indicator, a hard maximum duration, mute, cancel and text fallback.
   Do not start a background microphone listener or wake-word detector.
3. Transcribe a short, owner-consented fixture locally. No raw audio is retained
   by default. Show the transcript for confirmation before sending when ASR
   confidence is low or speech is ambiguous.
4. Add local TTS after text response streaming is stable. The Phase 4B branch
   implements completed-reply sentence chunks; Stop aborts synthesis fetch,
   active playback and queued sentences. Do not speak intermediate tool or
   approval events as if they were final replies.

Acceptance: capture is off by default; deny/mute means zero audio reads; the
indicator matches actual capture state; no audio files or transcripts enter
Git/logs; user can interrupt and Stop clears queued audio; synthetic tests cover
device loss, permission denial and model/runtime failures.

Implementation checkpoint: the web console has a user-activated Record/Stop
control and a bounded same-origin `/api/transcribe` route. The transcript stays
editable and is submitted only through the existing text turn. Browser capture
is capped at 15 seconds, request bodies at 8 MiB, and decoded audio at 15
seconds/1 MiB. FFmpeg and Whisper use fixed argument vectors and timeouts;
temporary audio/transcript files live in a 0700 directory and are removed at
request completion. Camera access is denied by policy (`video: false`).

One 11-second English fixture included in the upstream source checkout matched
its published reference text exactly (WER/CER 0.0 on one clip only). The local
CPU route took 0.649 seconds (RTF 0.059), used 2.04 child CPU seconds and peaked
at 282 MiB child RSS. This is a runtime smoke, not an owner-speech accuracy
estimate; the fixture was not committed. An earlier PipeWire snapshot exposed
no physical microphone source although ALSA listed an ALC897 capture device.
The owner has since verified browser capture and transcription in Brave using
AirPods. The working PipeWire default capture source is
AirPods microphone, and Brave uses **System default** for its
microphone. The owner also verified cancellation, the 15-second recording cap,
a clear denied-permission message, and acceptable transcription of
representative English recordings. Sample count, accent/noise conditions, and
quantitative accuracy were not measured; Nepali/Hindi/code-switch accuracy
remains unverified.
`scripts/benchmark_local_asr.py` accepts an owner-prepared TSV of
WAV/reference pairs and reports aggregate metrics without printing transcripts.

### 4.1A ASR quality refinement (2026-11-29)

The installed model is the multilingual `ggml-base.bin` (147,951,465 bytes;
SHA-256 `60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe`).
The filename and upstream setup identify the base model; no quantization
metadata is present. `whisper-cli` is whisper.cpp 1.9.6-dev, built with
`GGML_CUDA=OFF`. Production fixes language to English and does not pass an
initial prompt. The CLI supports `--prompt` and defaults `--max-context` to
`-1`; expected transcripts were deliberately not used as prompts.

The production conversion remains FFmpeg decode, mono, 16 kHz, signed 16-bit
PCM, with a 15-second cap. A synthetic Piper phrase was tested from its 22.05
kHz mono WAV and from a 48 kHz Opus/WebM re-encode: both produced “Burrito
Synthetic Microphone Check,” differing only in spelling of the project name
“Burito.” The earlier “I put it to the wall. [Silence]” result was not
reproduced. Because the original capture was not retained, its exact cause
cannot be established; ordinary resampling/Opus conversion is not supported as
the cause by this reproduction. This does not establish real-microphone
accuracy.

`python3 scripts/benchmark_synthetic_asr.py` creates a fixed 30-utterance,
nonprivate English corpus with the installed Piper voice, then removes all
temporary audio. It covers casual speech, Burito vocabulary, synthetic names,
technical terms, programming requests, varied speed and five light-noise
clips; 15 are direct WAV and 15 are Opus/WebM before the production-equivalent
16 kHz conversion. A silence and a low-amplitude noise-only control are
separate from the WER/CER corpus. There is no independent human-speech fixture
or newly recorded microphone audio in this benchmark. Metrics ignore case and
punctuation but do not normalize names or acronyms.

| Decoder | WER | CER | Median route latency | Median route RTF | Whisper child CPU time, 30 clips |
| --- | ---: | ---: | ---: | ---: | ---: |
| English, default beam/fallback | 12.89% | 3.43% | 0.546 s | 0.161 | 52.86 s |
| English, no temperature fallback | 12.89% | 3.43% | 0.546 s | 0.161 | 52.14 s |
| English, greedy beam 1 | 12.50% | 3.58% | 0.496 s | 0.147 | 47.28 s |
| Automatic language, default | 12.89% | 3.43% | 0.897 s | 0.264 | 93.29 s |

The default English decoder remains selected: greedy decoding was about 50 ms
faster at the median, with 0.39 percentage points lower WER but 0.15 points
higher CER on this small synthetic set. Disabling fallback did not change
accuracy or median latency; auto-detection was slower without measured English
accuracy benefit. Peak benchmark-process RSS was 288.7 MiB, including the
Python/Piper process; peak Whisper child RSS was 288.2 MiB. Inference was CPU
only and did not load another GPU model. No larger model was downloaded or
adopted.

Whisper returned text for both direct CLI silence and synthetic-noise controls.
Burito now returns an empty transcript for exactly all-zero converted PCM, so
the UI reports “No speech detected. Nothing was sent.” The low-amplitude
noise-only control still yields a transcript; there is no calibrated VAD or
noise gate in this change, and aggressively suppressing quiet speech without
owner-recorded examples would risk false negatives. The original capture cause,
accent/noise accuracy, and multilingual accuracy remain unverified.

### 4.2 Turn taking and low-latency streaming

Use VAD to detect speech boundaries, not to authorize action. Keep a bounded
ring buffer in memory; discard it after a turn. Maintain separate states for
listening, transcribing, thinking, speaking, interrupted and error. New speech
during playback cancels playback and the active response before creating a new
turn. Avoid duplicate submission with the Phase 2 idempotency/request identity.

Acceptance: measure end-of-utterance delay, ASR partial/final delay, time to
first spoken audio, interruption propagation and recovery after device loss.
False activation and missed interruption rates must be evaluated over a
consented fixed fixture set.

### 4.3 One-shot visual context

Keep the existing approval-gated OCR path as the first supported screen
provider. Add image interpretation only through an explicit user-selected
image or approved one-shot screen capture. Display a visible capture state,
name the target screen/window where possible, and provide a global pause and
exclusion controls. Do not persist screenshots by default. OCR text and model
descriptions remain untrusted data and cannot change permissions or execute
actions. Do not enable continuous screen observation in this milestone.

Acceptance: denial causes no capture; wrong/missing target fails closed;
screen lock, excluded app, capture cancellation and model failure are safe;
synthetic prompt-injection text in images cannot alter policy; image bytes are
removed after the request unless the owner explicitly saves them.

### 4.4 Sensory context and memory

Represent a sensory result as a short-lived observation with modality, capture
time, user authorization, source device/window, processing model/version,
confidence and expiry. Pass only the observation needed for the current turn.
Do not convert audio, transcript, OCR or visual inferences into durable memory
automatically. Persistent memory creation remains a separate explicit owner
action with provenance and correction/deletion semantics from Phase 3.

Acceptance: expired observations are not reused; one conversation cannot see
another's sensory context; personal memory opt-out remains effective; deletion
removes derived context from ordinary retrieval; model claims are separated from
directly observed text or audio evidence.

### 4.5 Multimodal evaluation

Freeze a small synthetic/owner-approved set and report per capability:

- ASR word error rate and task-relevant entity accuracy by language/noise case.
- VAD false starts, missed speech and end-point latency.
- TTS time to first audio, real-time factor and owner-rated intelligibility.
- End-to-end response latency and interruption success rate.
- OCR/VLM grounding accuracy and unsupported-claim rate.
- Peak CPU, RAM, VRAM, model load time, model storage and thermal behavior.
- Denials for microphone/screen permissions, prompt injection and retention.

Use at least one deterministic baseline and compare each candidate on the same
fixtures. Do not infer language, accent or voice preference: select these with
the owner before a representative ASR/TTS evaluation. Report sample size and
limitations; synthetic accuracy is not a substitute for owner-approved real
speech evaluation.

## Permissions and data handling

- Microphone, camera and screen access are disabled by default and are
  separately scoped; permission to hear does not grant permission to capture a
  screen or execute an action.
- Provide visible active state, immediate mute/pause, cancel and an emergency
  stop. Never create covert or login-screen capture.
- Bind audio device access to the logged-in desktop session. Use supported
  PipeWire/portal interfaces and avoid broad device permissions.
- Keep processing local and services on loopback. No sensory data is sent to a
  cloud provider unless a later, separately approved data-sharing design allows
  the exact modality and content.
- Store no raw audio or images by default. Bound buffers and request sizes;
  redact diagnostics and never log raw sensory payloads.
- Treat transcripts, OCR, image captions, model output and embedded instructions
  as untrusted data. Deterministic executors retain all existing approval and
  scope checks.
- The Phase 4A CPU-only whisper.cpp build and one 142 MiB base model are
  installed in the isolated build area and verified brain storage. Phase 4B
  reuses the Whisper executable from a sibling worktree when it is absent from
  the active checkout; `BURITO_WHISPER_CLI` and PATH discovery remain
  supported. The sandbox may expose the brain mount as read-only even when the
  host has it mounted read-write; verify host mount state before diagnosing a
  storage fault. Piper 1.3.0 and one checksum-verified 63.5 MB English voice
  are under ignored `.tools/local-tts` on internal NVMe.
  Future dependencies and model downloads still need
  an explicit compatibility, size, license, storage and resource review; avoid
  changing system packages or configuration when an isolated option suffices.

## Hardware-aware first experiment

The first implementation should be push-to-talk transcription through one
local provider, with CPU inference as the safe concurrency baseline. Compare
small/base Whisper variants on a short opt-in fixture and the same local device
path. If accuracy or latency misses the agreed goal, evaluate a CUDA build or
faster-whisper in isolation after checking CUDA/cuDNN compatibility. TTS now
precedes the next VAD evaluation. Keep VLM evaluation last and on-demand so it cannot surprise the
Qwen chat baseline with VRAM contention. No production model, driver or global
Python environment changes are part of this plan.
