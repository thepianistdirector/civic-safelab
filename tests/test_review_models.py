"""Check the current family map consumed by CI, independently of historical reviews."""
import json
from pathlib import Path
import unittest


class ReviewModelTests(unittest.TestCase):
    def test_exact_review_model_inventory(self):
        path = Path(__file__).resolve().parents[1] / ".github/review-models.json"
        policy = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(policy["schemaVersion"], 1)
        self.assertEqual(policy["models"], {
            "claude-opus-5-5": "anthropic",
            "gpt-6.3-astra": "openai",
            "gemini-4-neon": "google",
            "gemini-4-neon-high": "google",
            "gemini-4-neon-medium": "google",
        })
