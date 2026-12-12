"""Check the current family map consumed by CI, independently of historical reviews."""
import json
from pathlib import Path
import unittest


class ReviewModelTests(unittest.TestCase):
    def test_exact_openai_identity(self):
        path = Path(__file__).resolve().parents[1] / ".github/review-models.json"
        policy = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(policy["schemaVersion"], 1)
        models = policy["models"]
        self.assertEqual({key for key, family in models.items() if family == "openai"},
                         {"gpt-6.3-astra"})
        for alias in ("gpt-6.2-astra", "gpt", "GPT", "gpt-6.3", "gpt-6.3-astra-high"):
            self.assertNotIn(alias, models)
        self.assertEqual(models["claude-opus-5-5"], "anthropic")
        for key in ("gemini-4-neon", "gemini-4-neon-high", "gemini-4-neon-medium"):
            self.assertEqual(models[key], "google")
