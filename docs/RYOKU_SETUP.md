# Burito environment on Ryoku and CachyOS

Audit performed on 2026-11-25 against GitHub HEAD `35d7f6b`. The setup commands below run from the checkout with the existing shell and toolchain.

## Latest host verification — 2026-11-26

The host is Ryoku CachyOS/Arch with Hyprland, i9-14900K, RTX 5070 (12 GB),
32 GB RAM, and a Kingston 2 TB NVMe. Host `nvidia-smi` reports driver
620.70.06 and CUDA UMD 13.5. From the owner session, a short local Ollama
request to `burito-local:latest` succeeded. During `ollama ps`, Qwen3 8B used
the `llamacpp` runner, 100% GPU, 8,192 context, and 6.3 GB of model memory.
Ollama 0.40.18 is installed in a local tool directory; no driver, server or
model was installed or downloaded during this check. The restricted Codex
namespace does not expose GPU device nodes or host loopback, so its failed
`nvidia-smi`/API calls do not contradict this host test.

The owner's Transcend StoreJet is a 4.00 TB nominal ext4 brain volume. Its
serial number and filesystem UUID are intentionally omitted from this
repository; verify them locally with `lsblk -f`, `blkid`, and `findmnt`. It is
mounted read/write at the configured brain mount, whose root is owned by the
service account with mode 700; `df` reported 3.6 TiB free.
`findmnt --verify --verbose` reported zero errors and warnings.
An authorized unique 163,840-byte scratch write/read/fsync/SHA-256 test passed
and removed only its own file. The v1 manifest and empty v1 memory database
were subsequently created and tested with synthetic data. The owner reports
SMART passed; this session could not query it without the owner's sudo
password. Reboot persistence and an independent durable backup remain unverified.

The previous USB 2.0 path produced CRC/read errors. Kernel logs after the
SuperSpeed reconnect show no later read/CRC error, but record one unsupported
discard command during setup. The mount and small write test do not guarantee
future drive reliability.

## Reproduce the setup

Run `python3 scripts/check-source-integrity.py` with Node 26 on PATH before installing dependencies. The failure notes below describe the original audit of `35d7f6b`. See the recovery report for the corrected tree.

```bash
bash scripts/setup-environment.sh --check
bash scripts/setup-environment.sh --python
uv pip check --python .venv/bin/python
bash scripts/setup-environment.sh --runtime
```

The first command validates interpreter versions and parses the tracked npm manifests. The Python command creates a checkout-local environment with pip seeded by the installed interpreter. The runtime command installs from the checked-in npm lockfile and runs eve discovery and the Node test suite with discovery telemetry disabled. These commands can be run separately.

On this revision, `--check` and `--runtime` stop at the invalid npm manifest. Direct `npm ci` also rejects the lockfile. The Python foundation has no third-party dependencies, but its current suite reports 25 test entries with four import errors and one skip. Multiple tracked files contain invalid UTF-8 across Python, the runtime, and the browser extension. The manifest fetched directly from GitHub hashes to the same blob as the local manifest. The most recent fully readable revision is `c6ec1a5`, three commits before HEAD. In a temporary checkout, it passed 56 Python tests and locked npm installation. Eve discovery ran and two of six Node tests failed on desktop-tool registration and the application execution handler. For an earlier baseline, `9a53881` passed all 23 Python tests and all four Node tests. Compare with these revisions during recovery. Recover the corresponding current files from a healthy source or backup before proceeding with Burito development.

## Toolchain and host checks

| Component | Verified version or result | Role or remaining work |
| --- | --- | --- |
| Git and GitHub CLI | Git 2.56.1, gh 2.103.3, remote HEAD reachable | Source control and repository operations. gh authentication is absent. CLI login is needed for account actions. |
| Python, pip, uv | Python 3.14.9, pip 26.2.2, uv 0.13.7 | Python 3.11 and 3.14 are tested in CI. The isolated environment passes pip and uv dependency checks. |
| Node and npm | Node 26.13.1, npm 12.2.2 | Eve requires Node 24+. CI uses Node 26. npm is the lockfile owner. pnpm and a standalone TypeScript compiler are absent and unneeded for the current eve path. |
| Build tools | GCC 16.2.1, Clang 23.1.4, Make 4.4.1, pkgconf 3.0.10, glibc 2.44, base-devel present | Native builds if required later. pkg-config resolves both SQLite and PipeWire headers. CMake is absent and has no current build target. |
| Rust | rustc 1.99.1 and Cargo 1.99.1 | Available for future native tooling, with rustfmt and Clippy installed. Burito currently has no Cargo build. |
| Docker | 29.9.3 client, daemon socket absent, Compose absent | The checkout has no container or Compose definitions. |
| SQLite | CLI and Python both report 3.54.1 | Local memory database and inspection. |
| CLI utilities | rg 15.2.0, fd 10.5.0, jq 1.8.2, fzf 0.74.5, curl 8.23.0 | Search, JSON, selection, and HTTP. tree and wget are absent. eza and curl cover the current workflow. |
| Tests and debugging | unittest, Node test runner, GDB 18.1 | Unit tests and native debugging. No Ruff, pytest, or ShellCheck configuration or dependency is declared. |
| Media | FFmpeg 9.0.2, PulseAudio, ALSA, and V4L2 support | Synthetic audio processing passed. PipeWire default sink resolves. No default capture source resolved during this audit. |
| Graphics | RTX 5070, 12,227 MiB VRAM, NVIDIA 620.70.06, CUDA UMD 13.5 | Host `nvidia-smi` passed. Ollama detects Blackwell compute capability 12.0 through CUDA. |
| Compositor and app launch | Hyprland 0.57.2, working `hyprctl -j clients`, `gtk-launch`, `xdg-open`, `wl-copy` | Current Burito window integration was written for KWin. A Hyprland provider is later application work. |
| Desktop IPC and services | PipeWire 1.6.11, WirePlumber 0.5.19, D-Bus 1.16.2, systemd 262.2 | Host user bus and audio services respond. Portal 1.22.1 and Hyprland backend 1.5.0 are active. |
| Screen capture and notifications | grim 1.5.0, slurp 1.5.0, notify-send 0.8.9 | Tools present. Use the portal ScreenCast interface for user-authorized streaming, and grim with slurp for still capture. No screen or microphone content was recorded. |
| Remote and mobile | OpenSSH 10.6p1 client, sshd inactive, KVM accessible, WireGuard kernel module available | Flutter, Dart, Android SDK/adb, Java, Tailscale and WireGuard userspace tools are absent. |

Pacman has 824 candidate updates according to the cached sync databases. Project setup used no system package transaction. For future native packages, review a full Arch/CachyOS upgrade through the normal Ryoku update flow and obtain approval before any system transaction. The packaged `ollama-cuda` depends on the full `cuda` toolkit (about 5.36 GiB installed before other dependencies). This setup uses the official Ollama archive with bundled runtime libraries and the working host driver. [Arch system maintenance](https://wiki.archlinux.org/title/System_maintenance#Partial_upgrades_are_unsupported) · [NVIDIA CUDA driver compatibility](https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/)

## Ollama and storage

The 2026-11-25 initial audit saw only the 1.8 TiB NVMe and did not see the
external drive. That snapshot is superseded by the host verification above.

```bash
bash scripts/setup-environment.sh --install-ollama
bash scripts/setup-environment.sh --serve
```

In a second terminal:

```bash
bash scripts/setup-environment.sh --ollama pull qwen3:8b
bash scripts/setup-environment.sh --ollama create burito-local -f config/ollama/Modelfile
bash scripts/setup-environment.sh --ollama show burito-local
python3 scripts/benchmark-ollama.py
```

The installer pins Ollama 0.40.18 and checks the official release asset SHA-256. It reuses an Ollama already on PATH. The x86-64 Linux archive is 1.65 GB compressed and occupies about 2.5 GiB extracted. The server listens at `127.0.0.1:11434`, disables cloud inference, uses one concurrent runner slot, and writes model blobs under the ignored `models/ollama` directory. This endpoint is available to processes on the host. The audit launched it as transient user unit `burito-ollama.service`. Use `systemctl --user stop burito-ollama` to stop that instance.

The existing Modelfile sets an 8,192-token context on Qwen3 8B. Its Q4_K_M weights require a 5.2 GB download, with additional GPU space for inference buffers and the context cache. Keep 8K as the initial setting for the 12 GB card. The model advertises a 40K context. Actual usable context depends on offload, KV cache, desktop VRAM usage, concurrency, and workload. [Ollama Qwen3 tags](https://ollama.com/library/qwen3/tags) · [Official Ollama release](https://github.com/ollama/ollama/releases/tag/v0.40.18)

The benchmark uses a cold load, three warm generation samples, and a synthetic long-prompt recall check at 4K, 8K, and 16K. It prints actual prompt tokens, recall, median generation tokens/sec, sampled system RAM and GPU VRAM, and Ollama's model placement. Host RAM and GPU samples include desktop and background processes. The benchmark unloads the tested model after each context size. Use an idle desktop and avoid concurrent inference for comparable results.

Measured on the RTX 5070 with Ollama 0.40.18 and the Q4_K_M model. Short-prompt generation is the median of three runs. The long prompt tests capacity and instruction following separately.

| Allocated context | Long prompt tokens | Generation tok/s | GPU offload | Peak host RAM MiB | Peak GPU VRAM MiB |
| ---: | ---: | ---: | --- | ---: | ---: |
| 4,096 | 3,623 | 97.9 | Full | 6,538 | 6,207 |
| 8,192 | 7,719 | 97.5 | Full | 6,569 | 6,905 |
| 16,384 | 15,911 | 97.5 | Full | 6,596 | 8,075 |
| 32,768 | 32,295 | 97.3 | Full | 6,723 | 10,854 |
| 40,960 | 40,487 | 50.0 | Partial | 7,535 | 10,656 |

Every reply contained the code word. Only 4K followed the exact one-word format. The larger windows returned extra prose or reasoning text, so the results support retaining 8K for capacity and GPU headroom while checking structured output separately. The first model load took 20.85 seconds. Subsequent loads after unloading the runner took 2.17–2.46 seconds in the sweep. The raw sweep is in the local ignored `reports/ollama-context-sweep.jsonl` file. Reproduce it with `python3 scripts/benchmark-ollama.py --contexts 4096 8192 16384 32768 40960`.

Once the runtime is recovered, set `BURITO_LOCAL_MODEL=burito-local` and `BURITO_LOCAL_URL=http://127.0.0.1:11434/v1`. The Burito runtime should continue to use the loopback endpoint.

## Later feature dependencies

| Feature | Local approach and verification |
| --- | --- |
| Embeddings | Start with Ollama `/api/embed` and a dedicated embedding model when search needs it. Keep vectors and source IDs in SQLite initially. Record the model digest and vector dimension and reindex when either changes. |
| Speech recognition | Evaluate whisper.cpp or faster-whisper using a short, consented audio fixture. Compile whisper.cpp only when needed, or pin faster-whisper in a separate uv environment with wheel support verified for its Python version and CTranslate2 backend. |
| Speech synthesis | Optional Phase 4B Piper CPU engine and one verified English voice; install with `bash scripts/setup-local-tts.sh`, then run `python scripts/benchmark_local_tts.py`. Voice assets stay in ignored `.tools/local-tts`, outside Git and the read-only brain mount. |
| Vision | Evaluate a small quantized multimodal Ollama model separately. Use user-authorized portal capture and keep model concurrency low to stay within the shared VRAM budget. |
| Android | When a Flutter client exists, use the official Flutter SDK with its bundled Dart, the Android SDK and JDK required by that project's Gradle tooling. Check `flutter doctor -v` and `adb devices`. Host KVM is accessible for eventual emulator use. iOS building and signing belongs on the Apple Silicon MacBook with Xcode. [Flutter Android setup](https://docs.flutter.dev/platform-integration/android/setup) |
| REST and WebSocket | The installed Node runtime and curl are enough for local REST and WebSocket development. Node has a WebSocket client. Review the recovered runtime before selecting a server dependency. |
| Private remote access | A future device can use an authenticated application API over Tailscale or WireGuard, or an SSH local port forward. Keep direct Ollama access bound to loopback. Approve any host service, VPN enrollment, or remote access change separately. |

## Optional local speech recognition (Phase 4A)

The current Phase 4A path uses the pinned CPU-only `whisper.cpp` CLI and one
multilingual Whisper base model. With the expected BURITO_BRAIN mounted, run
`bash scripts/setup-local-asr.sh`. The script verifies the configured brain
UUID, ext4 filesystem and read/write mount before touching the model directory;
it pins the source revision and verifies both published SHA-1 and recorded
SHA-256 before accepting the model. Build tools live under ignored `.tools`,
and the 142 MiB model is stored at
the verified brain mount. It does not modify system
packages or GPU drivers. The tested CPU process used about 282 MiB peak RSS on
one 11-second fixture; one exact transcription is a smoke check, not an accuracy
claim. The benchmark harness accepts a local TSV of WAV paths, language codes
and reference text and reports aggregate WER/CER and timing without printing
transcripts: `python3 scripts/benchmark_local_asr.py --help`.

The web console requests microphone permission only after the owner presses
Record, caps capture at 15 seconds, offers cancellation, and presents an
editable transcript; it does not submit automatically or retain raw audio.
An earlier host snapshot found no physical source exposed by PipeWire. The owner
verified live speech-to-text in Brave with AirPods using the
AirPods microphone PipeWire source and Brave's **System default**
microphone selection. The owner also verified Cancel, the 15-second capture
limit, a clear denied-permission message, and acceptable transcription of
representative English recordings. Sample count, accent/noise conditions, and
quantitative accuracy are unmeasured; multilingual accuracy remains open. Press
Record and allow the browser's normal microphone prompt. Camera capture remains
denied by the web policy.

## Optional local speech synthesis (Phase 4B)

The browser's **Speak responses** checkbox is unchecked by default and is
enabled only when the local Piper engine and voice pass readiness checks. It
speaks only the completed assistant reply; it does not read streamed tool or
approval events. Stop speaking cancels playback and clears sentence requests.
Volume and rate apply in the browser, and generated WAV buffers remain in
memory. TTS failures do not disable text chat.

Install the CPU runtime in ignored `.tools/local-tts` with
`bash scripts/setup-local-tts.sh`. This pins `piper-tts` and its Python package
versions in `requirements/local-tts.lock`, downloads only the 63.5 MB
`en_US-ljspeech-medium` voice from the pinned Hugging Face v1.0.0 revision, and
checks the model SHA-256, config digest and retained MODEL_CARD. The voice
MODEL_CARD identifies public-domain LJSpeech recordings and training from
scratch. Piper itself is GPL-3.0-or-later. The script makes no system package,
GPU driver or BURITO_BRAIN changes. This setup was measured on Python 3.14.9;
run it with the same Python minor version used to start Burito.

From the repository root, start the integrated console with
`bash scripts/open-ui.sh` (Ollama must already be running). It keeps the local
web process alive and opens `http://127.0.0.1:8765/` in Brave. Enable **Speak
responses** from a user gesture and send a short sentence. **Test speaker**
plays a fixed local Piper phrase without invoking the language model. Its status
reports generation, WAV receipt, decode, browser playback, cancellation, and
errors; browser playback completion does not prove physical audibility. The
owner physically confirmed automatic conversational replies on backend build
`9da23435db810501` on 2026-11-30. That does not establish physical TUI playback
or microphone-to-speaker acceptance. Reproduce local CPU measurements with
the benchmark command; it reports timing/resource metadata, not input text.


## Phase 1 web console

From the Phase 1 worktree with Ollama already running, install the locked
runtime, then start an isolated web session.

```bash
bash scripts/setup-environment.sh --runtime
python3 -m burito web --temporary-data --model burito-local --context-tokens 8192
```

Open `http://127.0.0.1:8765/` directly. The console checks Eve, its chat bridge
and the selected model before enabling the composer. Add `--notify` to request
a generic desktop notification on completed replies. Each temporary run creates
its own lesson database. Normal startup expects the mounted brain drive and
does not fall back to an internal database. For the desktop launcher, set
`BURITO_WEB_MODEL=burito-local` if that is the installed alias.

CLI sessions with `--enable-desktop-control` can list Hyprland 0.57+ windows and
request approval to focus a stable window ID. KWin keeps its existing listing
and focus implementation. OCR and native-field insertion retain their existing
KDE-specific requirements. Window captions are transient and excluded from
host access audit records.

### Synthetic conversation persistence and evaluation

To test restart behavior without opening private brain data, create an empty
temporary directory and pass it separately from the lesson database.

```bash
conversation_state=$(mktemp -d)
python3 -m burito web --temporary-data --conversation-dir "$conversation_state" --model burito-local --context-tokens 8192
```

Reuse the same directory in a subsequent launch to reopen the synthetic chats.
Normal startup uses the XDG state directory for transcripts and still requires
the brain drive for lessons. The evaluator creates its own private temporary
state and uses only synthetic text. Run it with the locked runtime installed
and Ollama already running.

```bash
python3 scripts/evaluate-conversation.py
python3 scripts/evaluate-conversation.py --phase1-root /path/to/prepared/phase-1
```

The optional baseline compares full reply arrival in Phase 1 with first visible
text and total time in Phase 2. The reported tokens per second use provider
output-token accounting, including reasoning when Ollama reports it.

For an isolated offline smoke test, launch a separate Ollama process inside a
network namespace with only loopback enabled, then run
`python3 scripts/evaluate-conversation.py --offline-smoke` inside that namespace.
