"""Validate and split explicitly sourced, approved synthetic SFT examples."""

import hashlib
import json
import os
import random
import re
from pathlib import Path


SECRET_PATTERNS = (
    re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b"),
    re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"/home/[^/\s]+"),
)


def normalize(text):
    return " ".join(text.casefold().split())


def digest(example):
    content = "\n".join(f"{message['role']}:{normalize(message['content'])}"
                        for message in example["messages"])
    return hashlib.sha256(content.encode()).hexdigest()


def read_jsonl(path):
    rows = []
    seen_ids, seen_content = set(), set()
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"Line {number}: invalid JSON: {error.msg}") from error
        if not isinstance(row, dict):
            raise ValueError(f"Line {number}: each sample must be an object.")
        required = {"id", "group_id", "category", "source", "license", "consent", "messages"}
        if required - row.keys():
            raise ValueError(f"Line {number}: missing {', '.join(sorted(required - row.keys()))}.")
        if not all(isinstance(row[key], str) and row[key].strip()
                   for key in ("id", "group_id", "category", "source", "license")):
            raise ValueError(f"Line {number}: identifiers, category, provenance and license must be nonempty strings.")
        if row["consent"] is not True:
            raise ValueError(f"Line {number}: training consent must be explicitly true.")
        messages = row["messages"]
        if not isinstance(messages, list) or len(messages) < 2:
            raise ValueError(f"Line {number}: include at least one user and one assistant message.")
        if any(not isinstance(item, dict) or item.get("role") not in {"system", "user", "assistant"}
               or not isinstance(item.get("content"), str) or not item["content"].strip()
               for item in messages):
            raise ValueError(f"Line {number}: messages need valid roles and nonempty text content.")
        roles = [item["role"] for item in messages]
        if "user" not in roles or roles[-1] != "assistant":
            raise ValueError(f"Line {number}: a user turn and assistant target are required.")
        material = "\n".join(item["content"] for item in messages)
        if any(pattern.search(material) for pattern in SECRET_PATTERNS):
            raise ValueError(f"Line {number}: possible secret, email address or private home path found.")
        if row["id"] in seen_ids or digest(row) in seen_content:
            raise ValueError(f"Line {number}: duplicate id or normalized conversation content.")
        seen_ids.add(row["id"])
        seen_content.add(digest(row))
        rows.append(row)
    if not rows:
        raise ValueError("Dataset is empty.")
    return rows


def split_groups(rows, seed=20261130, train=0.8, validation=0.1):
    if not 0 < train < 1 or not 0 < validation < 1 or train + validation >= 1:
        raise ValueError("Train and validation fractions must be positive and sum to less than one.")
    groups = sorted({row["group_id"] for row in rows})
    if len(groups) < 3:
        raise ValueError("At least three independent groups are required for train, validation and test splits.")
    random.Random(seed).shuffle(groups)
    n_train = min(len(groups) - 2, max(1, int(len(groups) * train)))
    n_validation = min(len(groups) - n_train - 1, max(1, int(len(groups) * validation)))
    assignment = {group: "train" for group in groups[:n_train]}
    assignment.update({group: "validation" for group in groups[n_train:n_train + n_validation]})
    assignment.update({group: "test" for group in groups[n_train + n_validation:]})
    return [{**row, "split": assignment[row["group_id"]]} for row in rows]


def write_jsonl(rows, path):
    target = Path(path)
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(target, flags, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
