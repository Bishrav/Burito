"""Run one isolated, local-only LoRA/QLoRA SFT candidate with TRL."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform

from training.data import read_jsonl

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / ".tools" / "training-runs"


def run(args):
    base = Path(args.base_model).expanduser().resolve(strict=True)
    if not base.is_dir():
        raise ValueError("Base model must be an existing local Transformers model directory; downloads are disabled.")
    if Path(args.output).name in {"", ".", ".."}:
        raise ValueError("Choose a new run name under .tools/training-runs.")
    RUNS.mkdir(mode=0o700, parents=True, exist_ok=True)
    if RUNS.is_symlink():
        raise ValueError("Training run directory must not be a symlink.")
    os.chmod(RUNS, 0o700)
    output = (RUNS / args.output).resolve()
    if output.parent != RUNS.resolve() or output.exists():
        raise ValueError("Run output must be a new direct child of .tools/training-runs.")
    rows = read_jsonl(args.dataset)
    splits = {name: [row for row in rows if row.get("split") == name]
              for name in ("train", "validation", "test")}
    if not splits["train"] or not splits["validation"] or not splits["test"]:
        raise ValueError("Dataset must contain nonempty train, validation and held-out test splits.")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, prepare_model_for_kbit_training
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        from trl import SFTConfig, SFTTrainer
    except ImportError as error:
        raise RuntimeError("Install a separately tested local PyTorch/Transformers/TRL/PEFT training environment first.") from error

    if not torch.cuda.is_available() and not args.allow_cpu:
        raise RuntimeError("CUDA is unavailable. Pass --allow-cpu only for a deliberately bounded CPU experiment.")
    use_cuda = torch.cuda.is_available()
    use_bf16 = use_cuda and torch.cuda.is_bf16_supported()
    os.mkdir(output, 0o700)
    quantization = None
    model_kwargs = {"local_files_only": True, "trust_remote_code": False}
    if args.qlora:
        if not use_cuda:
            raise RuntimeError("QLoRA requires a verified CUDA device in this pipeline.")
        quantization = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                          bnb_4bit_use_double_quant=True,
                                          bnb_4bit_compute_dtype=torch.bfloat16 if use_bf16 else torch.float16)
        model_kwargs.update(quantization_config=quantization, device_map="auto")
    tokenizer = AutoTokenizer.from_pretrained(base, local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(base, **model_kwargs)
    if args.qlora:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    adapter = LoraConfig(task_type="CAUSAL_LM", r=8, lora_alpha=16, lora_dropout=0.05,
                         target_modules="all-linear", bias="none")
    config = SFTConfig(output_dir=str(output / "checkpoints"), num_train_epochs=args.epochs,
                       max_length=args.max_length, per_device_train_batch_size=1,
                       per_device_eval_batch_size=1, gradient_accumulation_steps=8,
                       learning_rate=1e-4, logging_steps=1, eval_strategy="epoch",
                       save_strategy="epoch", save_total_limit=2, report_to="none",
                       seed=args.seed, data_seed=args.seed, gradient_checkpointing=True,
                       bf16=use_bf16, fp16=use_cuda and not use_bf16)
    trainer = SFTTrainer(
        model=model,
        args=config,
        train_dataset=Dataset.from_list([{"messages": row["messages"]} for row in splits["train"]]),
        eval_dataset=Dataset.from_list([{"messages": row["messages"]} for row in splits["validation"]]),
        processing_class=tokenizer,
        peft_config=adapter,
    )
    if use_cuda:
        torch.cuda.reset_peak_memory_stats()
    result = trainer.train(resume_from_checkpoint=args.resume)
    test_metrics = trainer.evaluate(
        Dataset.from_list([{"messages": row["messages"]} for row in splits["test"]]),
        metric_key_prefix="heldout",
    )
    adapter_dir = output / "adapter"
    trainer.save_model(str(adapter_dir))
    tokenizer.save_pretrained(adapter_dir)
    dataset_hash = hashlib.sha256(Path(args.dataset).read_bytes()).hexdigest()
    registry = {
        "schema_version": 1,
        "candidate": output.name,
        "base_model_path": str(base),
        "dataset_path": str(Path(args.dataset).resolve()),
        "dataset_sha256": dataset_hash,
        "dataset_version": args.dataset_version,
        "license": args.license,
        "seed": args.seed,
        "configuration": {"epochs": args.epochs, "max_length": args.max_length,
                          "quantization": "QLoRA NF4" if args.qlora else "LoRA"},
        "python": platform.python_version(), "torch": torch.__version__,
        "device": torch.cuda.get_device_name(0) if use_cuda else "CPU",
        "peak_cuda_allocated_bytes": torch.cuda.max_memory_allocated() if use_cuda else None,
        "peak_cuda_reserved_bytes": torch.cuda.max_memory_reserved() if use_cuda else None,
        "training_metrics": result.metrics, "heldout_metrics": test_metrics,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "production_approved": False,
    }
    registry_path = output / "registry.json"
    registry_path.write_text(json.dumps(registry, indent=2, default=str) + "\n", encoding="utf-8")
    os.chmod(registry_path, 0o600)
    print(json.dumps(registry, indent=2, default=str))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-model", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--dataset-version", required=True)
    parser.add_argument("--license", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--seed", type=int, default=20261130)
    parser.add_argument("--epochs", type=float, default=1)
    parser.add_argument("--max-length", type=int, default=1024)
    parser.add_argument("--qlora", action="store_true")
    parser.add_argument("--allow-cpu", action="store_true")
    parser.add_argument("--resume")
    args = parser.parse_args()
    if not 0 < args.epochs <= 3 or not 128 <= args.max_length <= 2048:
        parser.error("Pilot limits are at most 3 epochs and 2,048 tokens per sample.")
    try:
        run(args)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(2, f"Training stopped safely: {error}\n")


if __name__ == "__main__":
    main()
