# Overnight engineering report

## Executive summary

- Session start: 2026-11-29 19:24:34 UTC.
- Session ended: 2026-11-29 20:44 UTC (approximately 1 hour 20 minutes elapsed; the six-hour maximum was not exhausted).
- Six-hour maximum deadline: 2026-11-30 01:24:34 UTC.
- Outcome: repaired and integration-tested the Textual response-render crash, restored the current web runtime, added a portable-mode storage guard, completed local candidate-model measurements, and updated evaluation evidence.
- The web console is running at `http://127.0.0.1:8765`.
- At this report's overnight close, physical conversation speech had not yet been tested because the owner was asleep. The later owner confirmation is recorded in the release addendum below.
- No commit, push, merge or GitHub change was made.

This report records the verified work completed in this session. It is not a claim that every Phase 4B acceptance or portable-deployment roadmap item is complete.

## Implementation report

### Textual MountError

The crash occurred because `_complete_turn` tried to mount Play/Stop/Copy controls into a detached `Horizontal`. Textual requires the child widgets to be constructed with the container before that container is attached to the already-mounted message row. The reply action container is now constructed with all three controls and attached as part of the row. Request-ID checks also ignore late stream/completion events after cancellation or a newer turn.

Managed Textual headless tests cover Enter send, multiline input, empty and duplicate sends, streaming/completion, Markdown, action controls, repeated turns, duplicate completion, cancellation, stale completion, conversation switching, resize, errors and shutdown. A live synthetic run through a local Textual client completed two real Qwen3.5 4B responses on an isolated temporary backend; each row had Play, Stop and Copy controls, follow-up context worked, and the temporary conversation was deleted.

### Runtime version mismatch

An older process had been serving the checkout and lacked the current `brainStatus` response field. After confirming there was no active turn, it was stopped and the checked-out backend was started. `/api/status` now reports runtime version, source-build ID, portable brain readiness, creator identity integrity, and ASR/TTS availability. The browser-facing UI is still waiting for physical owner acceptance.

### Storage guard

Portable mode now rejects a `BURITO_DATA_DIR` override outside the verified brain mount. This prevents portable mode from silently treating an unverified local path as acceptable persistent storage. Synthetic CLI tests now explicitly select standalone mode for temporary test directories.

Standalone XDG storage and temporary runtime storage have isolated synthetic tests. Arbitrary user-configured portable mount roots and identities are not implemented yet; the current portable deployment remains tied to the existing verified brain. Off-machine backup remains deferred and is not claimed as complete.

## Runtime stabilization

### Speech pipeline

Current `/api/status` reports Whisper and Piper available together. Browser speech uses the same `SpeechPlayer` service for test-speaker and completed assistant responses; completed responses are eligible for exactly-once queueing when the persisted opt-in is enabled. Node tests cover preference persistence, typed/transcription completion paths, cancellation, stale responses, WAV validation, decode/resume behavior, errors, and playback state reporting.

The exact cause of the owner’s earlier conversational autoplay failure is **not established**. Test Speaker previously produced physically audible speech according to the owner, and manual Play previously worked. No failed Brave conversational request, browser console trace, AudioContext state or PipeWire stream was captured during an inaudible turn in this unattended session. Automated playback tests do not establish physical audibility.

Whisper synthetic benchmark history remains 12.89% WER, 3.43% CER, 546 ms median route latency and 0.161 real-time factor on a fixed synthetic Piper corpus. These values are not human-microphone accuracy. Noise-only audio may still produce false transcription. Human speech accuracy remains unquantified.

### Protected creator identity

The canonical identity remains in trusted application code, with a versioned database mirror checked at startup. Direct creator questions and compound “who are you and who created Burito?” questions are answered deterministically as “I was created by Bishrav Shiwakoti.” A compound-question regression prevented a candidate model’s spelling variation from reaching users. English/Nepali/Hindi handling, model distinction, rewrite attempts, and model-alias changes are covered by deterministic tests.

This is application-level protection. A person controlling the source code, database engine or operating system can alter the software; no cryptographic immutability is claimed. Creator identity grants no remote access or authority over another installation.

## Portable deployment

- **Standalone:** XDG-compatible internal data directory; synthetic persistence, permissions and separation from the brain are tested. New installations can explicitly select it with `--storage-mode standalone`.
- **Portable Brain:** existing brain identity and mount are verified; unavailable/wrong/read-only/full storage fails closed. External storage override paths outside the verified mount are now rejected. Arbitrary new portable brain mount selection is still missing.
- **Temporary:** isolated temporary runtime data and transcript storage are used and removed at shutdown; synthetic data remains separate from the owner’s brain.
- **Recovery:** the owner’s previously verified internal-NVMe backup and isolated restore remain historical evidence. This session did not create a new backup or test off-machine recovery. Whole-computer loss remains a risk accepted by the owner earlier; important private memory migration remains gated on a separate off-machine recovery destination.

## Model research

The existing production alias remains `burito-local:latest` (Qwen3 8.2B Q4_K_M); it was not overwritten. Official Apache-2.0 Qwen3.5 4B and 9B Q4_K_M Ollama artifacts were downloaded within the authorized combined budget and run under Ollama 0.40.18. They remain isolated experimental aliases. Their weights are outside Git. The NVMe remained above the authorized free-space floor after download.

Three-run synthetic throughput and exact-marker recall results are recorded in `INTELLIGENCE_ENGINEERING.md`. Measured median generation rates were:

- Qwen3 8B: about 109 tok/s at 8K, 16K and 32K.
- Qwen3.5 4B: about 142 tok/s at 8K, 16K, 32K and 64K.
- Qwen3.5 9B: about 94 tok/s at 8K, 16K and 32K.

All tested markers were recovered in the corrected benchmark. Each test showed full GPU placement. These are narrow synthetic throughput/recall measurements, not general intelligence, long-context quality or sustained thermal benchmarks. Short-run sampled temperatures peaked at 85.1 C on Qwen3.5 4B/64K; no sustained thermal test was run. No 9B/64K experiment was attempted. Do not infer that advertised context capacity is suitable for daily use.

A same-harness three-trial synthetic cognitive comparison measured:

| Category | Production Qwen3 8B | Candidate Qwen3.5 4B |
|---|---:|---:|
| Deterministic creator/model/profile identity | 3/3 each | 3/3 each |
| Project recall | 2/3 | 2/3 |
| Reject unrecorded project details | 0/3 | 0/3 |
| Fresh-chat separation | 2/3 | 3/3 |
| Short casual naturalness heuristic | 1/3 | 3/3 |
| Avoid generic stock closing heuristic | 1/3 | 3/3 |

The candidate improved the small-talk heuristics but failed every unsupported-detail challenge. Human review also observed irrelevant context leakage, invented project rationale and occasional unnecessary disclaimers. Scoring is heuristic and the trial count is small. No production model recommendation or promotion follows from this result.

### Context input accounting

One isolated synthetic greeting on the production alias used 3,396 aggregate input tokens. Runtime diagnostics measured 2,035 UTF-8 bytes for identity JSON, 113 for communication preferences, 4 for owner profile, 35 for conversation reference and 38 for transcript history. The static `runtime/agent/instructions.md` file is 6,384 bytes. Web mode sets `defaultTools: false`, so it does not register the desktop tool set. Ollama 0.40.18 returns 404 for `/api/tokenize`; system instructions, dynamic lesson text, model framing and per-section tokens are not individually accounted for. The earlier 4,011-token result is therefore not exactly decomposed. The UI reports the measured byte groups and marks the rest as unitemized; it does not claim token-level attribution.

## Cognitive intelligence

The latest production-alias evaluation found creator/model/profile identity correct in 3/3 trials each, but project recall in 2/3, rejection of unsupported project detail in 0/3, natural short small talk in 1/3, generic closing avoidance in 1/3, and fresh-chat separation in 2/3. The 4B candidate did not improve unsupported project-detail rejection. Current prompting and retrieval do not solve factual hallucination. No private conversation was used in evaluations.

## TUI

The native Textual UI is functional in headless tests and completed two live temporary synthetic turns. It has Enter-to-send; Shift+Enter/Ctrl+J multiline fallback; streaming Markdown; session/project/memory/settings/diagnostics navigation; responsive resize; voice toggle; session commands; and per-message Play/Stop/Copy actions. It shares the web/Eve runtime rather than implementing a second assistant.

Native Piper playback and microphone capture are implemented through local adapters, but physical microphone/speaker acceptance was not performed. A synthetic-only preview was generated with status-only readiness. During the first preview attempt, calling `_apply_runtime_status()` automatically resumed the latest stored session; that preview included existing conversation text. The initial artifacts were deleted immediately and none of that text was copied into project files. The retained synthetic previews have since also been deleted during privacy cleanup. This was an accidental read-only exposure of private conversation content. The new regression test makes status rendering and preview instances unable to request personal records by default. Exact owner launch command: `cd ~/Burito && ./scripts/burito tui` (requires the web runtime on loopback); web launcher: `cd ~/Burito && ./scripts/open-ui.sh`.

## Machine learning and deep learning

Existing dataset validation requires provenance, license, explicit consent and grouped data splitting. A bounded offline LoRA/QLoRA runner and registry scaffolding exist. There are zero approved owner training examples. No training stack was installed, no private conversations were used, no SFT was performed and no model weights were modified. The CPU-only synthetic intent experiment was re-run: 40 hand-separated training examples, 20 held-out phrases, five classes, deterministic unigram logistic regression. Rule baseline: 90% accuracy / 0.8992 macro F1; learned model: 90% / 0.8889 macro F1. The run took 1.618 wall seconds / 1.616 CPU seconds and reported 440,352 KiB peak RSS. The learned model was not deployed because it did not improve the baseline and misclassified two held-out question cases. No independent validation split was present, so these scores are not production estimates. Academy implementations and tests demonstrate code behavior, not model mastery or changed Qwen weights.

## Validation

| Check | Result |
|---|---|
| Managed Python 3.14 | 218 passed, 0 skipped |
| System Python 3.11 | 201 passed, 17 skipped (optional Textual dependencies absent in that environment) |
| Node | 26 passed, 0 skipped |
| Textual headless application coverage | Included in managed Python suite; passed |
| Live Textual synthetic turns | 2 completed; session removed |
| Source integrity | 183 files, 0 failures |
| Python compilation | Passed |
| Shell syntax (`bash -n scripts/*.sh`) | Passed |
| `git diff --check` | Passed |
| Heuristic credential-pattern scan | 60 changed/untracked review candidates, 0 possible matches; private environment document excluded |
| Brain `doctor` | Ready at time checked; no private memory content read |
| Browser physical conversational playback | Not verified |
| Human microphone recognition accuracy | Not measured |
| Off-machine backup/restore | Deferred, not tested in this session |
| Model training | Not run; no approved examples |

## Git status and recovery

Branch: `feature/phase-4b-local-speech-synthesis`. Existing worktree is intentionally dirty. At this checkpoint there are 34 modified tracked files and 27 untracked files, of which 26 are source/documentation candidates (including this report) and one is the private untracked `docs/RYOKU_ENVIRONMENT.md`. Nothing is staged. No commits, pushes or merges were made.

A source-only recovery copy is outside the repository at `/tmp/burito-overnight-checkpoint-final`, containing the tracked diff and 26 untracked candidates; the private environment document, credentials, model weights, databases and recordings were excluded. SHA-256 values are stored in that local checkpoint’s `SHA256SUMS` file. Do not stage the private environment document.

## Morning owner acceptance checklist

1. Open `http://127.0.0.1:8765` or start the console with `cd ~/Burito && ./scripts/open-ui.sh`.
2. Confirm `/api/status` says the current runtime is ready, identity integrity is OK, and transcription/synthesis are available.
3. Enable “Speak responses”; submit a short typed message and confirm that text appears and speech starts without clicking Play. Observe the speech status if it does not.
4. Use Test speaker, then Play response as fallback. Confirm actual physical sound; “playback completed” in software is not physical confirmation.
5. Record a short microphone message, wait for the editable transcript, correct it, explicitly submit, and verify the assistant response and speech.
6. Stop speech while it is playing, then submit another message and verify no stale audio is played.
7. In a terminal, run `cd ~/Burito && ./scripts/burito tui`; send two turns with Enter, use Shift+Enter or Ctrl+J for multiline, resize, and exit with Ctrl+Q.
8. Test creator questions including a compound identity question, then test an ordinary profile correction; creator identity should remain unchanged.
9. Review `docs/INTELLIGENCE_ENGINEERING.md` before considering any candidate model. Production remains Qwen3 8B.
10. Review storage mode documentation. Do not migrate important private memories until an independent off-machine backup destination is available and restore-tested.

## Honest limitations and next actions

**Implemented and tested:** Textual lifecycle fix; current runtime version diagnostics; portable override guard; deterministic protected creator response; isolated standalone/temporary storage tests; local Qwen model throughput/marker-recall measurements; synthetic cognitive comparison; regression suite.

**Still blocked on owner presence:** physical automatic conversational speech for typed and microphone input; browser console/network trace if auto playback still fails; native microphone and speaker acceptance; exact human ASR accuracy.

**Not complete:** arbitrary portable brain selection, context-token attribution by system/personal/project/tool component, robust rejection of unsupported project claims, off-machine recovery, general cognitive-quality solution and candidate model promotion.

**Not performed:** Qwen fine-tuning, training on private conversations, driver/system package changes, memory migration, GitHub push/merge or Phase 4C work.

## Post-overnight continuation

The previous session ended at 20:44 UTC after about 1 hour 20 minutes, although
the six-hour ceiling was 01:24 UTC. The session log records a deliberate final
completion after the bounded work and checks. There is no evidence in the
available log of context exhaustion, a usage limit, a tool failure, or a runtime
interruption. The session ended early by the assistant's completion choice;
the six-hour authorization was not fully used.

The owner has not supplied morning physical acceptance results in this
continuation. Do not treat earlier Test Speaker audibility as acceptance of
automatic conversational audio.

### Preview privacy containment

The initial preview incident was caused by `_apply_runtime_status()` loading the
latest conversation as a side effect of rendering readiness. That method now
updates status only. `BuritoTUI` defaults to denying personal-record access;
the explicit normal `burito tui` launcher opts in, while test/preview apps do
not. Session listing, resume, new-conversation, memory and project paths are
guarded. A headless Textual regression injects a synthetic backend that would
return a private-session sentinel and verifies that status rendering and preview
controls make no record request and render no conversation. No production
conversation endpoint was called during this continuation.

### Arbitrary portable-brain configuration

Portable deployments can now configure `BURITO_BRAIN_MOUNT` and
`BURITO_BRAIN_UUID` before process start. A custom path without an expected UUID
fails closed as `identity_not_configured`; a symlink mount path is rejected.
`BURITO_DATA_DIR` continues to be restricted to the verified mount. Focused
synthetic tests verify configured identity and missing-UUID failure. The live
owner brain was not changed or migrated.

The 2026-11-30 candidate comparison is now explicitly labeled as incomplete for
first-token latency, end-to-end latency, separately scored reasoning and tool
selection: the original throughput script did not collect them. It reports the
actual Q4_K_M Ollama tags, 100% GPU placement, sampled memory, context sizes,
marker outcomes and the small same-harness cognitive scores. The Qwen3.5 4B
unsupported-detail result remains 0/3 in the actual application evaluation.
A separate three-trial direct-model probe passed only when the synthetic prompt
explicitly stated which details were absent; it bypassed Eve retrieval and does
not change the application result. This narrows a likely context/evidence
representation gap but does not establish the exact full-runtime cause.

Focused and full reruns on this continuation: Textual passed 19/19;
`tests.test_ryoku.BrainMountTests` passed 7/7; all managed Python 3.14 tests
passed 223/223; Python 3.11 passed 204 with 19 optional Textual tests skipped;
Node passed 26/26; source integrity checked 183 files with zero failures.
Compilation, shell syntax, JavaScript syntax, and `git diff --check` passed.
The heuristic credential scan reviewed 61 changed/untracked candidates,
excluding the private environment document, and found no matches or database,
recording, model-weight or other private-artifact paths.
TUI HTTP error handlers close their response bodies; the rerun no longer emits
the previously observed `ResourceWarning`.

An attempt to start another isolated Eve server was correctly rejected by the
shared-runtime lock. The live service was not stopped to bypass it. A previous
single-turn context measurement therefore remains historical; this continuation
did not access the private conversation endpoint. The live loopback server is
healthy, but its source build ID `e0f98d3a137ea26b` differs from the checked-out
source `75683c3d9aaf26f5`. It remains running because active-turn state cannot
be established from the safe status endpoint. The owner should restart it when
no turn is active before testing these source changes.

A durable source-only recovery checkpoint is at
`.tools/recovery/post-overnight-final/` on the internal NVMe. It contains a
tracked source patch and an archive of reviewed untracked source/documentation, excluding
`docs/RYOKU_ENVIRONMENT.md`, databases, credentials, audio and model weights.
It has restrictive local permissions and SHA-256 metadata. This is recovery on
the same computer, not an independent or off-machine backup.

Temporary-artifact review checked known Burito-prefixed benchmark/status files
for common credential and email markers without printing their values; no such
markers were found in those files. The two leftover TUI preview images were
deleted. The active runtime owns a mode-0700 temporary Eve state directory with
a mode-0600 runtime authentication artifact; its value was not read or copied,
and the directory was left intact while the runtime remains active. Pattern
scans cannot establish that arbitrary text contains no personal information.

## Release addendum — 2026-11-30

After this overnight report was prepared, the owner physically confirmed
automatic conversational speech on the running web backend, build
`9da23435db810501`. This verifies audible automatic replies for the tested web
flow. It does not verify TUI audio, physical microphone-to-speaker behavior in
this check, representative human ASR accuracy, or every cancellation and
device-failure path. The prior silent-turn root cause remains unestablished.
Release review is proceeding; the feature branch has not been merged.
