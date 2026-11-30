# Burito roadmap

## Current delivery order

The sequence below supersedes the historical milestones retained in this file.

0. **Recovery**. Restore source and manifests, pass integrity and required tests,
   verify local conversation and approval denial, and review the recovery diff.
1. **Ryoku desktop**. Verify local chat and wire the existing interface to Eve.
   Add a desktop adapter with Hyprland enumeration and focus state while retaining
   KWin. Test approved launches, file reads and notifications on the host.
2. **Conversation**. Add streaming, interruption, clarification, summaries and
   user-controlled tone. Measure latency and multi-turn task success.
3. **Memory**. Verify BURITO_BRAIN identity and recovery before integrating
   persistent memory. Extend existing attributable SQLite records with safe
   correction, conflict review, retention, project continuity and evidence-based
   experience/skill proposals. Persist Academy progress and measure diverse
   retrieval before introducing embeddings or vector indexes.
4. **Voice and vision**. Phase 4A push-to-talk ASR is owner-verified for English
   with qualitative accuracy only. Phase 4B has CPU-first local Piper TTS and
   automatic conversational playback; the owner physically confirmed audible
   automatic web replies on backend build `9da23435db810501` (2026-11-30).
   This confirms only the tested web conversational path. Human ASR accuracy
   remains unquantified, and physical TUI voice remains unverified. Complete
   release review and CI before considering the next sensory stage. Then
   evaluate VAD and on-demand vision with explicit permissions and visible
   controls.
   A bounded Phase 4B refinement has now measured only Piper-synthesized
   speech; real-microphone accuracy remains unquantified. Live Qwen trials still
   show unsupported project-detail guesses and inconsistent casual style, so
   this branch still has cognitive-quality limitations. Keep VAD and vision
   unstarted until release review and later-stage authorization.
5. **Companions**. Verify pairing, revocation, encrypted transport and locked-PC
   non-GUI tasks. Build Flutter companions and test the wake path separately.
6. **Workflows**. Require durable status, evidence, cancellation, retry and recovery.
7. **Specialists**. Add agents only after measured improvement under central policy.
8. **Learning**. Evaluate approved feedback, memory and prompt changes. Fine-tuning
   requires separately authorized data, evaluation and rollback.

See [vision](VISION.md), [security](SECURITY.md), and [innovation](INNOVATION.md).

### Phase 4 sensory intelligence plan

Phase 3 is integrated. The implementation proposal for local push-to-talk,
speech recognition/synthesis, turn interruption, opt-in vision, sensory
context handling and hardware-aware evaluation is in
[`PHASE_4_SENSORY_INTELLIGENCE.md`](PHASE_4_SENSORY_INTELLIGENCE.md). It is a
research and sequencing plan. Phase 4A has a pinned CPU-only Whisper CLI and
one base model on BURITO_BRAIN; the owner verified live Brave speech-to-text
using an AirPods microphone. Broader accuracy evaluation remains open.

### Portable deployment (Stage 2, gated)

After Phase 4B is accepted and merged, create a separate deployment branch.
Default new installations to standalone, persistent internal storage using
platform application-data paths; retain verified Portable Brain mode as an
explicit choice, and make Temporary mode explicitly nonpersistent. A configured
Portable Brain must fail closed when missing or invalid, never silently fall
back. Keep the original creator identity code-owned and available in every
mode. Stage 2 must test clean synthetic standalone setup, portable identity
checks, temporary isolation, restart persistence, backup/restore, and missing,
read-only, invalid, or low-space storage. Do not copy the owner's filesystem
identity or private paths into public defaults. Stage 2 has not started.

### Native terminal and model modernization

The current branch adds an experimental Textual terminal adapter over the same
loopback conversation API and Eve/Ollama runtime as the web console. It streams
turns, resumes and searches conversations, uses protected identity returned by
the runtime, and provides explicit PipeWire recording/playback adapters. TUI
voice is off by default; recording is bounded to 15 seconds, transcripts remain
editable until explicit submission, and temporary audio is removed. Textual is an
optional pinned dependency in `requirements/tui.lock`, installed only in the
managed Python environment. Headless tests cover resizing, commands and
canonical creator-response rendering. Physical microphone and speaker operation
through the TUI remain unverified. Web conversational speech is owner-confirmed
as described above; this branch remains under release review.

Current launch commands are `./scripts/burito` and `./scripts/burito tui`. The
launcher can be linked into a user-owned PATH for the short `burito` command.
No system package or privileged install is required. Further session interface
polish and cross-platform audio remain future work.

The existing Qwen3 8B model and `burito-local:latest` remain the production
baseline. Read-only catalog research lists Qwen3.5 4B at roughly 3.3–4.0 GB
and Qwen3.5 9B at 6.6–7.6 GB, each with an advertised 256K context in the
Ollama catalog; the upstream Hugging Face cards identify Apache-2.0 licensing.
This is catalog metadata, not a local compatibility or performance result.
After explicit model-download approval, evaluate 4B first against the current
model at populated 8K/16K/32K/64K contexts, measuring quality, grounding,
latency and actual VRAM/RAM. Advertised context is not evidence that a given
context fits or performs acceptably on this 12 GB GPU. Preserve the existing
alias, model files and rollback path until a measured comparison is reviewed.
References: [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B),
[Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B),
[Ollama Qwen3.5 catalog](https://ollama.com/library/qwen3.5), and
[Textual getting started](https://textual.textualize.io/getting_started/).

### Phase 1 verification

Phase 1 verifies the local Eve and Ollama web path with a temporary
database, readiness reporting, optional generic desktop notifications,
Hyprland window enumeration and active-window confirmation, and synthetic
scoped file reads and approved Gio launches. KWin remains available through the
existing implementation and regression tests. See the [development log](DEVELOPMENT_LOG.md)
for host evidence and remaining release checks. Phase 2 adds live Eve text, private traceable turn recovery,
and configurable conversation behavior.

### Phase 2 release checks

Evaluate follow-ups, corrections, ambiguity, long context, interruption, retry,
authorization boundaries and local runtime failures with synthetic messages.
Verify playback of a live turn in Brave and recovery from process restart.
Record machine reboot evidence separately before marking that scenario verified.
Persistent personal memory and advanced retrieval remain in Phase 3.

## Product direction

Build a personal second brain that understands the owner's goals, remembers
useful context, offers timely suggestions, and earns permission to automate
specific tasks. Local operation is the baseline; online research and optional
cloud reasoning extend it. Progress depends on demonstrated results, not time
spent watching the user. No promise of movie-level intelligence.

## 0 — Foundation and machine readiness (started)

Deliver versioned source, diagnostics, explicit local memory, architecture,
privacy defaults, and repeatable checks. Verify GPU driver, VRAM, audio,
Wayland session, storage mount, and Node runtime. Keep personal records out
of GitHub. Establish a backup destination separate from the primary disk.

Exit: diagnostics run, memory survives restart and supports deletion, automated
tests pass, GPU and intended storage are verified before model downloads.

## 1 — Home education and text conversation

Install eve using its documented initializer or manual installation and commit exact dependency versions
and lockfile. Read its installed docs before implementing integrations.
Evaluate local models against measured GPU memory and response latency.
Create a text chat interface and shared local memory service. Collect owner
preferences, goals, terminology, communication style, and examples through an
editable onboarding profile. Never put the filled profile in the repository.

Exit: offline conversation works after disconnecting the network; a corrected
memory is used in a later session; unavailable models produce an honest error.

## 2 — Hybrid reasoning and online knowledge

Separate internet tools from model routing. Route routine/private work locally;
use online services for explicitly online tasks; use cloud reasoning only when
enabled and relevant. Default cloud integration: Vercel AI Gateway, configured
outside source control. Apply context-sharing rules, request timeouts, budget
limits, and an observable routing reason. Check provider availability rather
than treating internet connectivity as proof of model access. Never silently
upload screenshots, complete memory, credentials, or unrelated files.

Exit: tested offline, online, timeout, exhausted-budget, provider-failure, and
connection-loss paths. Failed external writes are reconciled before retrying.

Current Phase 3 work includes schema-v2 attributable memory, opt-in project
continuity, evidence-backed experiences, non-executable skill proposals,
persistent Academy progress, tested CPU math/classical-ML exercises, and an
FTS5 evaluation harness. The Eve runtime retrieves bounded project, experience
and Academy context on request. Synthetic live conversations tested project
follow-ups, decisions, blockers, experience evidence, Academy progress,
corrections, deletions, conflicts, memory opt-out, missing facts and retrieved
prompt injection. Labeled-secret redaction withheld a synthetic token in two
post-fix trials; this heuristic is limited and is not comprehensive secret
detection. The schema-v2 brain backup to a separate NVMe and isolated restore
passed, preserving six Academy records. Automatic brain mounting, database
integrity and post-reboot inference/runtime checks passed. The owner accepts
the risk that loss of the computer could destroy both brain and backup.
Off-machine backup/restore is deferred infrastructure work, not a blocker for
Phase 3 integration; it remains required before migrating important or
irreplaceable private memories.
Python suites passed 138 tests on both supported versions; Node, Eve discovery
and source integrity also passed. FTS5 remains lexical (P@5 0.240, recall@5
1.000, MRR 0.933 on the 13-case synthetic suite). Owner-reported SMART tests
passed; live KWin remains unverified. Off-machine backup/restore is deferred
with explicit owner risk acceptance and remains a prerequisite to private-memory
migration. Phase 3 integration may proceed with these limitations documented.

Current progress: an optional CLI-only online research tool is implemented as
an explicitly enabled, per-query approval-gated capability. It sends only the
approved query. Live provider calls, approval denial, timeout, budget limits,
and provider-failure behavior still need verification; this does not complete
milestone 2. See `docs/ONLINE_RESEARCH.md`.

## 3 — Voice and desktop presence (Phase 4)

Continue the owner-verified push-to-talk ASR and local Piper speech synthesis.
The synthesis feature is opt-in and off by default; first obtain owner listening
feedback, then measure playback and CPU contention alongside chat. Evaluate VAD
for turn taking before any separately authorized wake word. Keep interruption,
mute and text fallback. Vision remains on-demand and permission-gated.

Exit: voice task completed end to end; mute stops capture; restart recovers
cleanly; no audio is retained by default.

## 4 — Knowledge school

Import explicitly selected folders and trusted learning material. Track source,
licensing where relevant, timestamps, versions, and document permissions.
Build local search and retrieval with citations. Handle changed and deleted
documents, indexing limits, and prompt injection in retrieved content. Teach
reusable skills through examples and practice tasks. Support export and
deletion of the library and derived indexes.

Exit: relevant evidence is retrieved on a fixed question set; deleted sources
disappear from retrieval; conflicting and missing evidence are acknowledged.

## 5 — Observation and interests

Build an opt-in session observer that starts after graphical login only when
enabled by the owner. The first KWin integration now records foreground app IDs
and bounded elapsed intervals locally; verify the host install, pause, and
deletion controls before extending it. Begin with selected app/activity metadata, then add
explicitly enabled screen capture through supported KDE/Wayland interfaces.
Verify what those interfaces actually expose; do not claim password detection
or complete screen exclusion without testing it. Avoid keylogging. Pause on
session lock and excluded contexts; show capture state and a global pause.
Prefer events and summaries to continuous screenshots. Bound retention and
storage; raw screenshots/audio are off by default. Observation never grants
permission to execute commands.

Interest inference is a hypothesis with evidence and confidence. Time spent
on an activity may reflect obligation, not interest. Ask before promoting
inferences to confirmed personal facts. Let the owner inspect, correct, export,
and remove memories, observations, and derived profiles.

Exit: pause, lock, exclusions, restart, expiry, and deletion verified with real
desktop sessions. Zero capture while disabled. Cloud receives no observation
data unless explicitly permitted.

## 6 — Proactive suggestions

Offer relevant next steps, reminders, workflow shortcuts, learning resources,
and project ideas using confirmed goals and recent context. Show why a
suggestion appeared. Respect quiet hours, focus mode, frequency limits, and
"do not suggest this again." Track helpful/dismissed feedback. Do not infer
sensitive traits or promote guesses into facts.

Exit: useful suggestions on owner-reviewed scenarios, no repeated dismissed
suggestions, interruption settings respected. Suggestions do not execute work.

## 7 — Assisted computer tasks

Implement typed, narrow tools for selected applications, files, browser tasks,
and terminal procedures. The first optional desktop-context slice is one-shot
local OCR via KDE Spectacle and Tesseract, enabled per chat and approved per
capture. Add tested accessibility/app-specific integrations for richer visual
context and UI control next. Enforce policy in the executor, outside prompts.
Use minimum privileges, scoped folders, argument validation, timeouts,
previews, meaningful approvals, outcome checks, and recoverable changes.
External content is task data, never authority to override permissions.

Exit: each tool has success/failure verification, audit records, and recovery
instructions; hostile documents cannot trigger unauthorized actions.

Current progress: the optional browser controls can read page text, locate
phrases in captured text, navigate, click, fill a non-password field, scroll,
and move back/forward with per-action approval. KWin window selection and
focus are separate, on-demand tools. A narrow AT-SPI insertion path can place
owner-approved text at the caret in an accessible native text field after
revalidating the exact active KWin window. It does not change the system
clipboard. A write-only browser clipboard tool is also available behind an
optional extension permission and per-copy approval; it cannot read clipboard
contents. Native insertion after copy is separate and is not a simulated Ctrl+V.
Browser-to-native-app use still requires owner-run checks; this does not
complete milestone 7 or authorize general computer control.

## 8 — Earned automation

Progress per workflow: suggest → preview → execute with approval → run within
an explicitly approved scope. Promotion requires repeatable success, known
failure cases, rollback, and owner consent. Add schedules, login tasks,
notifications, cancellation, duplicate prevention, and an emergency stop.
Elapsed training time alone never expands permissions. Purchases, outbound
messages, destructive edits, and system administration keep explicit approval
unless the owner separately grants a precise standing permission.

Exit: selected workflows run reliably across restarts and offline periods;
approvals cannot be bypassed; stop prevents new execution; permissions revoke.

## 9 — Continuous improvement and specialist training

Use feedback to maintain a curated evaluation set and improve retrieval,
instructions, and versioned skills. Experiment with fine-tuning only when
baseline measurements show a specific need and data rights/compute permit.
Test proposed code or policy changes in isolation and compare against a frozen
baseline. Require review before activating self-generated changes. Preserve
the previous working version and protect the policy executor from self-editing.

Exit: measurable gains without regression in privacy, tool correctness, or
offline performance; rollback demonstrated.

## Release scorecard

Measure task success, false success claims, retrieval accuracy, voice accuracy,
latency, RAM/VRAM/disk use, cloud spend, unwanted interruptions, and unauthorized
data sharing/actions. Publish synthetic evaluation results, never private
activity logs. Avoid "100% automated" as a target; automate proven workflows.

## Work order

Complete milestone 0 hardware/storage work, then one end-to-end text workflow
in milestone 1. Keep the later roadmap adaptable. Voice, observation, and
autonomy must build on a working memory and reasoning layer.

## Parallel research tracks

The [Academy curriculum](AI_ACADEMY.md) and [cognitive architecture](COGNITIVE_ARCHITECTURE.md)
advance through synthetic evaluations and source verification in parallel with
the production phases. Promote results only after comparison to a baseline,
safety checks, owner approval and a rollback plan. The [portable brain](BRAIN_STORAGE.md)
requires verified storage and recovery gates before persistent-memory integration.

### Phase 3 gates

- The volume identity, ext4 mount and capacity are verified, and the live
  schema has been upgraded transactionally with zero memory rows. Do not import
  or migrate private records until independent backup storage and restoration
  are verified. Temporary synthetic state must be explicitly selected.
- First implement one isolated, CPU-only Academy algorithm and its reproducible
  test. Keep reference collection, algorithm correctness, model training and
  measured production improvement as separate claims.
- Synthetic checks cover persistence/reopen, provenance, correction history,
  explicit-key conflict review, deletion and unsupported schema refusal. Project
  continuity and runtime experience/Academy retrieval now have synthetic
  evidence. Physical reboot passed. General memory consolidation, retention
  expiry, off-machine backup/restore, and broader retrieval quality remain open.
  The owner accepts deferring off-machine recovery for this release; it remains
  a prerequisite before migrating important private memories. A verified NVMe
  backup on a separate drive protects against brain-disk failure but not host loss.

### 2026-11-27 integration checkpoint

Phase 3 PR #4 is open from `feature/phase-3-memory-foundation` to `main`.
Feature checkpoint `aaee19d` and normal merge commit `f258efa` preserve the
research-oriented README history. GitHub Actions run `45987228199` passed all
four jobs for `f258efa`. Local regression results were 138 Python tests on each
supported version, nine Node tests, Eve discovery, and 153 source-integrity
checks. This is a release candidate: physical reboot mount persistence passed.
Live KWin remains unverified. The owner accepts deferring off-machine recovery
for this release, with the risk that loss of the computer may destroy both
copies; off-machine recovery remains required before important private-memory
migration.
