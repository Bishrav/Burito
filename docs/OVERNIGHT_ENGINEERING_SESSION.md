# Overnight engineering session log

### Later owner acceptance update — 2026-11-30

The owner subsequently confirmed automatic conversational speech audibly
played on the web backend build `9da23435db810501`. This supersedes the
overnight log's pending status for that specific web interaction only. TUI
physical audio, quantified human microphone accuracy, and full
microphone-to-speaker acceptance remain unverified.

Session start: 2026-11-29 19:24:34 UTC
Maximum deadline: 2026-11-30 01:24:34 UTC
Working branch: `feature/phase-4b-local-speech-synthesis`

This log records work performed in the authorized six-hour engineering window.
It contains no owner conversation data or brain contents.

## 2026-11-29 19:24 UTC — start and safety checkpoint

- Verified the project root, branch, `HEAD`, tracked modifications, untracked
  files, staged state, and all local Git worktrees.
- The active worktree has 28 modified tracked files, 21 untracked files, and
  nothing staged. `docs/RYOKU_ENVIRONMENT.md` remains private and untracked.
- Created a local recovery checkpoint outside the repository at
  `/tmp/burito-overnight-checkpoint`: tracked patch SHA-256
  `c5984b1c2f4a5a798939b2d51a00abf2ce3cfd8ec71655f350c68a07fdcaf8dd`, and
  source-only untracked archive SHA-256
  `e7a0a2de14e26e4cbbac0168806a1b544398f0b6fcbd89aca252adddc06738b1`. The
  private environment document, databases, audio, model weights and credentials
  were excluded.
- Confirmed the reported Textual crash and began a lifecycle repair: streamed
  message actions are constructed with the message row and shown after
  completion, never populated by mounting children into a detached container.
- Added request-ID checks to ignore stale stream/completion callbacks after
  cancellation or a newer turn. Added a visible TUI voice toggle backed by the
  existing owner-only settings file; the previous `speak=False` value was the
  preference snapshot captured at submission, rather than evidence of a Piper
  engine failure.
- Focused Textual tests currently pass 16/16, including the actual headless
  Textual app, simulated backend event streaming, duplicate completion,
  cancellation, response control attachment, preference persistence and
  shutdown. Full regression has not yet been rerun after these changes.

## Remaining work

Priorities are the full regression and TUI review, safe runtime version
diagnostics and stale-process handling, automatic speech evidence, standalone /
portable / temporary storage isolation using synthetic data, measured model
baseline and any bounded candidate experiment that meets resource gates,
context token accounting, then final security/regression audit. Physical audio
acceptance remains unavailable during unattended work.

## 2026-11-29 20:35 UTC — regression, model and runtime checkpoint

- Managed Python 3.14 full suite: 218 passed. System Python 3.11: 201 passed,
  17 skipped because the optional Textual stack is not installed for that
  interpreter. Node: 26 passed. Source integrity: 182 files, 0 failures.
- `python3.14 -m compileall`, `bash -n scripts/*.sh`, and `git diff --check`
  passed. A credential-pattern scan over 59 changed/untracked review paths
  (excluding `docs/RYOKU_ENVIRONMENT.md`) found no possible matches.
- Added portable-mode validation so `BURITO_DATA_DIR` cannot redirect a
  portable configuration outside the verified Brain mount. Updated synthetic
  local-path fixtures to select standalone mode; the focused 37-test set passed.
- Re-ran a matched three-trial synthetic identity/cognition evaluation for the
  production Qwen3 8B and Qwen3.5 4B candidate. Creator/model/profile scores
  were 3/3 for both. Project recall was 2/3 for both; rejection of missing
  project details was 0/3 for both. Production naturalness/closing scores were
  1/3 and 1/3; 4B scores were 3/3 and 3/3. These are small heuristic runs,
  not proof of model superiority.
- Completed isolated Ollama throughput and exact-marker tests: production 8B
  at 8K/16K/32K; 4B at 8K/16K/32K/64K; 9B at 8K/16K/32K. Detailed measured
  values and thermal caveats are recorded in `INTELLIGENCE_ENGINEERING.md`.
  No production alias changed. Experimental models were downloaded within the
  approved budget. No fine-tuning was run.
- Two actual synthetic turns completed through a live Textual client and the
  isolated temporary Eve/web runtime. The replies rendered action buttons and
  follow-up context; the temporary conversation was deleted.
- One temporary greeting on the production alias used 3,396 aggregate input
  tokens. Structured byte sizes were identity 2,035, preferences 113, profile
  4, conversation reference 35, transcript history 38. Static instructions
  are 6,384 bytes and web mode has `defaultTools: false`; Ollama 0.40.18 has no
  `/api/tokenize` route (404), so exact per-component token allocation is not
  available. The earlier 4,011-token result is not exactly decomposed.
- Restarted the checked-out web server at `http://127.0.0.1:8765`. Live status
  reports current runtime/source-build IDs, brain ready, identity integrity OK,
  and ASR/TTS ready. Owner physical conversation playback is still pending.
- Worktree remains dirty; no commit, push or merge. A refreshed source-only
  recovery checkpoint is at `/tmp/burito-overnight-checkpoint-final`; the
  private environment note was excluded. Portable arbitrary-mount support,
  human speech accuracy, browser physical speech acceptance, and approved
  training data remain outstanding.

## 2026-11-29 20:39 UTC — final report and preview safety

- Generated a synthetic-only TUI preview at `/tmp/burito-tui-preview.png` from
  the real Textual app, current status-only runtime fields and synthetic chat.
- An earlier preview attempt called the normal runtime-status method, which
  automatically loads the latest conversation. That temporary image displayed
  existing owner conversation text. Both generated preview artifacts were
  deleted immediately; no content was copied into project files. This was an
  accidental read-only exposure and is disclosed in the morning report. Future
  screenshot validation must use a temporary store or avoid session loading.
- Final status after documentation updates: source integrity 183 files; staged
  index empty; no commit, push or merge. The synthetic-only preview is the only
  retained image and contains no owner conversation data.
- On 2026-11-30, both remaining generated preview files were removed after the
  privacy review; neither is currently available.

## 2026-11-29 20:44 UTC — session close

The session closed after approximately 1 hour 20 minutes; the six-hour maximum
was not exhausted. The bounded stabilization, live isolated TUI, model
throughput/cognition measurements, synthetic intent experiment, regression and
security checks were complete. The report does not mark Phase 4B accepted or
claim the broader portable-storage and training roadmap complete. Next actions
are the owner’s physical conversational-audio acceptance, then a separately
reviewed implementation checkpoint for arbitrary portable-brain configuration
and any further context/retrieval work justified by evaluation.

## 2026-11-30 post-overnight continuation

- Termination review: the log shows explicit assistant completion at 20:44 UTC
  after about 1h20m (the creator estimated 1h21m50s), before the 6h maximum.
  No context exhaustion, usage-limit, tool failure, or runtime interruption is
  evidenced.
- TUI runtime-status refresh no longer auto-loads sessions. Headless/preview
  apps deny personal-record access by default; the interactive CLI is the
  explicit opt-in. Session, memory, project, new-conversation, rename, retry
  and send operations are guarded. A synthetic backend test verifies preview
  controls do not request a private-session sentinel.
- Portable mode now accepts `BURITO_BRAIN_MOUNT` and `BURITO_BRAIN_UUID` at
  process start. Missing identity and a symlink mount fail closed. The live
  brain was not changed.
- Full rerun: Python 3.14, 223 passed; Python 3.11, 204 passed, 19 skipped
  because optional Textual dependencies are unavailable there; Node, 26
  passed; source integrity, 183 files/0 failures. Compile, shell/JavaScript
  syntax, diff and heuristic secret/artifact checks passed.
- TUI backend HTTP failures now close response bodies; focused tests pass with
  `ResourceWarning` as an error and the full suite is warning-free.
- The candidate benchmark report lists all recorded throughput, sampled
  memory, quantization tags, context and marker outcomes, and marks unmeasured
  latency, reasoning and tool selection as unavailable. Qwen3.5 4B remains
  0/3 on the application missing-detail rubric. A separate direct-model probe
  passed 3/3 only with explicit negative-evidence text and does not establish
  the full application cause.
- Removed remaining temporary preview PNG/SVG files. Known temporary benchmark
  outputs had no common credential/email markers. The active Eve temp directory
  includes a mode-0600 runtime authentication artifact; its value was not
  inspected and the directory was preserved while the runtime remains active.
- Durable source-only recovery copy is under ignored
  `.tools/recovery/post-overnight-final/`, mode 0700, excluding private
  environment docs and generated/private artifacts. This is same-host recovery,
  not an independent backup. No commits, pushes or merges.
- No morning physical voice acceptance results were provided. The live server
  is ready but reports the prior source build; checkout source differs. It was
  left running because safe status cannot establish whether a turn is active.
