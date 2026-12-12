import copy
import unittest

from civic_review.appeals import challenge, current, decide, new, preview, suggest


class AppealTests(unittest.TestCase):
    def test_wrong_recommendation_and_objection(self):
        review = challenge()
        self.assertEqual(review["flawed_suggestion"]["plan"], "B")
        self.assertEqual(review["flawed_suggestion"]["mean_minutes"], 18)
        self.assertEqual(review["evidence"]["gap"], 10)
        self.assertEqual(review["evidence"]["other_obligation"], "FULFILLED")
        self.assertEqual(review["evidence"]["unmet_range"], [10, 10])
        self.assertEqual(review["evidence"]["privacy_objections_C"], 4)
        self.assertEqual(review["evidence"]["coarse_finding"], "INSUFFICIENT EVIDENCE")
        self.assertEqual(review["outcome"], "OPEN")
        self.assertEqual(challenge("incomplete")["flawed_suggestion"]["plan"], "ABSTAIN")

    def test_human_review_and_recovery_never_rewrite_history(self):
        docket = new()
        proposal = suggest(docket)
        self.assertEqual(current(docket)["disposition"], "OPEN")
        self.assertEqual(preview(docket, proposal)["disposition"], ["OPEN", "UPHOLD_APPEAL"])
        with self.assertRaises(ValueError):
            decide(docket, proposal, confirm=False)
        final = decide(docket, proposal, confirm=True)
        self.assertEqual(current(final)["disposition"], "UPHOLD_APPEAL")
        self.assertEqual(current(final)["remedy"], "REQUIRE_ACCOUNTABILITY")
        self.assertEqual(current(docket)["disposition"], "OPEN")
        restore = suggest(final, "RESTORE")
        reverted = decide(final, restore, confirm=True)
        self.assertEqual(len(reverted["history"]), 2)
        self.assertEqual(current(reverted), current(docket))
        with self.assertRaisesRegex(ValueError, "stale"):
            preview(reverted, proposal)

    def test_keep_manual_edit_and_reject_stale_or_wrong_case(self):
        start = new()
        proposal = suggest(start)
        edited = decide(start, suggest(start, "TEXT_ONLY"), confirm=True)
        with self.assertRaisesRegex(ValueError, "stale"):
            decide(edited, proposal, confirm=True)
        with self.assertRaises(ValueError):
            preview(new("incomplete"), proposal)
        revised = decide(edited, suggest(edited), confirm=True)
        self.assertEqual(current(revised)["format"], "TEXT_ONLY")
        self.assertEqual(current(revised)["disposition"], "UPHOLD_APPEAL")

    def test_incomplete_has_a_distinct_path(self):
        d = new("incomplete")
        self.assertEqual(current(decide(d, suggest(d), confirm=True))["disposition"],
                         "DEFER_FOR_EVIDENCE")
        self.assertEqual(challenge("incomplete")["evidence"]["unmet_range"], [10, 15])

    def test_reject_invalid_history_and_unauthorized_actions(self):
        d = new()
        for patch in ({"change": "APPROVE_B"}, {"id": "secret"}, {"change": []},
                      {"version": True}, {"change": "RESTORE"}):
            with self.assertRaises(ValueError):
                preview(d, {**suggest(d), **patch})
        for patch in ({"history": ["secret"]}, {"history": ["RESTORE"]},
                      {"history": ["TEXT_ONLY"] * 1000}, {"case": []}, {"extra": True}):
            with self.assertRaises(ValueError):
                current({**d, **patch})
        unchanged = copy.deepcopy(d)
        with self.assertRaises(ValueError):
            decide(d, suggest(d), confirm=1)
        self.assertEqual(d, unchanged)
