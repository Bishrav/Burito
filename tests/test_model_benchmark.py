import importlib.util
from pathlib import Path
import unittest


SPEC = importlib.util.spec_from_file_location(
    "benchmark_ollama", Path(__file__).resolve().parents[1] / "scripts/benchmark-ollama.py")
BENCHMARK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BENCHMARK)


class ModelBenchmarkTests(unittest.TestCase):
    def test_marker_recall_accepts_exact_and_reasoned_answer(self):
        self.assertTrue(BENCHMARK.recalls_marker(" Maple. ", "maple"))
        self.assertTrue(BENCHMARK.recalls_marker('The code word is "maple".', "maple"))
        self.assertTrue(BENCHMARK.recalls_marker('Find the code word "maple".', "maple"))

    def test_marker_recall_rejects_wrong_or_incomplete_answer(self):
        self.assertFalse(BENCHMARK.recalls_marker("The code word is oak.", "maple"))
        self.assertFalse(BENCHMARK.recalls_marker("The code word is", "maple"))


if __name__ == "__main__":
    unittest.main()
