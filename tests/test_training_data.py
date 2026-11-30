import json
from pathlib import Path
import tempfile
import unittest

from training.data import read_jsonl, split_groups, write_jsonl


def sample(identifier, group=None, content=None):
    return {"id": identifier, "group_id": group or identifier, "category": "conversation",
            "source": "Burito synthetic fixture", "license": "CC0-1.0", "consent": True,
            "messages": [{"role": "user", "content": content or f"Question {identifier}?"},
                         {"role": "assistant", "content": f"Answer {identifier}."}]}


class TrainingDataTests(unittest.TestCase):
    def write(self, path, rows):
        path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")

    def test_requires_explicit_provenance_consent_and_chat_target(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.jsonl"
            row = sample("a")
            del row["consent"]
            self.write(path, [row])
            with self.assertRaisesRegex(ValueError, "missing consent"):
                read_jsonl(path)

    def test_rejects_private_markers_and_duplicate_content(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.jsonl"
            row = sample("a", content="Contact owner@example.com")
            self.write(path, [row])
            with self.assertRaisesRegex(ValueError, "possible secret"):
                read_jsonl(path)
            duplicate = sample("b", content="Question same")
            repeated = sample("c", content="  QUESTION   SAME ")
            duplicate["messages"][1]["content"] = repeated["messages"][1]["content"] = "Stable answer."
            self.write(path, [duplicate, repeated])
            with self.assertRaisesRegex(ValueError, "duplicate"):
                read_jsonl(path)

    def test_split_is_deterministic_and_keeps_groups_together(self):
        rows = [sample(f"{group}-{i}", group) for group in "abcdefghi" for i in range(2)]
        first, second = split_groups(rows, seed=12), split_groups(rows, seed=12)
        self.assertEqual(first, second)
        by_group = {}
        for row in first:
            by_group.setdefault(row["group_id"], set()).add(row["split"])
        self.assertTrue(all(len(splits) == 1 for splits in by_group.values()))
        self.assertEqual({row["split"] for row in first}, {"train", "validation", "test"})

    def test_writer_uses_private_exclusive_creation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "out.jsonl"
            write_jsonl([sample("a")], path)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                write_jsonl([sample("b")], path)

    def test_versioned_intelligence_suite_covers_requested_capabilities(self):
        suite = json.loads(Path("training/evaluation/intelligence-v1.json").read_text())
        categories = {case["id"] for case in suite["categories"]}
        self.assertEqual(len(suite["categories"]), 14)
        self.assertTrue({"natural_conversation", "context_retention", "technical_reasoning", "coding",
                         "mathematics", "project_grounding", "memory_retrieval", "identity",
                         "uncertainty", "hallucination_resistance"} <= categories)

    def test_split_rejects_too_few_independent_groups(self):
        with self.assertRaisesRegex(ValueError, "three independent groups"):
            split_groups([sample("a"), sample("b")])
        self.assertEqual({row["split"] for row in split_groups([sample("a"), sample("b"), sample("c")])},
                         {"train", "validation", "test"})


if __name__ == "__main__":
    unittest.main()
