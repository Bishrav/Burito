import unittest

from scripts.benchmark_synthetic_asr import DECODERS, UTTERANCES, _metrics


class SyntheticAsrBenchmarkTests(unittest.TestCase):
    def test_corpus_is_fixed_diverse_and_has_thirty_unique_utterances(self):
        self.assertEqual(len(UTTERANCES), 30)
        self.assertEqual(len({text for _, text in UTTERANCES}), 30)
        self.assertGreaterEqual(len({category for category, _ in UTTERANCES}), 6)
        self.assertTrue(all("Bishrav" not in text and "AirPods" not in text
                            for _, text in UTTERANCES))

    def test_decoder_profiles_do_not_use_expected_text_prompts(self):
        self.assertEqual(set(DECODERS), {"en_default", "en_no_fallback", "en_greedy", "auto_default"})
        self.assertTrue(all("--prompt" not in options and "-p" not in options
                            for options in DECODERS.values()))

    def test_metrics_aggregate_word_and_character_errors(self):
        rows = [{"word_errors": 1, "reference_words": 4, "character_errors": 2,
                 "reference_characters": 8, "latency": 2.0, "rtf": 0.5,
                 "route_latency": 2.2, "route_rtf": 0.55, "cpu": 1.0}]
        result = _metrics(rows)
        self.assertEqual((result["wer"], result["cer"]), (0.25, 0.25))
        self.assertEqual(result["median_latency_seconds"], 2.0)


if __name__ == "__main__":
    unittest.main()
