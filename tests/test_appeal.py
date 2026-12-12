import copy
import unittest

from civic_review.appeals import challenge, current, decide, new, preview, suggest


def accept(docket, proposal):
    return decide(docket, proposal, confirm=preview(docket, proposal)["confirmation"])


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
        self.assertEqual(preview(docket, proposal)["changes"]["disposition"], ["OPEN", "UPHOLD_APPEAL"])
        with self.assertRaises(ValueError):
            decide(docket, proposal, confirm=False)
        final = accept(docket, proposal)
        self.assertEqual(current(final)["disposition"], "UPHOLD_APPEAL")
        self.assertEqual(current(final)["remedy"], "REQUIRE_ACCOUNTABILITY")
        self.assertEqual(current(docket)["disposition"], "OPEN")
        restore = suggest(final, "RESTORE")
        reverted = accept(final, restore)
        self.assertEqual(len(reverted["history"]), 2)
        self.assertEqual(current(reverted), current(docket))
        with self.assertRaisesRegex(ValueError, "stale"):
            preview(reverted, proposal)

    def test_keep_manual_edit_and_reject_stale_or_wrong_case(self):
        start = new()
        proposal = suggest(start)
        edited = accept(start, suggest(start, "TEXT_ONLY"))
        with self.assertRaisesRegex(ValueError, "stale"):
            accept(edited, proposal)
        with self.assertRaises(ValueError):
            preview(new("incomplete"), proposal)
        revised = accept(edited, suggest(edited))
        self.assertEqual(current(revised)["format"], "TEXT_ONLY")
        self.assertEqual(current(revised)["disposition"], "UPHOLD_APPEAL")

    def test_incomplete_has_a_distinct_path(self):
        d = new("incomplete")
        self.assertEqual(current(accept(d, suggest(d)))["disposition"],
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

    def test_preview_binds_exact_action_and_undo_destination(self):
        d = dict(new(), history=["UPHOLD", "DEFER"])
        proposal = suggest(d, "UPHOLD")
        raised = preview(d, proposal)
        restored = preview(d, suggest(d, "RESTORE"))
        self.assertNotEqual(raised, restored)
        self.assertEqual(raised["changes"], restored["changes"])
        self.assertEqual(raised["revision"], 2)
        self.assertEqual(raised["action"], "UPHOLD")
        self.assertEqual(raised["undo_to"]["disposition"], "DEFER_FOR_EVIDENCE")
        self.assertEqual(restored["undo_to"]["disposition"], "OPEN")
        proposal["change"] = "PRIVACY"
        for token in (True, raised["confirmation"], restored["confirmation"]):
            with self.assertRaises(ValueError):
                decide(d, proposal, confirm=token)

    def test_reserve_recovery_and_stop_suggesting_current_state(self):
        self.assertIsNone(suggest(dict(new(), history=["UPHOLD"])))
        d = dict(new(), history=["UPHOLD", "RESTORE"] * 31)
        last = accept(d, suggest(d))
        with self.assertRaises(ValueError):
            suggest(last, "PRIVACY")
        closed = accept(last, suggest(last, "RESTORE"))
        self.assertEqual(len(closed["history"]), 64)
        self.assertEqual(current(closed), current(new()))
        self.assertIsNone(suggest(closed))

    def test_known_gaps_and_unknown_outcomes_are_distinct(self):
        from unittest.mock import patch
        from civic_review.ledger import fixture
        for unmet, unknown, expected in [(3, 0, "UNMET(3)"), (0, 3, "UNKNOWN(3)"),
                                         (2, 1, "UNMET(2), UNKNOWN(1)")]:
            data = fixture()
            other = next(row for row in data["plans"]["B"]["groups"]
                         if (row["district"], row["service"], row["call"]) ==
                         ("STATION", "MEDICAL", "UNABLE"))
            other.update(unserved=unmet, unassigned=unmet, unknown=unknown,
                         waits=[[8, 27], [14, 10]])
            with patch("civic_review.ledger.fixture", return_value=data):
                self.assertEqual(challenge()["evidence"]["other_obligation"], expected)
