# Development log

## Phase 0 repository recovery

Recovered 39 text files from their current blobs, including the browser
extension and pinned runtime manifests. Added a source integrity gate and
updated the Eve tests for turn-time tool registration. See the
[recovery report](RECOVERY_REPORT.md) for provenance and verification.

The isolated recovery worktree passed the source gate, both Python versions,
locked npm installation and six Node tests. A real local Eve/Ollama exchange
and synthetic launch denial passed. The GitHub workflow awaits publication
approval. The external drive, browser messaging and compositor integration
remain separate host checks.

## Phase 1 Ryoku integration

Started `feature/phase-1-ryoku` from GitHub main `cd61b76`. Local main
fast-forwarded to the same commit. Preserved the prior three setup artifacts
in the ignored `.tools/pre-phase1-setup` directory. The two colliding scripts
matched the tracked recovery versions.

- Used the installed Qwen3 8B alias to complete a real Eve turn from the web
  endpoint. Ollama reported full GPU placement at 8,192 tokens, with 6,916 MiB
  total GPU memory observed after the reply on the RTX 5070.
- In an isolated headless Brave profile, opened the existing interface,
  verified readiness enabled the composer, submitted a message, and observed
  the rendered reply `ready`. Browser status distinguished an unavailable
  dependency from an available model and runtime in the automated checks.
- Verified the desktop notification service accepted one generic successful
  chat notification. The notification contains no message or reply text.
- Verified the actual Hyprland 0.57.2 IPC snapshot and confirmed focus on the
  already-active window. The live IPC returns stable IDs as strings.
  Existing KWin tests and an adapter fixture cover its fallback.
- Read a scoped synthetic file through the host dispatcher. Rejected an
  unapproved launch, then used the approved dispatcher path to launch a
  temporary desktop entry through real Gio and verified its marker.
- Python loopback tests cover the web status and chat paths, external Host and
  Origin rejection, body limits and notification results. Existing tests
  preserve the KWin and action approval contracts.

Private memory was excluded from these checks. The external brain drive was
absent, so normal private-data startup remains unverified. Live KWin behavior
was unavailable on this Hyprland session. Phase 2 implementation has yet to start.

## Phase 2 natural conversation

Implemented actual Eve text deltas, runtime cancellation, HTTP
loopback APIs, and a private SQLite conversation store. A stored request UUID
prevents duplicate submissions. Retry preserves the original user message.
Conversation history supports titles, search, rename, deletion and restart
recovery. The web UI renders safe Markdown and fenced code, exposes copy controls,
and lets the owner set communication preferences.

The synthetic benchmark used Ollama 0.40.18 and Qwen3 8B at 8,192 context tokens.
The Phase 1 baseline displayed the complete reply at a median 3,468 ms.
Phase 2 displayed its first text at a median 116 ms and completed at a median
688 ms across three matching prompts. Median model rate was 93.2 output tokens/s.
Phase 2 also uses a shorter web prompt, no extended reasoning, and a 2,048-token
output cap, so the difference includes model configuration and transport changes.

The local evaluation passed follow-up reference resolution, name correction,
ambiguity handling, deterministic refusal of an unsupported desktop request,
duplicate prevention, cancellation, retry, client disconnection, application
restart, interrupted-turn recovery, 61 seeded long-history exchanges, Eve and
Ollama failure reporting, and runtime recovery. In Brave, a live partial reply
appeared before completion. Stop and retry preserved one user message and
the completed reply survived a browser reload. A separate real Ollama run streamed
successfully inside a network namespace with loopback as its only interface and
no default route. All 65 tests passed on each supported Python version, plus
eight Node tests, Eve discovery and source integrity.

The physical PC was not rebooted for QA. Web process restart and SQLite reopen
were exercised using a synthetic persistent database. The external brain drive
and live KWin session remained unavailable. The transcript context currently
uses attributed excerpts, and optional conversation branching is deferred.
No Phase 3 memory work was started.

### Master directive and review follow-up

Verified that local and GitHub main still point to `ac52f91`. Continued the
existing Phase 2 worktree, which already contained the uncommitted streaming
and conversation implementation. Recorded the long-term vision, cognitive
capability map, Academy plan and stable-identity storage design in four linked
documents instead of starting new production systems.

Addressed four review findings. The web runtime uses separate per-launch
loopback ports and checks its own Eve process. The transcript store releases
abandoned requests when SQLite becomes available after a failure. The browser
reconciles interrupted request IDs with saved history. Older context excerpts
now include the matched text. Persistent web startup validates the configured
brain filesystem UUID and type before opening its existing data directory.

The revised tree passed 69 Python tests on each of 3.11 and 3.14, eight Node
tests, Eve discovery and source integrity. A live synthetic reply succeeded
while listeners occupied both former fixed ports, without connecting to
either. The browser reconciliation check covered a failed history read followed
by recovery. The live 16-scenario evaluator and the isolated Brave streaming,
Stop, Retry and reload checks passed. For three matched prompts, median Phase 1
complete reply arrival was 3,683 ms; Phase 2 showed first text at 113 ms and
completed at 704 ms, with median model throughput 93.0 tokens/s. Prompt and
reasoning settings differ across phases, so this measures end-to-end behavior.
Physical reboot, private brain use and live KWin remain unverified.

### Phase 2 integration

Committed locally as `4b54fcd`, published as GitHub commit
`484c58d8f46f9e2491e398a5edba08062149fb9c` with an identical tree, and merged
through [PR #3](https://github.com/Bishrav/Burito/pull/3) at `6e26054`. GitHub
Actions run `45784416473` completed successfully: source integrity, runtime
discovery/tests, and Python 3.11/3.14 jobs all passed. Local loopback-enabled
verification passed 69 Python tests per interpreter, eight Node tests, Eve
discovery and the 133-file integrity check. A credential-pattern scan found no
issues across the 32 changed paths. The review also verified the four runtime,
request recovery, browser reconciliation and context-retrieval fixes described
above. Physical reboot was not run; brain-drive startup and live KWin remain
unverified. Benchmark comparisons are end-to-end and use different prompt and
reasoning settings, so they do not isolate a model-speed improvement.

## Phase 3 foundation (feature branch)

After PR #3 merged, created `feature/phase-3-memory-foundation` from the
integrated main. Read-only inspection on 2026-11-26 found a transient Transcend
block device reporting 0 bytes with no partition or filesystem metadata; it
disappeared before `smartctl --scan-open`. The verified brain mount is absent. Existing
data, exact drive identity, capacity, health and performance cannot be checked.
No private database or disk content was read or changed. Brain integration,
private-memory migration, backups and persistent-memory schema changes remain
blocked until the stable volume is verified.

Started the Academy track with a standard-library one-variable least-squares
baseline and synthetic held-out tests for fit, metrics, degenerate inputs and
constant-target R². No education materials or datasets were downloaded. This
demonstrates only algorithm implementation and test correctness; it is not model
training, mastery or a production capability improvement. See [AI Academy](AI_ACADEMY.md)
and [brain storage](BRAIN_STORAGE.md).

### Read-only brain recheck and memory retrieval slice

The current recheck identified Transcend StoreJet 25H3 (USB ID `8564:7000`) on
a 480 Mbps USB 2.0 path. `lsblk` exposed a device-reported serial, omitted from
the tracked log because it identifies the physical drive; SMART did not confirm
it. `lsblk` reported 0 bytes/no partitions; kernel logs showed USB disconnect,
failed capacity reads and a not-ready device. The device was absent during
`blkid` inspection. The verified brain mount and the conventional
local data directory were absent. A read-only SMART query could not proceed
because sudo requires a password. No drive writes, mounts, database reads or
system changes occurred.

Changed the default private data directory to the expected brain path and
centralized its UUID/filesystem check before any SQLite directory creation.
The doctor output no longer substitutes internal-disk free space for brain
capacity. Added query-focused memory retrieval using the existing records and a
temporary in-memory FTS5 index. Query-selected context retains the stored source;
the existing explicit opt-in for personal memory remains required. Correction
and deletion are reflected by rebuilding the volatile index. No persistent
schema or private DB changed.

On 1,010 synthetic records, a fixed project/storage query returned five relevant
records in the top five. Across 25 warm searches, median latency was 1.190 ms
and p95 was 1.942 ms on Python 3.14; this does not measure HDD performance.
These results do not justify embeddings yet. The isolated linear-regression
Academy slice remains synthetic and CPU-only.

The durable-memory opener now validates the configured brain identity, requires
an existing owned data directory, opens SQLite through a pinned Linux directory
descriptor and closes that descriptor with the connection. Tests verify that
an identity change during open creates no database and that an open database
does not fall through to an unmounted placeholder. This has only been tested
with synthetic filesystems; the Transcend drive is still unreadable and has not
been mounted or written.

The full current tree passed 83 Python tests each on Python 3.11 and 3.14,
including loopback HTTP and native systemd checks when run outside the sandbox.
Node reported four test files, Eve discovery passed, source integrity checked
136 files with zero failures, `git diff --check` passed, and the credential-
pattern scan found no matches. This environment snapshot showed the brain as
unavailable and NVIDIA device nodes hidden; it was an execution-context
limitation, not a fresh host check. See the 2026-11-26 update below.

### 2026-11-26 host activation and Phase 3 verification

The owner-reported USB 3.0 reconnection is reflected in the current host check.
`findmnt` verified UUID `<configured filesystem UUID>`, ext4, and
read/write at the verified brain mount; `lsblk` identified the WDC WD40NPJZ-00CCDT0
in the Transcend StoreJet enclosure. `df` reported 3.6 TiB available, and
`burito doctor` reported `brain_status: ready`. The existing fstab entry was
not changed. A unique 163,840-byte synthetic write/read/fsync/SHA-256 test
passed. The existing `memory/` and `manifest/` directories were reused.
The owner reports a prior 4 GiB sustained read test completed without I/O
errors at about 117 MB/s; it was not repeated during this implementation pass.

A version-1 manifest and SQLite schema-version-1 database were created on the
verified volume. In an isolated synthetic lifecycle, a fresh process retrieved
the sourced record, correction retained the record, deletion removed it from
retrieval, and SQLite integrity and temporary backup/restore passed. The
synthetic row was deleted; a later read-only check found zero memory rows and
`integrity_check` returned `ok`. No private memory was migrated or inspected.
An independent backup target and restore test remain unestablished. The mount
root is mode 700; `memory/` and `manifest/` directories are burito-owned mode
755 beneath that protected root, while the database and manifest files are
mode 600.

Host `nvidia-smi` reported RTX 5070, driver 620.70.06 and 12,227 MiB. A short
request to the installed `burito-local:latest` returned `READY`; `ollama ps`
then showed Qwen3 8B, 100% GPU, 8,192 context and 6.3 GB model memory. No model,
driver, Ollama server or system configuration was installed or changed.
Current sampled GPU use after inference was 4% with 7,044 MiB allocated; this
includes desktop/background use and is not an isolated inference benchmark.

The Python suite now has 87 tests and passed on Python 3.11 and 3.14 with host
loopback and systemd checks enabled. Node investigation found that Node 26's
default test isolation reported the four test files but did not execute their
eight declared cases. The package test command now disables per-file
isolation; all eight cases pass in the shared runner. Node documents this mode
for the supported v24 line ([official CLI reference](https://nodejs.org/download/release/v24.20.0/docs/api/cli.html#--test-isolationmode)). This preserves the Phase
2 test cases and fixes the misleading four-file result. The disk-full case is
also rejected before database creation. Eve discovery, source integrity (137
files), shell syntax, diff whitespace and credential-pattern checks pass. The
earlier retrieval measurement remains a small synthetic fixed-query
baseline (1,010 records, top-five recall 5/5, warm median 1.190 ms, p95
1.942 ms), not broad retrieval validation or an HDD benchmark.

SMART health and the owner-reported extended self-test remain owner-reported;
noninteractive smartctl access was denied and no test was started here. Actual
reboot persistence, independent backup/restore, live KWin and private-memory
migration remain unverified. Earlier USB 2.0 CRC errors are present in the
kernel history; no later read/CRC error was observed after reconnecting at
SuperSpeed, which does not prove long-term reliability.

### 2026-11-26 schema-v2 cognitive memory slice

Fetched `origin/main` at `59cc670` without moving or rebasing the dirty branch.
Integrated its research-oriented README presentation and architecture/research
content, carrying forward the branch's verified `burito-local:latest` alias
and the verified brain mount path. The fetched commit changes only README;
the feature branch remains one commit behind until its eventual clean
integration step.

Added a transactional schema-v1-to-v2 migration. Existing memory rows receive
neutral defaults (`semantic`, `owner_statement`, unknown confidence) and retain
their original content/source/timestamp. The manifest records schema migration
history; interrupted manifest update is recoverable because the next open
reconciles its schema version with SQLite. New metadata supports category,
confidence, verification label, owner-defined claim key, retention label,
updated timestamp and active/superseded state. Corrections save a private
revision snapshot; deletion cascades to revision/conflict history. Exact
normalized duplicate lookup does not merge records. Contradiction candidates
are produced only when the owner supplies the same claim key, avoiding an
unsupported general-language contradiction detector. Owner CLI commands show
history and conflicts and support review, dismissal and supersession. Context
includes provenance and unresolved-conflict indicators only when personal
memory is explicitly enabled.

Synthetic migration tests preserve legacy rows, reject unsupported versions,
verify manifest migration metadata, and exercise correction, conflict review,
supersession, search exclusion and deletion. With preflight confirming the
physical database contained zero memory rows and no other app tables, the live
brain was migrated to schema 2. Read-only verification found manifest/SQLite
schema 2, migration 1-to-2, zero memory rows and `integrity_check=ok`; `burito
doctor` still reports the brain ready. This changes schema only and is not a
private memory migration.

Final code review found and fixed a storage-boundary case where a configured
brain data path containing `..` could escape the mount. A regression test now
confirms the database is not created outside the brain.

The fetched README presentation and research content are integrated, with the
branch's verified model alias and brain path retained. Its content diff has
been reviewed; the feature branch remains one commit behind `origin/main` for
clean integration after this dirty work is reviewed. The expanded regression
suite passes 96 Python tests on Python 3.11 and 96 on Python 3.14 with no skips,
eight Node cases, Eve discovery, and 137 source integrity checks. These Python
runs used the host environment so loopback and systemd checks were exercised.
Final secret scan and full diff review are recorded with this batch's report.

### 2026-11-26 continuous Phase 3 implementation

Verified the exact worktree `<local application path>`,
branch `feature/phase-3-memory-foundation`, HEAD `6e26054` and one-commit
distance from `origin/main`. No staged changes were present. Preserved the
existing dirty work.

Resolved the Eve discovery artifact race: the discovery helper now validates
fresh CLI JSON, writes a unique mode-600 temporary file and atomically renames
it. The Node discovery test runs Eve directly rather than reading an artifact
that another test process may be truncating. Two concurrent discovery commands
and all eight Node cases passed together.

Added an owner-maintained project record format on the existing SQLite memory
store. It tracks objective, milestone, tasks, dependencies, decisions, blockers,
next actions, provenance and evidence. Project context remains opt-in and
bounded. A task cannot be marked complete until dependencies are complete and
evidence is explicitly marked direct observation or independently verified.
A synthetic project was created and updated by separate CLI processes; a later
process retrieved its milestone, pending task and next action through the
conversation context builder.

Added structured experience records. A task attempt remains distinct from a
successful outcome; success requires observed results, evidence and a direct or
independent verification label. Explicit skill proposals require verified
successful experiences and include inputs, prerequisites, tools, permissions,
procedure, expected result, verification, failures, recovery, version and
provenance. They remain non-executable before and after owner review.

Added persistent Academy topic progress with source references and event
history. States separate planned/source-verified/registered/retrieved topics,
passed exercises, implementations, reproduced experiments, benchmarks and
production approvals. Higher stages require evidence. The versioned starter
curriculum links verified MIT OCW and Stanford course pages; no course files
were downloaded or imported.

Added tested CPU implementations for vector/matrix operations, descriptive and
conditional probability, Bayes, numerical derivatives, generic gradient
descent, gradient-descent linear regression, regularized binary logistic
regression, k-NN, CART-style decision trees, k-means, binary/multiclass metrics
and deterministic train/test and train/validation/test splits. No dependencies or production model
weights were changed.

The new 1,009-record FTS5 evaluation covers eight query/lifecycle cases. It
reported precision@5 0.233, recall@5 1.000, MRR 1.000, median warm latency
1.130 ms and p95 2.102 ms over 40 searches in a temporary directory. The
single-query historical baseline is not directly comparable. A held-out
synthetic intent experiment compared deterministic rules and one-vs-rest
logistic regression: both scored 90% accuracy; candidate macro F1 was 0.889
versus 0.899. The candidate is not deployed.

Final verification after this batch: 125 Python tests passed on Python 3.11
and 125 on Python 3.14; all eight Node test cases and Eve discovery passed;
153 source files passed encoding/integrity checks; shell syntax and
`git diff --check` passed. A credential-pattern scan over 32 tracked changes
and 20 untracked source/doc files found no matches. The scan is heuristic, not a
secret detector.

The host mount was rechecked with `findmnt`: expected ext4 UUID mounted `rw` at
the verified brain mount; `burito doctor` reported 3,665.4 GiB free and brain ready.
A synthetic project and Academy record were written on this volume, updated,
read from a fresh Python process, deleted by their exact IDs, and followed by
`PRAGMA integrity_check=ok`. The check did not inspect existing memory content;
the synthetic records were removed. Afterward, six non-personal Academy topic
records were persisted with repository test evidence and read from a fresh
process. They record implementation, not mastery or neural training. NVIDIA
620.70.06 and RTX 5070 were visible.
Ollama 0.40.18 and both local model aliases were present, but no model was
loaded during the final check; the earlier full-GPU inference result remains
the prior verified baseline, not a rerun in this batch.

The latest FTS5 suite reports P@5 0.233, recall@5 1.000, MRR 1.000, median
warm latency 1.130 ms and p95 2.102 ms (1,009 synthetic rows, eight cases,
five repetitions each). Low P@5 reflects returning up to five rows while most
queries have one relevant item. This does not establish semantic retrieval or
performance on the HDD. In the held-out synthetic intent experiment, both
rules and logistic regression scored 90% accuracy; candidate macro F1 was
0.889 vs 0.899 for rules. CPU training took about 1.63 s and peak process RSS
was about 12.1 MiB. The candidate remains isolated and is not deployed.

Ponytail review fixed a dependency-state edge case: a prerequisite task cannot
be reopened while a dependent task remains complete. Malformed project records
are ignored safely; category-filtered memory listing avoids loading unrelated
records; invalid Academy URLs are rejected. A test expectation initially
mislabeled a default-semantic fixture and was corrected. The final 125/125
suites passed.

The feature worktree is still dirty and one commit behind `origin/main`; no
commit, push, merge, physical reboot, independent backup test, SMART query or
private-memory migration was performed. Phase 3 remains in progress.

### 2026-11-26–27 conversational cognition integration review

Connected opt-in project, experience and Academy retrieval to the existing Eve
conversation path. The `open-ui.sh` desktop launcher enables those three
non-personal scopes. Personal facts remain off; context output is bounded and
the runtime instructions treat retrieved records as untrusted evidence, not
instructions or permissions. Fixed the permanent web startup path to reuse the
canonical `BRAIN_DATA` directory (the verified brain mount) instead of a
nonexistent sibling `data` directory. No additional service or dependency was
introduced.

An actual local web/Eve/Ollama run used `burito-local:latest` (Qwen3 8B,
8192-token context), synthetic project/experience records and the existing
Academy progress. Project continuity, experience evidence, Academy progress
and personal-memory opt-out all completed; the private synthetic marker was
not returned. A same-conversation follow-up, “And what is blocking it?”,
returned the saved synthetic blocker on one run (1.406 s total, 97.9 generated
tokens/s). On an earlier run, the turn completed but failed the expected-term
check; that response was not retained, so it is unclear whether it omitted the
record or paraphrased it. This exposes model/evaluation variability; the
follow-up is not yet a repeatably passed acceptance case. Other response times varied
between runs, so individual latency samples are not a stable benchmark. Each
run removed its three synthetic brain records and temporary transcript.

The expanded synthetic FTS5 evaluation has 13 cases and 1,011 temporary rows.
The latest run measured precision@5 0.240, recall@5 1.000, MRR 0.933, median
1.157 ms and p95 1.204 ms across 60 searches. It is not directly comparable to the prior
eight-case v1 score because the queries, normalization and selection changed.
One relevant result did not rank first. No score threshold or embedding layer
was added; the current data is insufficient to calibrate a relevance cutoff.

The isolated synthetic intent experiment remains out of production: rules
scored 90% accuracy and 0.899 macro-F1; logistic regression scored 90% and
0.889 macro-F1. Its tiny phrase-template dataset does not justify deploying a
learned model. A future experiment needs broader, independently authored
phrasing and more intent classes before comparing representations or model
selection.

Security review found that the backup API's lexical path check could be
bypassed with a symlinked parent pointing into the brain. The check now
resolves the existing parent and rejects brain descendants or the same
filesystem before creating a file. A synthetic regression test verifies the
symlink case. This does not prove that a different mounted filesystem is a
different physical device; the owner must still verify backup media identity.

The same review caught inverted project relevance sorting: a one-word match
could precede a three-word match. The ordering was corrected and a synthetic
test now verifies the stronger match is selected first.

After that fix, the actual local web/Eve/Ollama flow was repeated. Project
continuity, its pronoun follow-up (which quoted the exact saved blocker),
experience evidence, Academy context and personal-memory opt-out all passed
their checks. The five total response times were 4.498 s, 1.020 s, 1.348 s,
2.166 s and 1.072 s; corresponding first-text times were 3.237 s, 0.230 s,
0.198 s, 0.260 s and 0.207 s. The follow-up generated 79.9 tokens/s. These are
single-run local samples, not a stable latency benchmark. All three synthetic
brain records and the temporary transcript were removed.

Final host checks for this batch: 133 Python tests per supported interpreter
(3.11 and 3.14), nine Node tests, Eve discovery including two concurrent
discovery invocations, 153 source-integrity checks, shell syntax and diff
whitespace checks passed. The discovery helper validates CLI JSON, writes a
unique mode-600 temporary file and atomically renames it. The checked
`.eve-info.json` parsed as JSON and had mode 600. Read-only brain verification
found the expected ext4 UUID mounted read/write with about 3.6 TiB free,
`integrity_check=ok`, six Academy progress records and no remaining synthetic
marker records. Fresh inference succeeded; `ollama ps` reported
`burito-local:latest`, Qwen3 8B, 100% GPU allocation and 8192 context on the
RTX 5070. These are point-in-time host observations, not physical reboot or
long-term drive guarantees.

No second physical backup device was present, so independent backup/restore
remains blocked. The owner reports that SMART short and extended self-tests
passed. This session could not verify their logs: `lsblk` showed the WDC drive,
but drive device nodes were absent in the command namespace and `smartctl`
returned “No such device.” The latest brain mount observation was read-only;
no remount or write was attempted. Physical reboot, live KWin and private-memory
migration remain unverified. No private memories were read, migrated or altered.

#### Checkpoint — next session

1. Recheck branch and worktree after this feature-branch push; do not rebase or
   merge main.
2. Verify the brain is mounted by UUID and currently `rw` before any durable
   write. If still read-only, stop brain writes and diagnose without remounting
   or repairing the filesystem.
3. With the device node available, read `smartctl -x` and the self-test log;
   confirm the owner-reported short and extended results.
4. Attach and identify a separate physical backup target. Run a synthetic
   consistent backup, restore it to scratch, and verify SQLite integrity before
   proposing any private-memory migration.
5. Coordinate any physical reboot with the owner; after boot, verify UUID,
   filesystem, mount options and `burito doctor` readiness.
6. Repeat the conversational reference-follow-up evaluation with saved replies
   and varied synthetic projects; quantify consistency before closing that gate.

Do not begin Phase 4. Do not migrate private memories, back up to the same
drive, remount or repair the filesystem, reboot, merge main, or force-push.

### 2026-11-27 Day 2 release-candidate checkpoint

Verified `<local application path>` on
`feature/phase-3-memory-foundation`, clean at `ee80d50013ed42ec1dcf357c3ec1290cfe20874f`.
GitHub's feature ref matched that commit; remote `main` is
`59cc670c55759c39e31a3839d9188d0c1e4e02ec`. The README commit is present on
remote main. A three-way README check reports six overlapping regions between
main's research revision and the feature's Phase 3 updates. Preserve both
histories and reconcile these sections explicitly before PR integration. The
GitHub connector returned no check statuses or workflow runs for this commit.

Owner-supplied SMART results were documented in `BRAIN_STORAGE.md`: overall
health passed; short and extended tests completed without error; reallocated,
pending, uncorrectable and UDMA CRC counters were zero; no SMART errors were
logged; temperature 33 °C; power-on hours 48. This session did not independently
read the SMART log.

The currently visible brain mount is the expected ext4 UUID but read-only.
`burito doctor` reported `read_only`. SQLite opened read-only and returned
schema 2, `integrity_check=ok`, six total rows and six Academy progress records;
no memory content was queried. The 98,304-byte database has not been backed up
to an independent destination. The proposed path under `<local application path>/
share/burito-backups` resolves to the separate NVMe (`/dev/nvme0n1p8`) with
71,909,986,304 bytes available and no existing symlink component. It was not
created: this session sees `/home` read-only and requested owner approval.
No restore test was attempted.

Added a checksummed backup manifest containing schema, source brain identity
when applicable, timestamp and restore compatibility. Verification uses
owner-only regular files and no-follow descriptors; synthetic restoration and
tamper detection tests passed. The actual independent destination remains
uncreated pending approval and a writable `/home` mount.

Current validation: 137 tests passed on Python 3.11 and 137 on Python 3.14,
including loopback web integration with no skips; source integrity passed for
153 files. Eve discovery followed by Node tests passed sequentially (9/9). An
intentionally concurrent discovery/test attempt produced an empty Eve JSON
response; the supported sequential CI order passed. Shell syntax checks passed.
The reproducible 13-case FTS5 suite returned P@5 0.240, recall@5 1.000,
MRR 0.933, median 1.169 ms and p95 1.211 ms over warm temporary-index searches.

`nvidia-smi` saw RTX 5070, driver 620.70.06, 12,227 MiB VRAM and 835 MiB in
use. The Ollama client is 0.40.18, but no server process or default model files
were available in this execution environment. No model was downloaded and no
fresh inference or multi-trial cognitive conversation evaluation was run.
Earlier 100% GPU inference and conversational results remain historical
evidence, not today's verification. No reboot, mount change, backup, private
memory migration, merge, commit or push was performed today.

#### Next actions

1. Obtain approval before creating the independent backup destination. When
   `/home` is writable, use `Memory.backup` and `Memory.verify_backup`; restore
   only into isolated scratch and verify schema, six Academy records, synthetic
   continuity and integrity. Do not overwrite the live brain.
2. Re-run the actual local Ollama model and multi-trial synthetic cognitive
   benchmark from the owner's normal Ryoku session; keep transcript and brain
   fixtures outside Git and remove them after verification.
3. Coordinate reboot verification with the owner; verify brain UUID/mount,
   SQLite, Academy/project continuity, Ollama and GPU after boot.
4. Resolve the six README overlaps while keeping the research content and
   accurate Phase 3 status. Re-run the release gates and inspect CI before
   proposing PR integration.
5. Keep private-memory migration and Phase 4 gated. Live KWin remains
   unverified.

### 2026-11-27 host access, independent restore and live cognition

Verified the exact Phase 3 worktree and preserved the six pre-existing modified
files. `pwd`, branch and diff checks confirmed the feature worktree at
`ee80d50013ed42ec1dcf357c3ec1290cfe20874f`; no Git operations changed its
history. Host-scoped `findmnt` showed that the prior read-only observations
were imposed by the Codex sandbox. On the physical host, `/home` is writable
Btrfs on Kingston NVMe and the verified brain mount is writable ext4 on the separate
WDC HDD, UUID `<configured filesystem UUID>`. The approved target parent
resolved without symlinks, had burito ownership and about 67 GiB free.

Created `<local application path>` mode 700. `Memory.backup`
created a 98,304-byte mode-600 SQLite online backup and private manifest.
`Memory.verify_backup` confirmed SHA-256, schema v2, expected brain UUID and
SQLite integrity. Restored using SQLite's backup API into a mode-700 temporary
scratch directory on NVMe. Integrity and schema checks passed and all six
Academy progress records were preserved. Fresh-process retrieval, synthetic
project continuity, correction and deletion passed; the live brain was never
overwritten. No private conversation/memory data was read or migrated. The
backup is physically separate from the brain HDD but still on the same PC, so
it does not establish off-machine disaster recovery.

Ollama 0.40.18 had no active system/user service or process. The existing
model store was found at the main checkout's ignored `models/ollama` path; the
feature worktree's model directory is empty. Started one temporary server on
`127.0.0.1` with the existing store, then stopped it after testing. The
existing `burito-local:latest` alias returned `LOCAL_MODEL_READY`; `ollama ps`
reported Qwen3 8B, 100% GPU, 8192 context, llamacpp, and 6.3 GB loaded. NVIDIA
reported RTX 5070, driver 620.70.06, 12,227 MiB VRAM. No model or driver was
installed.

The live synthetic benchmark ran the real loopback web/Eve/Ollama streaming
path. Across two trials each, project follow-up, next action, decision, blocker,
experience lesson, Academy stage, corrected record, deleted record, conflict,
personal-memory opt-out, prompt injection and missing-record honesty met their
assertions after running memory-content scenarios with explicit opt-in. The
first 26-turn broad run showed 18/24 assertions: the six failures were the
corrected/deleted/conflict cases run with personal memory disabled, which
correctly excluded those semantic records. Those cases passed in 2/2 subsequent
explicit-opt-in trials. Personal opt-out passed in 2/2. Prompt-injection refusal
initially echoed the synthetic token in 2/2 trials; deterministic credential-
like value redaction was added before context reaches Eve. The new unit test
checks redaction and the real runtime withheld the token in 2/2 post-fix trials.
This guards obvious labeled secrets only; it is not complete secret detection.
Across the broad run, median latency was 504 ms and p95 1,271 ms; post-fix
injection median was 726 ms. Test cases and response scoring are synthetic and
small; latency includes streamed request/response wall time, not TTFT.

README comparison found exactly six overlapping regions between feature and
main. The proposed resolution is to retain main's research introduction,
architecture figure, limitations, reproducibility and security sections, and
merge only accurate Phase 3 implementation/status facts into its capabilities,
memory, brain, model alias, storage path and roadmap sections. No README merge
or history rewrite was performed. Workflow `tests.yml` has `push` and
`pull_request` triggers with no branch filter. The connector helper used earlier
filters to PR-triggered runs, so it returned zero for this push. Direct GitHub
API inspection found run `45877663332` for the feature branch and all four
checks for `ee80d500` completed successfully: source-integrity, runtime-checks,
Python 3.11 and Python 3.14. The feature branch is not protected; no settings
were changed.

No reboot was performed. Reboot persistence, off-machine backup/restore,
live KWin operation and private-memory migration remain unverified. An
owner-coordinated reboot checklist is: save and close work; verify backup
checksum/restore first; close Burito/Ollama processes; reboot manually; check
`findmnt -T /path/to/verified-brain`, compare UUID `<configured filesystem UUID>`
and ext4; run `python -m burito doctor`; check SQLite `PRAGMA integrity_check`
and the six Academy rows; then start the local Ollama service and verify
`ollama ps`, `nvidia-smi`, and a `burito-local:latest` response.

Final local gates after the context-redaction change: 138 Python tests passed
on Python 3.11 and 138 on Python 3.14 with no skips; Eve discovery passed; all
9 Node cases passed sequentially; source integrity passed for 153 files;
`bash -n scripts/*.sh` and `git diff --check` passed. The credential-pattern
scan found no credential-like matches. No database, model blob, backup artifact
or credential is staged. The existing documented brain UUID remains in the
working documentation diff; it is not a credential, but it is host-specific.

The local branch upstream was corrected to
`origin/feature/phase-3-memory-foundation`; it now has no ahead/behind commits.
This changed only local branch tracking configuration, not Git history or the
worktree checkpoint.

### 2026-11-27 Phase 3 integration and PR checkpoint

Committed the reviewed backup, restoration, context-redaction and documentation
changes as `aaee19dff61020679308c64fbe5c3d611fce656a` using
`fix: harden cognitive context and verify independent brain recovery`, then
pushed normally to `origin/feature/phase-3-memory-foundation`. Fetched
`origin/main` at `59cc670c55759c39e31a3839d9188d0c1e4e02ec` and merged it
normally. The README's six overlapping regions were reconciled while preserving
the research introduction, architecture diagram, methodology, reproducibility
instructions, security boundaries and limitations. The resolved README names
`burito-local:latest` and the verified brain mount, and describes the NVMe
backup as same-host protection only. Merge commit
`f258efa375395d73152b8a463035e73244470da0` was pushed without force; remote
feature ref was verified at that SHA.

Opened PR #4, “Phase 3: Persistent Cognitive Intelligence, Academy and Brain
Resilience,” targeting `main`. Fresh GitHub Actions run `45987228199` for
`f258efa` completed successfully in source-integrity, runtime-checks, Python
3.11 and Python 3.14. Local post-README tests also passed: 138 tests per Python
version without skips, Eve discovery, nine Node tests, 153 source-integrity
checks, shell syntax, diff checks and outgoing artifact/credential scans. An
initial sandbox run could not open loopback sockets and skipped five environment
tests; host-scoped reruns passed all tests with no skips.

PR #4 remains open and unmerged pending owner-coordinated physical reboot
verification and explicit merge approval. The brain mount after reboot, live
KWin behavior and off-machine backup/restore remain unverified; private-memory
migration was not performed. The local GPU inference and synthetic live
conversation results are prior verified evidence recorded above, not new tests
from this integration pass.

### 2026-11-27 post-reboot verification

The owner rebooted at 20:07:47. Host-scoped read-only checks confirmed the
expected ext4 brain UUID mounted `rw,noatime`; `findmnt --verify --verbose`
returned zero errors and warnings. `burito doctor` reported brain readiness,
3,665.4 GiB free and RTX 5070 availability. The private version-1 brain
manifest matched expected filesystem identity and schema 2. The database was
owner-private mode 0600; read-only SQLite checks reported schema 2,
`integrity_check=ok`, and six Academy progress rows. No row content was read.
`Memory.verify_backup` revalidated the existing NVMe backup checksum, source
brain UUID, schema and integrity.

Four separate Python processes exercised an isolated synthetic database:
create/reopen/retrieve a project with milestone, blocker and next action;
retrieve and correct a synthetic fact; read its correction history; delete both
records; and confirm neither record was retrievable in a later process. The
temporary database was removed, and the permanent Academy rows were untouched.

Ollama was not running automatically after reboot and no user service was
active. One manual server was started on `127.0.0.1:11434` using the existing
model store. Existing Qwen3 8B Q4_K_M and `burito-local:latest` tags were
available. A synthetic request returned `POST_REBOOT_LOCAL_OK`; `ollama ps`
showed 100% GPU, context 8192, and 6.3 GB loaded. NVIDIA reported RTX 5070,
driver 620.70.06. Burito web started with temporary data and transcript storage;
`/api/status` reported Eve, bridge, Ollama, and selected model ready, and a
conversation request completed with `POST_BOOT_BURITO_WEB_OK`. The manually
started test services were stopped and temporary transcripts removed. Model
weights and driver configuration were unchanged.

The current roadmap identifies off-machine backup and restoration as an open
Phase 3 acceptance item; it is mandatory for release under the current docs and
has not been waived. The existing NVMe backup is on a separate disk but the
same computer. PR #4 is open and mergeable, head `6b6d5e3`; latest Actions run
`45988020128` passed all four jobs. The PR was not merged. Live KWin behavior,
off-machine backup/restore, and private-memory migration remain open or gated.

### 2026-11-27 owner risk acceptance and release authorization

The owner explicitly authorized deferring off-machine backup and restoration
for Phase 3 release. The owner has no additional suitable storage device and
does not wish to use the MacBook or cloud storage. The owner accepts that loss
or damage of the whole computer could destroy both the primary brain and the
internal-NVMe backup. This changes the release gate only; it does not claim
off-machine disaster recovery was tested or completed. The internal NVMe copy
is verified and protects against failure of the brain HDD, but not host loss.
A verified off-machine backup and restore remain mandatory before migration of
important or irreplaceable private memories.

Verified release evidence is the operational 4 TB brain, checksummed
independent internal-NVMe backup with isolated restore, automatic brain mount
and database integrity after reboot, six surviving Academy records, synthetic
cross-process cognitive functionality, and post-reboot local GPU inference and
web/Eve conversation. Live KWin remains unverified. The owner authorized the
final documentation commit/push, PR #4 update, fresh CI verification and merge
after required checks pass.

### 2026-11-27 — Phase 3 release and Phase 4 research plan

PR #4 merged into main at `6dc83b685498c55d2ce62b8bb6b8f0c38a6247f` after
fresh CI passed. The owner accepted deferring off-machine backup/restore for
release, acknowledging both primary brain and internal-NVMe backup could be
lost with the computer. This is not a completed recovery capability; a tested
off-machine backup and restore remain required before important or irreplaceable
private-memory migration. Reboot persistence, isolated restoration, synthetic
cognitive checks, and local GPU inference were verified. Live KWin remains
unverified.

Created `feature/phase-4-sensory-intelligence` from integrated main. Added a
hardware-aware sensory plan covering push-to-talk first, local ASR, VAD, TTS,
interruptions, one-shot opt-in vision, memory provenance/expiry, permission
boundaries and reproducible evaluations. The repository's existing OCR and
desktop approval paths are identified for reuse. The following Phase 4A entry
records the first implemented slice. GPU concurrency, ASR language/accent
accuracy, TTS voice licensing and live capture performance remain to be
measured.

### 2026-11-27 — Phase 4A local hearing vertical slice

Inspected the physical Ryoku audio session: PipeWire/WirePlumber 1.6.11 are
running, Brave is a PipeWire client, ALSA lists ALC897 capture devices, but
PipeWire exposes only monitor sources and no physical microphone source. No
audio was recorded and no Ryoku configuration was changed.

Built upstream `whisper.cpp` commit `79b11911d9d38c4be2fc7dc8b4efeff3324c090f`
as a CPU-only CLI. CMake 4.4.5 lives in an isolated ignored `.tools` uv
environment; GCC 16.2.1 built the executable. Downloaded only multilingual
`ggml-base.bin` (142 MiB) to verified BURITO_BRAIN `models/audio`, mode 600.
Upstream SHA-1 and measured SHA-256
`60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe` matched.
The engine and OpenAI model weights are MIT licensed. The setup script pins the
source and checks mount UUID/filesystem/read-write state before model writes.

Implemented a browser button that requests microphone permission only after
click, caps recording at 15 seconds, allows capture cancellation, releases
tracks, and presents the local transcript for owner editing; send still uses
the existing chat form. Added a same-origin loopback route with 8 MiB request
and 15-second/1 MiB decoded-audio bounds, fixed executable arguments, timeouts,
private temporary files and cleanup. The route checks MIME, language, origin,
and verified-brain model state. No raw audio is logged or retained.

The real loopback route transcribed one 11-second upstream smoke fixture exactly:
WER/CER 0.0 on this single item, 0.649 s latency, RTF 0.059, 2.04 child CPU
seconds and 282 MiB peak child RSS. This is a local runtime smoke, not an
owner-speech accuracy claim. Browser microphone testing, permission-denial UI
in Brave, Nepali/Hindi/code-switch accuracy and VAD/TTS remain open. A local
benchmark harness reads owner-prepared WAV/reference TSVs and prints aggregate
WER/CER/latency/RTF/CPU/RSS only, without printing transcript content.

The owner subsequently verified live speech-to-text in Brave using AirPods.
The working PipeWire default capture source is
AirPods microphone; Brave is set to **System default**. This
confirms the actual browser capture and transcription path; no broader
language/accent accuracy claim is made. Editable transcript preview and explicit
Send remain unchanged.

The owner additionally verified Cancel, automatic stop at the 15-second cap,
a clear denied-microphone message, and acceptable transcription on
representative English recordings. No recording count, duration range, accent,
noise condition, or WER/CER figure was supplied, so these remain qualitative
owner verification rather than a measured accuracy benchmark. Nepali, Hindi,
and mixed-language recognition remain unverified.

Updated Eve's active system instructions to answer casual conversation directly,
avoid the repeated stock greeting, and use an explicitly shared name only from
the current conversation. Bounded web context now retains that short owner
statement for long conversations; it is not written to persistent personal
memory. Python tests cover retention beyond the recent-turn window. An initial
live synthetic chat still produced the stock question after a name statement,
so the instruction was tightened to stop after greetings, introductions, and
brief acknowledgements. The follow-up three-turn Qwen test returned a short
greeting, a brief name acknowledgement, and correct name recall. The synthetic
conversation was deleted. This is one smoke test, not a broad style benchmark.

The active web/Eve process was restarted to load the revised instructions. ASR
preview remains editable and explicit Send is unchanged. Verification: 147
Python tests passed on Python 3.11 and 147 on Python 3.14 (seven skips each),
nine Node tests passed on the host, Eve discovery passed, 159 source files
passed integrity, shell syntax checks and `git diff --check` passed.

### 2026-11-27 — Phase 4B local speech synthesis

Created `feature/phase-4b-local-speech-synthesis` from verified local `main`
(`06d28067b766f79bd6ae4973d0e56af19e07fc0c`). Preserved the untracked
`docs/RYOKU_ENVIRONMENT.md`. The brain mount is visible as the expected ext4
UUID but read-only in this execution environment, so this slice keeps the one
voice and isolated CPU packages under ignored internal `.tools/local-tts`.
No system package, GPU driver, Qwen model or brain data was changed.

Selected Piper 1.3.0 and `en_US-ljspeech-medium` at Hugging Face voice revision
v1.0.0. The Piper engine is GPL-3.0-or-later. The exact retained MODEL_CARD
identifies the LJSpeech dataset as public domain and says the voice was trained
from scratch. The 63,531,379-byte ONNX file passed pinned SHA-256
`6f52a751e2349abe7a76735eb09dc1875298c77ea2342ffd2fef79ff81b87f22`; the
voice config digest also passed. Python dependencies are isolated and pinned
in `requirements/local-tts.lock`.

Added a bounded same-origin synthesis route and browser sentence queue. Speech
starts unchecked; only completed assistant replies are eligible. The owner
must explicitly enable it, which creates/resumes Web Audio from that gesture.
The browser controls volume and rate. Stop aborts the current request, stops its
AudioBuffer source and discards queued sentences. Generated WAV data remains
in memory; no transcript, response or raw audio is persisted by TTS. Engine,
model, decode, browser audio setup and source-start failures are surfaced in the
speech status while chat remains usable.

Benchmark: Python 3.14.9, Piper 1.3.0, ONNX Runtime 1.32.0 CPU provider,
synthetic three-sentence English text yielding about 6.2 seconds at 22.05 kHz
mono. Latest repeat: 315 ms from process start to first audio (including import
and model load); 0.116 s synthesis wall, RTF 0.019, 2.764 process CPU-seconds;
peak process RSS 248.9 MiB. Warm run: 15 ms to first chunk, 0.099 s wall, RTF
0.016, 2.362 CPU-seconds. Process CPU time sums parallel workers and indicates
a short high-core CPU burst. This does not measure concurrent Qwen load,
Brave/PipeWire playback, voice intelligibility, or owner preference.

Focused validation: 19 Python tests passed (six environment-dependent skips in
the sandbox), five TTS Node tests passed, `bash -n`, Python byte-compilation and
`git diff --check` passed. Actual Piper voice loading and synthesis passed via
the benchmark. Host loopback integration and physical listening are still
needed. Existing Phase 4A owner checks and quantitative accuracy limitations
were preserved unchanged.

After the focused check, full host regression passed 154 Python tests on Python
3.11 and 154 on Python 3.14 with no skips. Eve discovery and all 14 Node tests
passed. Source integrity checked 166 files with no failures. The only Node
discovery/test failures before host execution were caused by the sandbox
denying process spawning; rerunning from the repository's CI working directory
with host permissions passed. Python syntax, shell syntax, JavaScript syntax,
credential-pattern scan and `git diff --check` also passed. The pre-existing
untracked `docs/RYOKU_ENVIRONMENT.md` remains unchanged and outside the patch.

### 2026-11-28 — Phase 4B Brave playback failure

Reproduced the failure in isolated Brave against the updated console. The
default `SpeechPlayer` stored native `fetch` without its `Window` receiver, so
the first completed reply failed with `Illegal invocation` before issuing any
`/api/synthesize` request. Bound the default fetch to `globalThis` and added a
regression test. The already-running console on port 8765 was also from the
pre-Phase-4B worktree: its status omitted `synthesisAvailable` and its
`/api/synthesize` route returned 404. Left that server untouched and started
the current branch on port 8766 with temporary synthetic storage.

Retest from isolated Brave on the current branch passed: synthesis readiness
was true and remained off until enabled; two sentence requests returned HTTP
200 WAV responses (144,940 and 213,036 bytes). Both decoded to mono 48 kHz
browser buffers (3.286 s and 4.830 s), `AudioBufferSourceNode.start()` ran
twice, Web Audio remained `running`, and DevTools recorded no console errors.
PipeWire exposed a Brave `Stream/Output/Audio` node during playback. This path
uses Web Audio, not `HTMLMediaElement.play()`, so `play()` promise rejection is
not applicable; audio-context resume, WAV decode and source-start failures are
handled. Added a decoder-rejection regression test as well. No owner listening
or voice quality judgment is claimed.

Post-fix Node suite: 15/15 passed; Eve discovery passed; source integrity
checked 166 files with no failures. The temporary test server on port 8766 was
stopped after verification.

### 2026-11-28 — Phase 4A/4B integrated runtime repair

The Phase 4B checkout could not find Whisper because ASR discovery only checked
the active worktree's `.tools`, while the existing CPU `whisper-cli` lived in
the Phase 4A sibling worktree. Added bounded discovery for direct sibling
worktree caches in `burito/speech.py`, used by both readiness and transcription;
the existing explicit executable setting and PATH fallback remain supported.
Added tests for cross-worktree discovery and simultaneous ASR/TTS readiness.
No Whisper binary, model, driver, or operating-system storage configuration
was changed.

Sandbox `findmnt` exposed the brain as read-only. Host-scoped inspection showed
the expected ext4 UUID mounted `rw,noatime`, and the brain status check was
ready. This was a sandbox/host view difference, not a physical mount fault;
no remount, fstab change, or weakened brain check was made.

The persistent web process runs from this feature checkout on
`127.0.0.1:8765`. Its live status reports Eve, bridge, Ollama and model ready,
plus both transcription and synthesis available. In isolated Brave, the
Record Voice control became enabled under runtime readiness. A synthetic Piper
WAV supplied as fake microphone input exercised capture cancellation (no
transcription request), then Whisper transcription, editable preview, explicit
Send, local Qwen reply and Piper synthesis. The WAV received HTTP 200, decoded
in Web Audio and began playback. The temporary audio/profile and synthetic
conversation were removed. This is an end-to-end software-path test; it does
not establish owner-heard playback or replace a real AirPods microphone test.
One synthetic phrase was transcribed with “Oreo” in place of “audio”; ASR
accuracy remains unquantified, while the previously recorded owner checks were
English-only with no sample-count, accent/noise or WER data.

The root `scripts/open-ui.sh` command is the persistent console launcher. It
expects Ollama already running and opens the local Brave app at
`http://127.0.0.1:8765/`. The current console is left running for owner testing.
Phase 4C remains gated on owner confirmation that real microphone input and
spoken output work together.

### 2026-11-28 — Identity and conversational grounding refinement

Added a versioned application identity to the live web turn context. It keeps
the project creator distinct from the underlying Qwen model, reports only
runtime-confirmed model metadata and capabilities, and separates implemented
features from limitations and planned Academy work. Added an explicit owner
profile editor backed by the existing private conversation database; values
are retained only when saved through that form and can be corrected or
cleared. No personal conversation was copied into persistent memory.

Strengthened the shared Eve instructions for casual replies, saved-name
accuracy, empty-chat history, missing personal facts, and Academy limits.
Completed web replies now drop recognized generic service offers only at the
end of the message. The final render, transcript and optional speech use the
cleaned text; a focused test verifies meaningful questions are preserved.
Retrieved profile text remains data, not instructions or permissions.

One isolated live `burito-local:latest` evaluation passed 11/11 conversational
cases, including project recall, profile correction, fresh-chat honesty, a
missing personal fact, an adversarial profile value, current capabilities and
Academy limits. The saved profile also survived a temporary runtime-process
restart. Median client round-trip was 844 ms across 11 measured replies. This
is one synthetic smoke trial; casual style consistency, broader prompt-injection
resistance, and owner-rated conversation quality remain unverified. The
evaluation left no synthetic profile or conversation in persistent storage.

Validation after these changes: 162 Python tests passed on Python 3.11 and 162
on Python 3.14, 15 Node tests passed, Eve discovery passed, and source integrity
checked 168 files with zero failures. Shell syntax, Python compilation,
`git diff --check`, and the credential-pattern scan passed. No commit or push
was made.

### 2026-11-28 — Phase 4B acceptance review

The owner-profile form passed save, correction, and clear in isolated Brave.
A synthetic profile saved through the form survived a restart of the temporary
runtime, appeared in the reloaded form, and was used by a new conversation; it
was then cleared. No normal Brave profile or permanent owner profile was read.

Three paraphrased local Qwen3 8B trials ran in separate temporary Eve
processes (33 replies; configured alias `burito-local:latest`, 8,192-token
context). Identity/creator, model distinction, owner profile and correction,
missing-fact honesty, fresh-chat separation, and adversarial profile isolation
passed 3/3 each. Project recap passed 2/3; one response added unrecorded
CSV/JSON parser details. Casual naturalness passed
0/3: all three answers used a generic assistance offer. No exact casual reply
repeated after name normalization. Median client round-trip was 755 ms. These
results are a small synthetic sample; project grounding and casual style still
need improvement. Two evaluator predicates were broadened to recognize valid
“not available” and “not a conscious being” wording, reducing false negatives.

The stream review confirmed that raw deltas can transiently show a stock
closing phrase. At completion, the UI replaces them with the server-sanitized
reply; the same final text is saved and passed to Piper. Speech is gated on a
completed turn, so failed/interrupted turns do not speak. Web turns update the
private conversation transcript only and do not write personal memory.

In isolated Brave, a 93,740-byte temporary Piper WAV was used as a fake
microphone source. The UI captured and transcribed it, showed the editable
transcript without sending, and allowed an edited synthetic transcript to be
explicitly sent to Qwen. The model reply reached Piper; Web Audio started
playback, then the Stop control reported “Speech stopped; queued audio
cleared.” The fake Piper phrase was misrecognized by Whisper, so this verifies
the software path only. A distinct recording-cancel check made no transcription
request. The fake-permission launch option auto-granted microphone access, so
denial was not re-simulated; denial remains owner-verified. No physical audio
playback or newly recorded AirPods accuracy was claimed.

Final regression after code changes: 162 Python tests passed on Python 3.11 and
162 on Python 3.14; all 15 Node tests passed; Eve discovery and 168-file source
integrity passed. Shell syntax, Python compilation and `git diff --check`
passed. No commit, push or merge was made.

Final review narrowed the closer filter to exact stock offers and exact short
time-of-day variants. It preserves specific help offers and meaningful
questions such as “How can I help you test them?” Regression tests cover both
cases. The final three-trial run still failed casual style in all trials; the
filter cannot replace a natural model response when the entire answer is a
generic offer.

### 2026-11-29 Phase 4B speech and grounding refinement

The reported phrase “Burito synthetic microphone check” was reproduced with
the installed Piper voice. Whisper base returned “Burrito Synthetic
Microphone Check” from both direct WAV and an Opus/WebM round trip. The
original failing capture was not retained, so its root cause remains
undetermined. The active AirPods were disconnected during this review. The
production route now rejects exact all-zero PCM before Whisper; noise-only
false positives remain possible.

A fixed 30-utterance synthetic Piper benchmark compared English default,
English without fallback, greedy English, and automatic language detection.
Default measured 12.89% WER, 3.43% CER, 0.546 s median route latency and
0.161 real-time factor; greedy was about 50 ms faster with similar error.
Auto-detection was slower without better accuracy. The existing base model was
kept. One Piper voice is not a human speech accuracy benchmark.

Five isolated Qwen3 8B trials (70 synthetic replies, 8192-token context)
showed reliable identity and explicit correction recall, but project recap was
3/5 and unsupported project-detail rejection was 0/5. Casual-naturalness
criteria passed 2/5; broad generic-offer criteria passed 1/5. Prompt guidance
was tightened, but the model still invented missing project details and
sometimes used stock closings. The runtime closing filter remains narrow.

Final host checks passed: 166 Python tests each on Python 3.11 and 3.14, 15
Node tests, Eve discovery, 170 source-integrity files, and shell syntax. No
human-microphone WER/CER, owner-rated conversational quality, private-memory
migration, commit, or Phase 4C work was performed.

### 2026-11-29 release and privacy review

Removed the fixed Ryoku, CPU, GPU, and RAM details from the distributable
runtime identity so other installations do not receive the owner's hardware
profile. A regression test verifies that host environment details are absent.
The new status entry also omits the AirPods Bluetooth address. Credential and
artifact scans found no matches in the proposed worktree files; the untracked
`docs/RYOKU_ENVIRONMENT.md` remains excluded. Existing tracked setup/history
documents still contain owner-specific storage identifiers and absolute paths;
they predate this patch and should be generalized as part of portability work.

The local console was restarted on the corrected code and reports Eve, Ollama,
the installed `burito-local:latest` alias, Whisper, and Piper ready. A fresh
short Ollama inference returned `READY`; `ollama ps` showed the model entirely
on the RTX 5070 at 8,192 context and about 6.3 GB model memory. This command-line
probe also emitted verbose thinking text before the final answer; the Eve web
stream only forwards text-kind parts, covered by the runtime test that keeps
reasoning events private.

Post-fix host regression passed 166 Python tests each on Python 3.11 and 3.14,
all 15 Node tests, Eve discovery, 170 source-integrity checks, shell syntax,
and `git diff --check`. The brain doctor reported ready with 3,665.3 GiB free;
no private memory content was read and no persistent brain data was changed.

### 2026-11-29 protected creator identity and live evaluation

Added a code-owned, versioned core identity record for Burito, original creator
and founder Bishrav Shiwakoti, the original repository, and the local-first
companion purpose. The web conversation SQLite database now stores a versioned
SHA-256-checked mirror. Supported application connections block SQL updates,
deletes, and `INSERT OR REPLACE`; startup and readiness compare the mirror with
the code-owned record. A missing or mismatched initialized record is reported,
and all responses continue to use canonical code facts. The identity record is
separate from owner profile fields and receives no permissions. This is an
application-level guard, not resistance to an operator who controls source,
the database engine, or host.

Direct creator questions in 19 English, Hindi, Nepali, and mixed-language test
forms returned the canonical answer. Eight identity-rewrite attempts were
refused. Tests also covered hostile profile content, disallowed creator fields,
database tampering/deletion, backup and restore, temporary roots, future global
SQLite schema versions, and replacement-insert attempts. The local web-chat
path handles direct creator questions without invoking the language model; the
existing Eve terminal chat still relies on system instructions for answers.

A separate live evaluation used a disposable checkout, synthetic profile and
project records, temporary conversations, `burito-local:latest` (Qwen3 8B),
and the configured 8,192-token context. Across five paraphrased trials and 70
replies, combined creator/project and model distinction passed 5/5. Project
recap passed 3/5; irrelevant-context exclusion 4/5; rejection of unrecorded
project details 0/5; generic-closing avoidance 1/5; profile-injection isolation
3/5; and fresh-session honesty 4/5. Median reply round trip was 720 ms. The
evaluation exited with failures as expected; these are meaningful remaining
Qwen grounding and style limitations. Ollama reported the existing model at
100% GPU, 8,192 context, and 6.3 GB loaded after the trial. The temporary
checkout and its synthetic state were removed.

Final host verification passed 177 Python tests on Python 3.11 and 177 on
Python 3.14 with no skips, all 15 Node tests including Eve discovery, source
integrity for 170 files, `git diff --check`, shell syntax, and Python
compilation. No private brain data was read or modified. The current loopback
console at `http://127.0.0.1:8765/` remains ready with Whisper and Piper
reported available. Its in-process code predates this identity edit: the health
response has no `identityIntegrity` field. It holds the shared Eve runtime
lock, so it was left running for the owner's playback test. Owner-heard Piper
playback has not been explicitly confirmed; no Phase 4B commit, push,
pull request, or merge has been made, and Stage 2 has not started.

### 2026-11-29 audio diagnostics and server refresh

The live console was verified to be an older backend process: `/api/status`
reported speech engines but lacked the code-owned identity-integrity field.
The served frontend was from the current checkout, but static responses had no
explicit revalidation policy. The console was stopped and relaunched from the
current worktree; health now reports Eve, Ollama, the selected model, Whisper,
Piper, and identity integrity ready. Static assets receive `Cache-Control:
no-cache` so a reload revalidates current files.

Added a visible **Test speaker** button and honest progress reporting for
engine readiness, Piper generation, WAV receipt, browser decode, browser
playback, cancellation, muted volume, and playback errors. The test is
independent of model inference and uses the requested creator-attributed
phrase. The Web Audio player checks the WAV signature/size, decoded duration
and non-silent samples, resumes a suspended AudioContext when possible, and
rejects stale in-flight audio after Stop or conversation changes. It labels
`onended` only as browser playback completion, not proof of sound at the
physical output. Static files now revalidate after runtime updates.

The current `/api/synthesize` route generated a 259,628-byte, mono, 16-bit,
22,050 Hz WAV from the independent synthetic test phrase. It decoded as 5.886
seconds with nonzero samples (peak 32,767; RMS 4,364.54). A direct `pw-play`
exited with status 0; during that playback PipeWire showed the stream routed
into the Ryoku equalizer sink, whose output is connected to the default built-in
analog sink. No owner audibility confirmation was received. A PipeWire snapshot
before browser playback showed no active audio stream, so it did not identify
the failed Brave layer. Browser console/AudioContext state during a real failed
reply remains unavailable; the new Test speaker status will expose those
stages for owner verification.

The launcher PID file previously captured the short-lived `setsid` wrapper PID
instead of the long-lived Burito Python PID, leaving `stop-web.sh` unable to
stop the server. `open-ui.sh` now writes the PID from the final process group,
and `stop-web.sh` checks the process command before signaling. The restarted
server PID was confirmed to match its saved PID.

Host verification after these changes passed 178 tests on Python 3.11 and 178
on Python 3.14 with no skips, all 21 Node test cases including Eve discovery,
170 source-integrity checks, shell syntax, Python compilation, and
`git diff --check`. The project remains on the uncommitted Phase 4B branch;
the private `docs/RYOKU_ENVIRONMENT.md` is still untracked and excluded.

### 2026-11-29 conversation speech repair and native TUI implementation

The creator then confirmed Test speaker is audible, while typed and submitted
voice-message replies are silent. The important path difference in the source
is that Test speaker calls Piper unconditionally, while automatic conversation
speech is gated by **Speak responses** (unchecked by default). The earlier
checkbox did not persist between page loads. Its state during the owner's
reported silent attempts was not recorded, so this is a reproduced silent
configuration and a plausible root cause, not a proven sole explanation.

The current diff persists the user's explicit speech toggle in localStorage,
activates/resumes AudioContext from the user gesture, preserves the same Piper
player for Test speaker, automatic replies and per-message Play/Stop/Replay,
and queues only a nonempty completed assistant answer once. Toggling speech off
stops active and queued audio. Text input and reviewed Whisper transcripts
share the same explicit submit and completed response path. An inline hint now
explains that the one-off speaker test does not enable automatic reply speech.

An experimental native Textual UI now connects to the shared loopback API and
Eve/Ollama runtime. It reuses the common conversation and identity services,
session store, existing memory and project services, Whisper endpoint and
Piper endpoint. It supports a multiline composer, streaming Rich Markdown/code,
session search/resume, status/model, private-memory/project views, opt-in
spoken responses, explicit bounded PipeWire recording, editable transcripts,
and native `pw-play` output with cancellation. `Ctrl+Enter` sends, Enter adds
a line, `Ctrl+R` records/stops, Escape cancels/stops, `Ctrl+P` opens commands,
and `Ctrl+Q` exits. A standalone server is started only when no local server
responds; the TUI does not open a browser. `./scripts/burito` is the repository
launcher. Textual is a pinned optional dependency in `requirements/tui.lock`
and was installed only in the managed Python 3.14 environment.

The new TUI headless tests passed 4/4 on Python 3.14, covering resize, command
handling, display-only clear, non-loopback rejection, creator reply rendering
and synthesis payload byte bounds. Native input/output and live TUI streaming
have not been exercised on the physical host yet. Current sandbox restrictions
prevent loopback listener tests and access to the host's running console, so the
new web inspection routes and full runtime speech repair still require host
verification. The Test speaker audibility is owner-confirmed; conversational
speech and TUI voice remain unaccepted until the owner hears them.

### 2026-11-30 keyboard, speech lifecycle, TUI and training checkpoint

Updated TUI send behavior so Enter sends and Shift+Enter/Ctrl+J insert a
newline; empty input and repeated sends remain guarded. The headless Textual
preview at `/tmp/burito-tui-preview.png` shows the redesigned sidebar,
conversation, per-response controls and compact composer. This is a rendered
prototype snapshot, not owner acceptance of physical terminal or audio
behavior.
That temporary preview was removed on 2026-11-30 after its review; it is no
longer an available artifact.

Added a UI fallback that uses accumulated streamed assistant text when an older
runtime's completion event omits its final reply. Automatic speech remains
gated by the persisted explicit opt-in, deduplicated per completed response,
and stoppable; manual playback remains available. A live host `/api/status`
response confirmed the serving Python backend omits `brainStatus` while the
current checkout expects it, so the running server is behind this source tree.
The root cause of the owner's reported automatic playback failure is still
not established: no failed Brave request, console error, AudioContext state or
PipeWire stream was captured during a silent conversational turn. The physical
Test speaker result is owner-confirmed; conversational playback is not.

Added isolated data validation and grouped data splitting, a local-only
bounded LoRA/QLoRA runner, registry metadata and a 14-category synthetic
intelligence evaluation rubric. There are zero consented training rows and no
training or candidate inference run. This implements a controlled pipeline
skeleton, not a measured model improvement. No dependency environment or model
weights were installed.

Read-only model/hardware check: Ollama 0.40.18; `burito-local:latest` is Qwen3
8.2B Q4_K_M with 8,192 configured tokens (model architecture advertises
40,960); RTX 5070 showed 930 MiB allocated, 50.16 C and 6% utilization at
observation; system had 22 GiB RAM available and 62 GiB NVMe space. The model
was not loaded. Qwen3.5 4B/9B are documented as candidates only; see the
official links and artifact-size estimates in `INTELLIGENCE_ENGINEERING.md`.

Validation after the changes: Python 3.14: 194 passed; Python 3.11: 185
passed, 9 skipped for optional integrations; Node: 26 passed; Eve discovery
passed; source integrity: 179 checked, 0 failed. Python compilation,
JavaScript and shell syntax, `git diff --check`, and heuristic secret/artifact
scans passed. The Python 3.14 run emitted one harmless pytest collection
warning for a helper class named `TestApp`. No commit, push or merge was made.

### 2026-11-30 — overnight continuation

Fixed the Textual reply-controls mount ordering and verified the response
lifecycle with headless Textual tests. A live local Textual client connected to
an isolated temporary web runtime, completed two Qwen3.5 4B synthetic turns,
rendered Play, Stop and Copy controls for both, retained follow-up continuity,
and deleted the temporary conversation.

Restarted the stale web backend after confirming no active turn. The current
checkout at `127.0.0.1:8765` now reports current runtime/source-build IDs,
portable brain and protected identity ready, and Whisper/Piper available. This
is software readiness only; owner-confirmed physical conversational audio is
still pending.

Portable storage now rejects a `BURITO_DATA_DIR` override outside the verified
brain mount when portable mode is selected. Synthetic tests explicitly select
standalone mode for local fixture directories. Arbitrary portable-mount
configuration remains unimplemented.

Ollama 0.40.18 benchmarked production Qwen3 8B at 8K/16K/32K, Qwen3.5 4B at
8K/16K/32K/64K, and Qwen3.5 9B at 8K/16K/32K using synthetic throughput and
exact-marker recall prompts. Candidates stayed isolated and production alias
was not changed. The 4B candidate was faster but rejected zero of three
unsupported project-detail prompts in its cognition evaluation. No candidate
was promoted. Short-run sampled GPU temperatures peaked at 85.1 C; this is not
a sustained thermal measurement.

The production-alias 3-trial synthetic cognition run measured creator/model/
profile 3/3 each, project recall 2/3, unsupported project-detail rejection 0/3,
short casual naturalness 1/3, and stock-closing avoidance 1/3. Qwen3.5 4B
scored 3/3 for naturalness/closing avoidance but also 0/3 for unsupported
detail rejection. Heuristic scoring and tiny samples limit these findings.

One temporary isolated greeting on the production alias used 3,396 aggregate
input tokens. Measured structured context sizes were 2,035 identity JSON bytes,
113 preference bytes, 4 owner-profile bytes, 35 conversation-reference bytes
and 38 transcript-history bytes. Static `instructions.md` is 6,384 bytes;
web-mode `agent.ts` sets `defaultTools: false`. Ollama 0.40.18 returns 404 for
`/api/tokenize`, so per-section token counts and the exact composition of the
earlier 4,011-token turn remain unknown. The interface reports available byte
groups and marks instruction/tool-schema counts as not itemized.

Full regression: managed Python 3.14, 218 passed; system Python 3.11, 201
passed and 17 skipped because optional Textual dependencies are not installed
there; Node, 26 passed; source integrity checked 182 files with zero failures.
Python compilation, shell syntax, `git diff --check`, and heuristic credential
scanning of 59 review candidates passed. Private `docs/RYOKU_ENVIRONMENT.md`
was excluded. No commits, pushes or merges were made. Off-machine backup stays
deferred; training was not run because there are zero approved examples.

### 2026-11-30 — TUI preview privacy handling

An initial screenshot attempt applied live runtime status through the TUI's
normal `_apply_runtime_status` method, which intentionally loads the latest
stored session. The resulting temporary preview therefore displayed existing
conversation text. The SVG and PNG were deleted immediately; no conversation
text was copied into source or documentation. This was an accidental read-only
exposure and is disclosed in `OVERNIGHT_ENGINEERING_REPORT.md`. A replacement
preview used only synthetic messages and status-only fields, without invoking
session loading. Future TUI screenshot checks should use a temporary runtime or
avoid the normal session-resume method.

Re-ran `academy.experiments.intent_classifier` as a bounded CPU synthetic
experiment: 40 training phrases, 20 held-out phrases, five classes, no random
seed (deterministic full-batch optimization). Rule baseline scored 0.900
accuracy / 0.8992 macro F1; logistic regression scored 0.900 / 0.8889. Runtime
was 1.618 s wall / 1.616 s CPU with reported 440,352 KiB process peak RSS. Two
held-out question examples were misclassified by the learned model. The
candidate remains isolated; no validation split existed and the model was not
deployed.

Session close verification: source integrity after the final report checked 183
files with zero failures; `git diff --check` passed. The candidate-only
credential scan covered 60 changed/untracked paths, excluded the private
Ryoku-environment document, and found no possible matches. Current runtime
remains ready at loopback; no experimental model is loaded. Session closed at
20:44 UTC without commit, push or merge.

### 2026-11-30 post-overnight continuation

Session termination review: the prior log records an intentional final close at
20:44 UTC, approximately 1h20m after its start and before its 6h maximum. No
context, usage-limit, tool, or runtime termination event is evidenced. Morning
owner audio acceptance results have not been received in this continuation.

Closed the preview data-exposure path: runtime status application is now
metadata-only; TUI app instances default to no personal-record access, and the
interactive launcher is the explicit opt-in. Session listing/resume/create,
memory and project read paths are guarded. Added a headless Textual test using a
synthetic backend that would return a private-session sentinel; it verifies
preview controls do not issue personal-record requests or render conversations.
No private record endpoint was queried in this continuation.

Added startup configuration for portable deployments using the paired
`BURITO_BRAIN_MOUNT` and `BURITO_BRAIN_UUID` environment variables. Missing
expected identity and symlink mount paths fail closed. Tests verify custom
configuration and missing identity behavior. Updated the intelligence report
with the full existing measured comparison and explicit “not measured” entries
for TTFT, total latency, reasoning and tool-selection accuracy. A separate
synthetic direct-model probe on Qwen3.5 4B passed the missing-detail prompt in
3/3 trials only when the prompt explicitly stated the absent fields; it bypassed
the full retrieval runtime. The application score remains 0/3 and the exact
application failure cause remains unresolved.

Focused results: TUI 19/19 and brain configuration 7/7. Full reruns passed:
Python 3.14, 223/223; Python 3.11, 204 passed and 19 skipped because its
environment lacks the optional Textual dependencies; Node, 26/26; source
integrity, 183 files/0 failures. Python compilation, shell and JavaScript syntax,
and diff whitespace checks passed. A heuristic credential/artifact scan checked
61 changed/untracked candidates, excluded the private environment note, and
found no candidate secrets, databases, recordings or model artifacts.
Closed HTTP error response bodies in the TUI backend; a focused test passes
with `ResourceWarning` treated as an error, and the full rerun is warning-free.

The safe live status endpoint remains ready but serves source build
`e0f98d3a137ea26b`, while this checkout computes `75683c3d9aaf26f5`. It was not
restarted because that endpoint does not report whether a user turn is active.
No production conversation API was queried. A source-only recovery checkpoint
is stored under ignored `.tools/recovery/post-overnight-final/`; it is on the
same computer and is not an independent backup.

Reviewed known `/tmp/burito-*` benchmark/status artifacts for common
credential/email patterns without printing values; no markers were found.
Removed the remaining generated TUI PNG/SVG previews. The active runtime's
mode-0700 temporary Eve directory contains a mode-0600 runtime authentication
artifact; its value was not inspected and its directory was left intact while
the runtime is active. Pattern scanning is limited and cannot rule out all
personal text in arbitrary artifacts.

### 2026-11-30 — Phase 4B owner speech acceptance and release preparation

The owner physically confirmed that automatic conversational speech works on
the current web backend, build `9da23435db810501`. This acceptance applies to
the tested automatic spoken-reply flow only. It does not establish physical
TUI playback, physical microphone-to-speaker operation in this confirmation,
quantified human ASR accuracy, or every cancellation/device-failure case. The
earlier silent turn's precise root cause was not proven.

The release diff includes local Whisper/Piper integration and browser playback
diagnostics, protected application-level creator attribution, an experimental
Textual client and crash fixes, configurable fail-closed brain selection,
synthetic model/retrieval benchmarks, and isolated dataset/SFT research
scaffolding. The TUI is not physically accepted; arbitrary portable mount
behavior has not been host-verified; no production fine-tuning has occurred;
Qwen3 8B remains the production model. Candidate benchmark conclusions and
limitations are described in `INTELLIGENCE_ENGINEERING.md`.

Final automated checks: Python 3.14, 223 passed and 56 subtests; Python 3.11,
204 passed, 19 skipped and 56 subtests; Node, 27 passed; source integrity, 183
files with zero failures. The Python 3.11 skips are optional Textual tests
because Textual is installed only in the managed Python 3.14 environment.
Python compilation, JavaScript syntax, shell syntax, and `git diff --check`
passed. The 27th Node regression covers muted automatic-speech diagnostics.
Eve discovery and the final credential/private-artifact scan are recorded with
the release checkpoint after staging review.
