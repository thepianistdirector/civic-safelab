"""Exercise the default-branch reader without network access or real votes."""
import copy
import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import review_comments as reader
from tools import review_bound as gate

ROOT = Path(__file__).resolve().parents[1]
MODELS = json.loads((ROOT / ".github/review-models.json").read_text())["models"]
OPUS, ASTRA, NEON = "claude-opus-5-5", "gpt-6.3-astra", "gemini-4-neon"
OWNER = dict(id=17, login="owner", type="User")
BODY = f"Built-by: {ASTRA}\nBuilt-by-effort: high\n"
TARGET = "a" * 40


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def comment(i, row):
    return dict(user=OWNER.copy(), id=i, created_at="2026-12-01", updated_at="2026-12-01",
                body="<!-- review-bound v1 -->\n```json\n" + json.dumps(row) + "\n```")


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.archive = json.loads((ROOT / ".github/grouped-reviews.json").read_text())
        # Fixture pins live only for this test. The sealed archive has no body hashes.
        self.pins = {}
        fixture = patch.object(reader, "CORRECTION_BODIES", self.pins, create=True)
        fixture.start()
        self.addCleanup(fixture.stop)
        self.setup_case(20)

    def setup_case(self, n):
        self.pin = pin = self.archive["pulls"][str(n)]
        self.live = dict(pr=n, head=pin["candidate"], base=TARGET, mergeBase=pin["base"],
                         authorId=17, target="main", policy=TARGET, ci=950)
        self.base = dict(head_sha=pin["candidate"], base_sha=pin["base"], round=3,
                         author_model=ASTRA, author_effort="high", pr_body_sha256=digest(BODY))
        self.final = dict(self.base, kind="grouped_review", verdict="RECORDED",
                          repo=gate.REPO, pull_number=n, target_sha=TARGET,
                          mode="neon-quota-outage", evidence_sha256=pin["digest"],
                          quota_evidence_sha256=self.archive["quotaEvidence"])
        self.pr = dict(user=OWNER.copy(), body=BODY)
        self.api = {}
        self.rows = []
        fixed = pin["reviewed"] != pin["candidate"]
        steps = []
        for i in ([1, 2, 3] if fixed else [3]):
            head, tech, extra = reader.rounds(n, pin)[i-1]
            if fixed:
                self.pins[n, i, head] = digest(BODY)
            base = pin["base"] if head == pin["reviewed"] else str(i) * 40
            self.api[f"compare/{TARGET}...{head}"] = {"merge_base_commit": {"sha": base}}
            if steps:
                before = steps[-1]["head_sha"]
                self.api[f"compare/{before}...{head}"] = {"merge_base_commit": {"sha": before}}
            steps.append(dict(round=i, head_sha=head, base_sha=base,
                              technical=len(self.rows)+1, supplementary=len(self.rows)+2))
            for key, model, verdict in (("opus", OPUS, tech), ("astra", ASTRA, extra)):
                self.rows.append(dict(self.base, head_sha=head, base_sha=base, round=i,
                                      reviewer_model=model, effort="high", verdict=verdict,
                                      findings=[] if verdict in ("APPROVE", "CLEAR") else ["F"],
                                      review_id=self.archive["sources"][str(i)][key],
                                      evidence_sha256=pin["digest"]))
        if fixed:
            parent = pin["reviewed"]
            self.final.update(kind="builder_correction", verdict="BUILDER_FIXED", rounds=steps,
                              reviewed_parent=parent, check_run_id=950, checks="unit suite",
                              fixes=[dict(id="F", finding="missing range", correction="bound both",
                                          test="python3 -m unittest", before="FAIL", after="PASS")],
                              before=dict(sha=parent, outcome="FAIL", evidence=digest("before")),
                              after=dict(sha=pin["candidate"], outcome="PASS", evidence=digest("after")))
            self.api["commits/" + pin["candidate"]] = dict(sha=pin["candidate"], parents=[dict(sha=parent)])
            self.api["actions/runs/950"] = dict(id=950, event="pull_request", status="completed",
                conclusion="success", path=".github/workflows/ci.yml", head_sha=pin["candidate"],
                repository={"full_name": gate.REPO}, head_repository={"full_name": gate.REPO},
                pull_requests=[dict(number=n, head={"sha": pin["candidate"]})])
        else:
            self.final.update(technical=1, supplementary=2)
        self.rows.append(self.final)

    def check(self, rows=None, comments=None):
        if comments is None:
            comments = [comment(i, r) for i, r in enumerate(self.rows if rows is None else rows, 1)]
        return reader.decide(self.pr, OWNER, self.live, MODELS, self.archive, comments,
                             self.api.__getitem__)

    def denied(self, *args, **kwargs):
        with self.assertRaises(gate.Hold):
            self.check(*args, **kwargs)

    def test_scope_and_positive_cases(self):
        self.assertEqual(gate.fingerprint(self.archive),
                         "b8a6d0e8c8ccd39f79ccc9a35bc353030316ad24254db8a08d5da7db12573e50")
        for n in (20, 22, 23, 24, 30):
            self.setup_case(n)
            self.check()

    def test_binding_and_original_comments(self):
        self.denied([])
        self.denied(self.rows[:-1])
        for i in range(3):
            for patch in [dict(user=OWNER | {"id": 44}), dict(updated_at="later"),
                          dict(body="<!-- review-bound v1 -->\n```json\nnull\n```")]:
                comments = [comment(j, row) for j, row in enumerate(self.rows, 1)]
                comments[i].update(patch)
                self.denied(comments=comments)
        for body in (BODY.strip(), BODY + " ", BODY + "Built-by: codex", BODY.replace("high","low"),
                     BODY.replace(ASTRA, "gpt-6.2-astra"), BODY.replace(ASTRA, "codex")):
            self.pr["body"] = body
            self.denied()
        self.pr["body"] = BODY
        self.pr["user"]["id"] += 1
        self.live["authorId"] += 1
        self.denied()

    def test_direct_failure_matrix(self):
        for i, patch in [(0, dict(effort="low")), (0, dict(reviewer_model=ASTRA)),
                         (1, dict(verdict="APPROVE")), (1, dict(verdict="UNVERIFIED")),
                         (0, dict(findings=["open"])), (1, dict(review_id=digest("wrong"))),
                         (0, dict(evidence_sha256="bad")), (2, dict(pull_number=31)),
                         (2, dict(target_sha="b"*40)), (2, dict(technical=2)),
                         (2, dict(quota_evidence_sha256=None)), (2, dict(repo="other"))]:
            rows = copy.deepcopy(self.rows)
            rows[i].update(patch)
            self.denied(rows)
        for patch in ({"pr":31}, {"mergeBase":"b"*40}, {"head":"b"*40}):
            saved = self.live
            self.live = saved | patch
            self.denied()
            self.live = saved
        self.archive = {}
        self.denied()

    def test_revocations_even_between_referenced_results(self):
        for n in (20, 24):
            self.setup_case(n)
            for revoke in (None, {}, {"verdict":"CHANGES"}, self.rows[-3] | {"verdict":"CHANGES"}):
                rows = copy.deepcopy(self.rows)
                self.denied(rows + [revoke])
                rows.insert(-2, revoke)
                last = rows[-1] if n == 20 else rows[-1]["rounds"][-1]
                last["supplementary"] += 1
                self.denied(rows)

    def test_correction_integrity(self):
        self.setup_case(24)
        for edit in (lambda r:r[0].update(review_id=r[1]["review_id"]),
                     lambda r:r[1].update(verdict="UNVERIFIED"),
                     lambda r:r[2].update(verdict="CHANGES", findings=["F"]),
                     lambda r:r[4].update(verdict="CHANGES"),
                     lambda r:r[5].update(findings=["unresolved"]),
                     lambda r:r[-1]["rounds"].pop(), lambda r:r[-1].update(check_run_id=True),
                     lambda r:r[-1]["before"].update(outcome="PASS"),
                     lambda r:r[-1]["fixes"][0].update(after="FAIL"),
                     lambda r:r[-1]["fixes"][0].pop("test")):
            rows = copy.deepcopy(self.rows)
            edit(rows)
            self.denied(rows)
        run = self.api["actions/runs/950"]
        for change in (dict(path="other"), dict(head_sha=TARGET), dict(head_repository={}),
                       dict(conclusion="failure"), dict(pull_requests=[]), dict(event="push")):
            self.api["actions/runs/950"] = run | change
            self.denied()
        self.api["actions/runs/950"] = run
        self.api["commits/"+self.live["head"]]["parents"].append({"sha": TARGET})
        self.denied()

    def test_correction_rejects_paired_body_substitution(self):
        for n in (24, 30):
            self.setup_case(n)
            for i in range(3):
                with self.subTest(pr=n, round=i+1):
                    rows = copy.deepcopy(self.rows)
                    for row in rows[2*i:2*i+2]:
                        row["pr_body_sha256"] = digest(BODY + " ")
                    self.denied(rows)

    def test_correction_needs_each_independent_body_pin(self):
        self.setup_case(24)
        for key in list(self.pins):
            with self.subTest(key=key):
                original = self.pins.pop(key)
                self.denied()
                self.pins[key] = original

    def test_correction_pins_follow_round_even_when_head_repeats(self):
        self.setup_case(24)
        for index, step in enumerate(self.final["rounds"]):
            body = digest(f"verified description {index}")
            self.pins[24, index+1, step["head_sha"]] = body
            for row in self.rows[2*index:2*index+2]:
                row["pr_body_sha256"] = body
        self.check()
        for row in self.rows[4:6]:
            row["pr_body_sha256"] = self.rows[2]["pr_body_sha256"]
        self.denied()

    def test_fresh_ordinary_reviews_after_superseded_disposition(self):
        for n in (20, 24):
            with self.subTest(pr=n):
                self.setup_case(n)
                self.live["head"] = "8"*40
                votes = [dict(self.base, head_sha=self.live["head"], target_sha=TARGET,
                              reviewer_model=name, effort="high", evidence_sha256=digest(name),
                              verdict="APPROVE", findings=[]) for name in (OPUS, NEON)]
                self.denied(self.rows + votes[:1])
                self.denied(votes + self.rows)
                self.denied(self.rows + votes + [dict(votes[0], verdict="CHANGES")])
                self.denied(self.rows + [dict(self.final, head_sha=self.live["head"])] + votes)
                self.denied(self.rows + [dict(self.final, head_sha=None)] + votes)
                self.assertEqual(self.check(self.rows + votes), {(OPUS, "high"), (NEON, "high")})

    def test_ordinary_independence_and_revocation(self):
        def vote(model):
            return dict(self.base, target_sha=TARGET, verdict="APPROVE", reviewer_model=model,
                        effort="xhigh", evidence_sha256=digest(model), findings=[])
        pair = [vote(OPUS), vote(NEON)]
        self.check(pair)
        for other in (OPUS, ASTRA, "gemini-4-neon-medium", "gpt-6.2-astra", "codex"):
            self.denied([pair[0], vote(other)])
        revoked = dict(pair[0], verdict="CHANGES", effort=None)
        self.denied(pair + [revoked])
        self.check(pair + [revoked, vote(OPUS)])
        self.denied(pair + [None])
        for verdict in ("FINDINGS", "UNVERIFIED"):
            self.denied(pair + [dict(vote(ASTRA), verdict=verdict, findings=["open"])])
        self.denied(pair + [dict(pair[0], head_sha=int("7"*40))])
        self.pr["body"] = ""
        self.denied(pair)

    def test_unreferenced_objection_on_candidate(self):
        for n in (20, 24):
            self.setup_case(n)
            comments = [comment(i, row) for i, row in enumerate(self.rows, 1)]
            for c in comments:
                c["id"] += 1
            linked = self.final.get("rounds", [self.final])
            for step in linked:
                step["technical"] += 1
                step["supplementary"] += 1
            comments[-1] = comment(len(comments)+1, self.final)
            objection = dict(self.base, reviewer_model=OPUS, verdict="CHANGES")
            self.denied(comments=[comment(1, objection)] + comments)

    def test_mismatched_proof_and_round_fields(self):
        self.setup_case(30)
        for edit in (lambda r:r[5].update(evidence_sha256=digest("another")),
                     lambda r:r[-1]["after"].update(extra="ambiguous"),
                     lambda r:r[-1]["before"].update(sha=self.live["head"]),
                     lambda r:r[-1]["after"].update(evidence=digest("before")),
                     lambda r:r[1].update(pr_body_sha256=digest("wrong")),
                     lambda r:r[0].update(round=True)):
            rows = copy.deepcopy(self.rows)
            edit(rows)
            self.denied(rows)


class TransportTests(unittest.TestCase):
    def setUp(self):
        from test_review_bound import ConsumerTests, BINDING, HEAD, POLICY
        mock = ConsumerTests()
        mock.setUp()
        self.api = mock.api
        self.env = mock.env | {"GITHUB_EVENT_NAME": "issue_comment"}
        self.pr = self.api["pulls/42"]
        self.pr.update(body=BODY, locked=False)
        self.pr["head"]["ref"] = "feature"
        self.history = self.api[f"commits/{HEAD}/statuses?per_page=100&page=1"] = []
        self.api["git/ref/heads/feature"] = {"object": {"sha": HEAD}}
        self.api[""]["owner"] = OWNER.copy()
        self.api["pulls?state=open&per_page=100&page=1"] = [self.pr]
        self.event = dict(issue=dict(number=42, pull_request={"url": "test"}),
                          repository=self.api[""], action="created")
        self.comments = self.api["issues/42/comments?per_page=100&page=1"] = []
        for i, name in enumerate((OPUS, NEON), 1):
            self.comments.append(comment(i, dict(head_sha=HEAD, target_sha=BINDING["base"],
                base_sha=BINDING["mergeBase"], author_model=ASTRA, author_effort="high",
                pr_body_sha256=digest(BODY), round=1, reviewer_model=name, effort="high",
                verdict="APPROVE", evidence_sha256=digest(name), findings=[])))
        self.writes = []
        self.read = mock.get

    def run_event(self):
        reader.event(self.event, self.env, self.read, lambda *args: self.writes.append(args))

    def test_event_status_and_workflow_wakeup(self):
        self.run_event()
        self.assertEqual(len(self.writes), 1)
        self.assertEqual(self.writes[0][:2], (self.pr["head"]["sha"], "success"))
        self.env["GITHUB_EVENT_NAME"] = "workflow_run"
        self.event["workflow_run"] = dict(event="pull_request", head_sha=self.pr["head"]["sha"])
        self.run_event()
        self.assertEqual(self.writes[1][1], "success")
        self.event["workflow_run"]["head_sha"] = "9" * 40
        self.run_event()
        self.assertEqual(len(self.writes), 2)

    def test_no_status_for_closed_or_unrelated_events(self):
        self.pr["state"] = "closed"
        self.run_event()
        del self.event["issue"]["pull_request"]
        self.run_event()
        self.assertFalse(self.writes)

    def test_one_failure_on_untrusted_or_changed_evidence(self):
        for fault in ("duplicate", "moved", "changed", "revoked", "malformed", "edited", "missing"):
            self.setUp()
            if fault == "duplicate":
                self.api["pulls?state=open&per_page=100&page=1"].append(self.pr | {"number": 43})
            if fault == "moved":
                self.api["git/ref/heads/draft"]["object"]["sha"] = TARGET
            if fault == "malformed":
                self.comments.append(comment(10, None))
            if fault == "edited":
                self.comments[0]["updated_at"] = "later"
            if fault == "missing":
                self.comments.clear()
            original = self.read

            def racing(path):
                result = original(path)
                if path.startswith("issues/42/comments"):
                    if fault == "changed":
                        self.pr["body"] += " "
                    if fault == "revoked":
                        self.comments.append(comment(7, {"verdict":"CHANGES"}))
                return result

            self.read = racing
            with self.subTest(fault=fault), self.assertRaises(gate.Hold):
                self.run_event()
            self.assertEqual([r[1] for r in self.writes], ["failure"])

    def remove_objection(self, action, ci_ready=True):
        objection = comment(3, {"head_sha": self.pr["head"]["sha"],
                                "reviewer_model": OPUS, "verdict": "CHANGES"})
        self.comments.append(objection)
        with self.assertRaises(gate.Hold):
            self.run_event()
        self.comments.pop()
        self.event.update(action=action, comment=objection.copy())
        if action == "edited":
            self.event["changes"] = {"body": {"from": objection["body"]}}
            self.event["comment"]["body"] = "marker removed"
            self.comments.append(self.event["comment"])
        job = self.api["actions/runs/51/jobs"]["jobs"][0]
        if not ci_ready:
            job["conclusion"] = "failure"
        with self.assertRaises(gate.Hold):
            self.run_event()
        job["conclusion"] = "success"
        self.assertEqual([w[1] for w in self.writes], ["failure", "failure"])
        head, state, detail = self.writes[-1]
        self.history.append(dict(context="review-bound", sha=head, state=state, description=detail))
        self.event["action"] = "created"

    def test_deleted_objection_stays_revoked_on_later_comment(self):
        self.remove_objection("deleted")
        with self.assertRaises(gate.Hold):
            self.run_event()
        self.assertEqual(self.writes[-1][1], "failure")

    def test_removed_marker_stays_revoked_on_ci_completion(self):
        self.remove_objection("edited", ci_ready=False)
        self.env["GITHUB_EVENT_NAME"] = "workflow_run"
        self.event["workflow_run"] = dict(event="pull_request", head_sha=self.pr["head"]["sha"])
        with self.assertRaises(gate.Hold):
            self.run_event()
        self.assertEqual(self.writes[-1][1], "failure")

    def test_revocation_history_requires_all_pages(self):
        self.remove_objection("deleted")
        head = self.pr["head"]["sha"]
        second = f"commits/{head}/statuses?per_page=100&page=2"
        self.api[second] = list(self.history)
        self.history[:] = [dict(context="CI", state="success")] * 100
        with self.assertRaises(gate.Hold):
            self.run_event()
        del self.api[second]
        with self.assertRaises(gate.Hold):
            self.run_event()
        self.assertTrue(all(w[1] == "failure" for w in self.writes))

    def test_real_head_ref_and_body_are_bound(self):
        self.api["git/ref/heads/feature"]["object"]["sha"] = "9"*40
        with self.assertRaises(gate.Hold):
            self.run_event()
        self.assertEqual([r[1] for r in self.writes], ["failure"])

    def test_isolated_cli_rejects_dispatch_submission(self):
        import os
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "payload.json"
            path.write_text(json.dumps({"action":"review-bound"}))
            cmd = [sys.executable, "-I", str(ROOT / "tools/review_bound.py"), "consume"]
            env = dict(os.environ, GITHUB_EVENT_NAME="repository_dispatch", GITHUB_EVENT_PATH=str(path))
            result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=10)
            self.assertEqual(result.returncode, 1)
            self.assertIn("dispatch is probe-only", result.stderr)

    def test_default_checkout_and_notification(self):
        workflow = (ROOT / ".github/workflows/review-bound.yml").read_text()
        for token in ("issue_comment:", "workflow_run:", "types: [created, edited, deleted]"):
            self.assertIn(token, workflow)
        self.assertNotIn("download-artifact", workflow)
        self.assertNotIn("types: [review-bound-probe, review-bound]", workflow)
        notice = (ROOT / ".github/workflows/review-metadata.yml").read_text()
        self.assertIn("permissions: {}", notice)
        self.assertNotIn("checkout", notice)

    def test_preflight_requires_real_deployed_consumer(self):
        import base64
        from test_review_bound import HEAD, POLICY, plan as base_plan
        self.api[""].update(permissions={"push": True})
        self.api["actions/workflows/review-bound.yml"].update(path=".github/workflows/review-bound.yml")
        for name in reader.FILES:
            self.api[f"contents/{name}?ref={POLICY}"] = {
                "content":base64.b64encode((ROOT / name).read_bytes())}
        run = self.api["actions/runs/99"]
        run.update(path=".github/workflows/review-bound.yml", event="issue_comment",
                   status="completed", conclusion="failure")
        self.api["actions/runs/99/jobs"]["jobs"][0].update(conclusion="failure")
        original_plan = base_plan()
        original_plan["binding"]["body"] = digest(BODY)
        def plan():
            return copy.deepcopy(original_plan)
        status = dict(context="review-bound", state="failure", creator={"login":"github-actions[bot]"},
                      description=reader.MISSING+" "+reader.status_key(self.pr, original_plan["binding"]),
                      target_url=f"https://github.com/{gate.REPO}/actions/runs/99")
        self.api[f"commits/{HEAD}/status"] = {"statuses":[status]}
        original_comments = list(self.comments)
        self.comments.clear()
        reader.precheck(plan(), self.read, OWNER["id"])
        with self.assertRaises(gate.Hold):
            reader.precheck(plan(), self.read, 999)
        for obj, key, value in [(self.pr,"locked",True), (self.pr,"body",BODY+" "),
                                (status,"creator",{"login":"other"}), (status,"description",""),
                                (run,"conclusion","startup_failure"), (run,"event","push"),
                                (run,"head_sha",HEAD), (run,"path","other"),
                                (self.api[f"contents/tools/review_comments.py?ref={POLICY}"],
                                 "content", b"")]:
            old = obj[key]
            obj[key] = value
            with self.subTest(key=key), self.assertRaises(gate.Hold):
                reader.precheck(plan(), self.read, OWNER["id"])
            obj[key] = old

        self.comments.extend(original_comments)
        status["state"] = run["conclusion"] = "success"
        self.api["actions/runs/99/jobs"]["jobs"][0].update(conclusion="success")
        status["description"] = "Verified " + reader.status_key(self.pr, original_plan["binding"])
        reader.precheck(plan(), self.read, OWNER["id"], 99)
        with self.assertRaises(gate.Hold):
            reader.precheck(plan(), self.read, OWNER["id"], 98)
        wrong = plan()
        wrong["reviewers"][1]["effort"] = "xhigh"
        with self.assertRaises(gate.Hold):
            reader.precheck(wrong, self.read, OWNER["id"], 99)

        # A newer green status must never hide an earlier deletion failure.
        self.history.append(dict(context=gate.SUBMIT, state="failure", sha=HEAD,
                                 description="Owner evidence changed on PR #42"))
        with self.assertRaises(gate.Hold):
            reader.precheck(plan(), self.read, OWNER["id"], 99)
        self.history.clear()

        self.comments.clear()
        status["state"] = run["conclusion"] = "failure"
        self.api["actions/runs/99/jobs"]["jobs"][0].update(conclusion="failure")
        self.pr["body"] += " "
        moved = plan()["binding"] | {"body": digest(self.pr["body"])}
        status["description"] = reader.MISSING + " " + reader.status_key(self.pr, moved)
        with self.assertRaises(gate.Hold):
            reader.precheck(plan(), self.read, OWNER["id"])
