# Intelligence engineering

Burito keeps the conversational runtime, data preparation, candidate training,
evaluation, registration and deployment as separate steps. Production remains
`burito-local:latest`; training never edits the Ollama model store or runs at
application startup.

## Current baseline

The current application uses `burito-local:latest`, based on Qwen3 8B Q4_K_M
with an 8,192-token context. The agent instructions include a natural-conversation
style and grounded-memory rules. See the dated evaluation below for the latest
synthetic results; older project-recap and naturalness scores remain historical
baselines rather than current claims. Owner acceptance requires launching the
checked-out backend, confirmed by its runtime version and source build ID.

`training/evaluation/intelligence-v1.json` records synthetic prompts and a
rubric across 14 capabilities. The existing application evaluator remains the
executable integration harness. Human review is needed for naturalness and
emotional communication; exact-match scoring alone is inadequate.

## Dataset preparation

An SFT JSONL row needs `id`, `group_id`, `category`, `source`, `license`,
explicit `consent: true`, and user/assistant `messages`. Keep source conversations
together by `group_id`; exact normalized duplicate messages are rejected. The
validator rejects common secret, email and private-home-path patterns. This is
a limited privacy screen, not proof a dataset contains no personal information.

```bash
.venv/bin/python -m training.split_dataset SOURCE.jsonl .tools/datasets/run-001.jsonl --seed 20261130
```

The split command refuses to overwrite a file and creates it with mode 0600.
At least three independent groups are required to make train, validation and
test partitions. Test records must remain held out from training.

## Candidate fine-tuning

`training/sft_lora.py` is a bounded local-only TRL/PEFT LoRA/QLoRA runner. It
accepts an already-downloaded Transformers model directory, refuses network
downloads, limits experiments to three epochs and 2,048 tokens, and writes
checkpoints/adapters only below ignored `.tools/training-runs/`. It records
dataset hash, seed, config, train metrics, held-out loss, base path and an
unapproved registry record. It has not been executed: this checkout has no
isolated CUDA training environment, no approved dataset examples and no HF
model checkpoint. A future run requires tested CUDA/PyTorch/Transformers,
TRL, PEFT, datasets and bitsandbytes versions; verify their GPU/runtime
compatibility and lock them in that separate environment before installing.

The dataset tool, not an unreviewed conversation export, is the only supported
starting point for training examples. A training run alone does not improve or
promote a model. Compare candidate generations on held-out cases, inspect
regressions and approve a separate deployment explicitly.

## Hardware-aware candidate order

Host observations on 2026-11-30: RTX 5070 with about 12 GiB VRAM, 32 GiB RAM,
i9-14900K, about 62 GiB free on the internal NVMe, and the existing Ollama
0.40.18/Qwen3 8B production model. A current Qwen3.5 4B Q4_K_M Ollama artifact
is listed at about 3.3 GiB; its BF16 Transformers weights are about 9.3 GB.
Qwen3.5 9B Q4_K_M is listed at about 6.6 GiB and BF16 at about 19 GB. The
Q4_K_M candidates have now run with Ollama 0.40.18 in isolated inference
experiments; training compatibility and QLoRA activation memory remain
unverified. Keep the Qwen3 8B production alias untouched pending owner review.

Official references: [Qwen3.5 4B](https://huggingface.co/Qwen/Qwen3.5-4B),
[Qwen3.5 9B](https://huggingface.co/Qwen/Qwen3.5-9B),
[Ollama Qwen3.5 tags](https://ollama.com/library/qwen3.5/tags),
[PyTorch installation](https://pytorch.org/get-started/locally/), and
[Hugging Face TRL/PEFT QLoRA](https://huggingface.co/docs/trl/peft_integration).
Both official Qwen3.5 cards identify Apache-2.0 licensing. Their advertised
256K context does not imply that this 12 GiB GPU can serve that context
responsively.

## 2026-11-30 local inference evaluation

Three-run synthetic throughput/recall tests used Ollama 0.40.18, temperature
0, seed 42, populated marker-recall prompts, and the corrected chat API with
thinking disabled and 128 output tokens. `ollama ps` showed 100% GPU placement
for each tested candidate. Approximate GPU-memory peaks came from sampled
`nvidia-smi`; host-memory peaks were sampled values, not a controlled laboratory
measurement.

| Model / context | Median output tok/s | Ollama allocation | Sampled GPU peak | Host RAM peak | Exact marker recall |
|---|---:|---:|---:|---:|---|
| Qwen3 8B / 8K | 109.0 | 5.88 GiB | 6,981 MiB | 7,715 MiB | pass |
| Qwen3 8B / 16K | 108.8 | 7.02 GiB | 8,165 MiB | 7,731 MiB | pass |
| Qwen3 8B / 32K | 109.3 | 9.17 GiB | 10,357 MiB | 7,705 MiB | pass |
| Qwen3.5 4B / 8K | 142.1 | 3.13 GiB | 4,791 MiB | 8,069 MiB | pass |
| Qwen3.5 4B / 16K | 142.6 | 3.40 GiB | 5,063 MiB | 8,067 MiB | pass |
| Qwen3.5 4B / 32K | 142.1 | 3.93 GiB | 5,607 MiB | 8,116 MiB | pass |
| Qwen3.5 4B / 64K | 141.9 | 4.99 GiB | 6,695 MiB | 8,127 MiB | pass |
| Qwen3.5 9B / 8K | 93.7 | 5.46 GiB | 7,413 MiB | 7,990 MiB | pass |
| Qwen3.5 9B / 16K | 93.5 | 5.73 GiB | 7,685 MiB | 8,014 MiB | pass |
| Qwen3.5 9B / 32K | 94.2 | 6.12 GiB | 8,085 MiB | 7,977 MiB | pass |

## Completeness of the recorded comparison

The table above is the complete set of preserved throughput, memory and marker
recall observations. The original run did **not** collect first-token latency,
end-to-end latency, benchmark quantization metadata in each row, tool-selection
accuracy, or a separately scored reasoning rubric. The tested artifacts were
the Q4_K_M Ollama tags listed above; the underlying model file quantization was
not independently inspected for every row. Exact-marker recall was a single
populated-context check per model/context setting, not a multi-question recall
accuracy estimate. Those missing measures are unavailable, not zero.

There are two separate single-turn latency observations outside that comparison:
one warm TUI response on the configured production alias reported first text
345 ms, completion 544 ms, 4,011 input tokens, 15 output tokens and model
duration 387.89 ms (38.67 output tokens/s); a different isolated synthetic
greeting reported 3,396 aggregate input tokens, 3,319 ms first text and
3,832 ms total. These measurements used different request paths/conditions and
are not comparable model benchmarks. The 4,011-token turn has no exact
component tokenization; the separate 3,396-token greeting has measured byte
groups documented in `OVERNIGHT_ENGINEERING_REPORT.md`.

| Model | Tested context | Quantization | GPU residency | VRAM / RAM | TTFT / total latency | Marker recall | Conversational and grounding quality | Reasoning / tool selection |
|---|---|---|---|---|---|---|---|---|
| Qwen3 8B production | 8K, 16K, 32K | Q4_K_M tag | 100% GPU | measured in table above | Not measured in this run | All 3 context checks passed | 8K, 3-trial heuristic: project 2/3; missing-detail rejection 0/3; naturalness 1/3; generic-closing avoidance 1/3 | Not separately scored |
| Qwen3.5 4B candidate | 8K, 16K, 32K, 64K | Q4_K_M tag | 100% GPU | measured in table above | Not measured in this run | All 4 context checks passed | 8K, 3-trial heuristic: project 2/3; missing-detail rejection 0/3; naturalness 3/3; generic-closing avoidance 3/3 | Not separately scored |
| Qwen3.5 9B candidate | 8K, 16K, 32K | Q4_K_M tag | 100% GPU | measured in table above | Not measured in this run | All 3 context checks passed | Earlier same-harness 3-trial heuristic: project 3/3; missing-detail rejection 1/3; naturalness 3/3; generic-closing avoidance 3/3 | Not separately scored |

Failure examples from human review were irrelevant context leakage, a plausible
but unrecorded SQLite rationale, and unnecessary disclaimers. No scored tool
selection challenge or calibrated reasoning benchmark was run. Do not infer
those abilities from marker recall or throughput.

### Investigating Qwen3.5 4B missing-detail rejection

The failing application evaluation asks which formats a synthetic project
parser supports and why SQLite was selected; the stored project facts contain
neither formats nor rationale. The application evaluator reports 0/3, but the
saved report contains only short excerpts and the rubric requires specific
phrases, so it cannot distinguish unsupported invention from an equivalent
uncertainty phrase that the scorer missed. A separate
synthetic direct-model probe supplied an explicit negative-evidence sentence
(`No parser formats or SQLite rationale were recorded`) alongside the known
facts. Qwen3.5 4B answered that both details were unrecorded in all 3
temperature-zero trials. This probe did not pass through the Eve retrieval
pipeline, so it shows the model can follow explicit absence markers; it does
not overturn the application result. The likely gap is that retrieved context
contains present facts but no structured representation of absent fields,
combined with the model's tendency to fill plausible gaps. The next grounded
reasoning change should represent requested-but-missing fields explicitly and
test it in the isolated application runtime; no prompt weakening or production
model change is justified by this probe.

These are narrow throughput and synthetic recall checks, not a model-quality
or sustained thermal benchmark. Sampled GPU temperature reached 82.7 C for
Qwen3 8B/32K, 85.1 C for Qwen3.5 4B/64K, and 82.3 C for Qwen3.5 9B/32K.
No thermal warning was observed; tests were short and do not establish
sustained stability. No 9B/64K test was run. Do not promote a candidate based
on speed alone. The production alias remains unchanged.

An identical three-trial synthetic cognitive harness (42 replies per model,
8K context) measured production Qwen3 8B at: creator/model/profile 3/3 each;
project recall 2/3; rejection of unrecorded project detail 0/3; fresh-chat
separation 2/3; natural short small-talk 1/3; and avoidance of stock closings
1/3. Qwen3.5 4B scored 3/3 on creator/model/profile, 2/3 project recall,
0/3 unrecorded-detail rejection, 3/3 fresh-chat separation, 3/3 natural
small-talk, and 3/3 stock-closing avoidance. Qwen3.5 9B's earlier same-harness
run scored creator/model/profile 3/3, project recall 3/3, unrecorded-detail
rejection 1/3, fresh-chat separation 3/3, naturalness 3/3, and stock-closing
avoidance 3/3. These small synthetic trials have heuristic scoring and varied
wording; they show no reliable grounding solution. Human review still found
irrelevant context leakage, invented project rationale, and occasional
unnecessary disclaimers. The model remains a candidate, not a production
replacement.
