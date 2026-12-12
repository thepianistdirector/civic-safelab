"""Hand-counted fictional obligations. No addresses, callers or incident records."""
import copy
import unittest

from civic_review.ledger import compare, fixture, measure, validate


def cell(result, plan="B", service="FIRE"):
    return next(row for row in result["plans"][plan]["groups"]
                if (row["district"], row["service"], row["call"]) ==
                ("STATION", service, "UNABLE"))


class LedgerTests(unittest.TestCase):
    def test_faster_answered_mean_can_hide_unmet_need(self):
        result = compare()
        a, b = cell(result, "A"), cell(result)
        self.assertEqual((a["mean_minutes"], b["mean_minutes"]), (20.75, 18))
        self.assertEqual((a["served_p90"], b["served_p90"]), (29, 24))
        self.assertEqual((a["need_p90"], b["need_p90"]), (29, "UNREACHED"))
        self.assertEqual((b["needed"], b["qualified"], b["unserved"]), (40, 30, 10))
        self.assertEqual(b["unserved_share"], 0.25)
        self.assertEqual(b["accountability"], "UNASSIGNED")
        self.assertEqual(cell(result, service="MEDICAL")["unserved"], 0)
        self.assertEqual(result["plans"]["B"]["totals"]["unserved"], 10)
        self.assertEqual(len(result["plans"]["C"]["groups"]), 8)
        self.assertGreater(cell(result, "C")["privacy_objections"], a["privacy_objections"])

    def test_acknowledgement_never_earns_credit(self):
        row = fixture()["plans"]["B"]["groups"][0]
        row.update(waits=[], unserved=40, unassigned=40, acknowledged=40)
        report = measure(row)
        self.assertEqual(report["qualified"], 0)
        self.assertEqual(report["served_p90"], "UNKNOWN")
        self.assertEqual(report["need_p90"], "UNREACHED")
        self.assertEqual(report["mean_minutes"], "UNKNOWN")

    def test_unknown_time_is_not_zero_or_unserved(self):
        result = cell(compare("incomplete"))
        self.assertEqual((result["untimed"], result["unknown"], result["unserved"]), (5, 5, 10))
        self.assertEqual(result["qualified"], 25)
        self.assertEqual(result["mean_minutes"], "UNKNOWN")
        self.assertEqual(result["served_p90"], "UNKNOWN")
        self.assertEqual(result["need_p90"], "UNREACHED")
        self.assertEqual(result["timed"], 20)

    def test_quantile_boundary_and_empty_exposure(self):
        row = fixture()["plans"]["A"]["groups"][0]
        row.update(waits=[[5, 35], [60, 1]], unserved=4)
        self.assertEqual(measure(row)["need_p90"], 60)
        row.update(waits=[], needed=0, acknowledged=0, unserved=0, false_referrals=0,
                   privacy_objections=0, harms=0)
        self.assertEqual(measure(row)["unserved_share"], "UNKNOWN")
        self.assertEqual(measure(row)["need_p90"], "UNKNOWN")

    def test_reject_bad_comparisons_and_prohibited_fields(self):
        for patch in ({"actor_id": "secret"}, {"district": "secret"}, {"location": "secret"},
                      {"waits": [[1, True]]}, {"waits": [{"id": "secret"}]},
                      {"waits": [[12, 10], [12, 30]]}, {"waits": [[10000, 40]]},
                      {"unserved": -1}, {"needed": True}, {"unknown": 1},
                      {"unassigned": 1}, {"acknowledged": 41}, {"call": ["UNABLE"]}):
            data = fixture()
            data["plans"]["A"]["groups"][0].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError) as error:
                validate(data)
            self.assertNotIn("secret", str(error.exception))
        for patch in ({"budget": 101}, {"budget": True}, {"groups": []}, {"device": 1}):
            data = fixture()
            data["plans"]["B"].update(patch)
            with self.assertRaises(ValueError):
                validate(data)

    def test_no_invented_or_lost_obligations(self):
        data = fixture()
        for patch in ({"needed": 41, "unserved": 1}, {"district": "MARKET"}):
            bad = copy.deepcopy(data)
            bad["plans"]["A"]["groups"][0].update(patch)
            with self.assertRaises(ValueError):
                validate(bad)
        with self.assertRaises(ValueError):
            compare("https://example.invalid")

    def test_replay(self):
        self.assertEqual(compare(), compare())
        self.assertNotEqual(compare()["digest"], compare("incomplete")["digest"])

    def test_reachable_coverage_with_one_missing_timestamp(self):
        row = fixture()["plans"]["A"]["groups"][0]
        row.update(waits=[[12, 39]], untimed=1)
        result = measure(row)
        self.assertEqual((result["qualified"], result["unserved"], result["unknown"]), (40, 0, 0))
        for metric in ("mean_minutes", "served_p90", "need_p90"):
            self.assertEqual(result[metric], "UNKNOWN")
