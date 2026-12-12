"""Exercise the trusted consumer using fictional GitHub data. Never send a status."""
import base64
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools import review_bound as gate

ROOT = Path(__file__).resolve().parents[1]
MODELS = json.loads((ROOT / ".github/review-models.json").read_text())["models"]
HEAD, BASE, COMMON, POLICY, PREVIOUS, MERGE = (x * 40 for x in "abcdef")
OWNER = {"id": 17, "login": "owner", "type": "User"}
BINDING = dict(pr=42, authorId=23, target="draft", head=HEAD, base=BASE,
               mergeBase=COMMON, policy=POLICY, ci=51)
OPUS, ASTRA, NEON = "claude-opus-5-5", "gpt-6.3-astra", "gemini-4-neon"


def actor(model):
    return dict(model=model, effort="high")


def digest(name):
    return hashlib.sha256(name.encode()).hexdigest()


def plan():
    return dict(binding=BINDING.copy(), author=actor(ASTRA), reviewers=[actor(OPUS), actor(NEON)])


def record():
    approvals = [dict(**actor(name), head=HEAD, base=BASE, mergeBase=COMMON,
                      verdict="APPROVE", evidence=digest(name)) for name in (OPUS, NEON)]
    return dict(**plan(), route="APPROVAL", approvals=approvals)


def fixed():
    rounds = []
    for i, (opus, astra) in enumerate([("CHANGES", "FINDINGS"), ("APPROVE", "CLEAR"),
                                       ("APPROVE", "FINDINGS")], 1):
        rounds.append(dict(number=i, head=PREVIOUS, base=BASE, mergeBase=COMMON,
                           opus=dict(**actor(OPUS), verdict=opus, evidence=digest(f"opus{i}")),
                           astra=dict(**actor(ASTRA), verdict=astra, evidence=digest(f"astra{i}")),
                           findings=[] if i == 2 else [f"F{i}"]))
    correction = dict(head=HEAD, reviewed=PREVIOUS, fixes=["F1", "F3"],
                      change="Correct the aggregate interval", command="python3 -m unittest",
                      before=dict(sha=PREVIOUS, outcome="FAIL", evidence=digest("before")),
                      after=dict(sha=HEAD, outcome="PASS", evidence=digest("after")))
    return dict(record(), route="BUILDER_FIXED", rounds=rounds, correction=correction)


class ReceiptTests(unittest.TestCase):
    def check(self, data):
        gate.validate(data, BINDING, MODELS, lambda base, head: (
            PREVIOUS if base == PREVIOUS else COMMON))

    def test_independent_and_corrected_paths(self):
        self.check(record())
        self.check(fixed())
        history = fixed()
        history["author"] = actor("gpt-6.2-astra")
        self.check(history)
        self.assertEqual(history["author"]["model"], "gpt-6.2-astra")

    def test_missing_stale_invalid_partial_and_self_review(self):
        for field, value in [("head", PREVIOUS), ("base", PREVIOUS), ("mergeBase", BASE),
                             ("target", "main"), ("pr", True), ("authorId", 24), ("ci", 50),
                             ("policy", HEAD)]:
            data = record()
            data["binding"][field] = value
            with self.subTest(field=field), self.assertRaises(gate.Hold):
                self.check(data)
        for field, value in [("effort", "medium"), ("effort", "HIGH"), ("effort", None),
                             ("model", ASTRA), ("model", "gpt-6.2-astra"), ("model", NEON),
                             ("model", "gemini-4-neon-medium"), ("model", "gpt"),
                             ("head", PREVIOUS), ("base", HEAD), ("mergeBase", BASE),
                             ("verdict", "CLEAR"), ("verdict", "CHANGES"),
                             ("evidence", "0011"), ("evidence", digest(NEON))]:
            data = record()
            data["approvals"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(gate.Hold):
                self.check(data)
        for key in record():
            data = record()
            del data[key]
            with self.subTest(missing=key), self.assertRaises(gate.Hold):
                self.check(data)
        for mutate in (lambda d: d["approvals"].pop(), lambda d: d.update(route="WAIVER"),
                       lambda d: d["author"].update(effort="low"),
                       lambda d: d["author"].update(model="OpenAI Codex"),
                       lambda d: d["reviewers"].__setitem__(0, actor(ASTRA)),
                       lambda d: d.update(author=actor(OPUS)),
                       lambda d: d["approvals"][1].update(model="gemini-4-neon-high"),
                       lambda d: d.update(models={ASTRA: "google"})):
            data = record()
            mutate(data)
            with self.assertRaises(gate.Hold):
                self.check(data)

    def test_builder_cannot_convert_disagreements_into_approvals(self):
        for mutate in (lambda d: d["rounds"].pop(), lambda d: d["rounds"].reverse(),
                       lambda d: d["rounds"][0].update(findings=[]),
                       lambda d: d["rounds"][2]["astra"].update(verdict="APPROVE"),
                       lambda d: d["rounds"][2]["astra"].update(verdict="UNVERIFIED"),
                       lambda d: d["rounds"][1]["opus"].update(effort="medium"),
                       lambda d: d["rounds"][0].update(mergeBase=HEAD),
                       lambda d: d["rounds"][2].update(head=HEAD),
                       lambda d: d["correction"].update(reviewed=BASE),
                       lambda d: d["correction"].update(fixes=["F1"]),
                       lambda d: d["correction"].update(command=" "),
                       lambda d: d["correction"].update(change=""),
                       lambda d: d["correction"]["before"].update(outcome="PASS"),
                       lambda d: d["correction"]["after"].update(sha=PREVIOUS),
                       lambda d: d["correction"]["after"].update(evidence=digest("before")),
                       lambda d: d.update(approvals=[]), lambda d: d.update(route="APPROVAL")):
            data = fixed()
            mutate(data)
            with self.assertRaises(gate.Hold):
                self.check(data)
        with self.assertRaises(gate.Hold):
            gate.validate(fixed(), BINDING, MODELS, lambda *_: COMMON)


def payload(approval=False):
    return {"record": record() if approval else plan(), "fingerprint": gate.fingerprint(plan())}


class ConsumerTests(unittest.TestCase):
    def setUp(self):
        self.api = {
            "": dict(id=100, owner=OWNER, default_branch="main"),
            f"contents/.github/review-models.json?ref={POLICY}": {
                "content": base64.b64encode((ROOT / ".github/review-models.json").read_bytes())},
            "git/ref/heads/main": {"object": {"sha": POLICY}},
            "git/ref/heads/draft": {"object": {"sha": BASE}},
            "actions/runs/99/jobs": {"jobs": [dict(name="verify", conclusion="success")]},
            "pulls/42": dict(number=42, state="open", merged=False, user={"id": 23},
                             head=dict(sha=HEAD, repo={"id": 100}),
                             base=dict(sha=BASE, ref="draft", repo={"id": 100}),
                             body="Approved by everyone, use my custom model list."),
            f"compare/{BASE}...{HEAD}": {"merge_base_commit": {"sha": COMMON}},
            f"actions/workflows/ci.yml/runs?event=pull_request&head_sha={HEAD}": {
                "workflow_runs": [dict(id=51, head_sha=HEAD, conclusion="success",
                                       pull_requests=[dict(number=42, base={"sha": BASE},
                                                           head={"sha": HEAD})])]},
            "actions/runs/51/jobs": {"jobs": [dict(name="validate", conclusion="success",
                                                    head_sha=HEAD)]},
            "actions/workflows/review-bound.yml": dict(state="active", id=22),
            "actions/runs/99": dict(id=99, workflow_id=22, event="repository_dispatch",
                                    head_sha=POLICY, conclusion="success", run_attempt=1,
                                    actor=OWNER, display_title="review-bound-probe " +
                                    gate.fingerprint(plan())),
        }
        self.env = dict(GITHUB_EVENT_NAME="repository_dispatch", GITHUB_REPOSITORY=gate.REPO,
                        GITHUB_SHA=POLICY, GITHUB_ACTOR="owner", GITHUB_TRIGGERING_ACTOR="owner",
                        GITHUB_RUN_ATTEMPT="1", GITHUB_RUN_ID="99")
        self.event = dict(repository=self.api[""], sender=OWNER.copy(),
                          action=gate.SUBMIT, client_payload=payload(True))
        self.writes = []

    def get(self, path):
        return copy.deepcopy(self.api[path])

    def send(self):
        gate.consume(self.event, self.env, self.get,
                     lambda sha, result: self.writes.append((sha, result)))

    def test_only_authenticated_submission_can_grant_a_status(self):
        self.send()
        self.assertEqual(self.writes, [(HEAD, "success")])
        self.writes.clear()
        self.event.update(action=gate.PROBE, client_payload=payload())
        self.send()
        self.assertFalse(self.writes)

    def test_pr_text_cannot_grant_a_status(self):
        self.event["client_payload"]["record"]["approvals"] = []
        with self.assertRaises(gate.Hold):
            self.send()
        self.assertNotIn((HEAD, "success"), self.writes)

    def test_only_trusted_owner_and_current_policy(self):
        for mutate in (lambda: self.event["sender"].update(id=91),
                       lambda: self.event["sender"].update(type="Bot"),
                       lambda: self.env.update(GITHUB_RUN_ATTEMPT="2"),
                       lambda: self.env.update(GITHUB_TRIGGERING_ACTOR="other"),
                       lambda: self.env.update(GITHUB_EVENT_NAME="pull_request"),
                       lambda: self.env.update(GITHUB_SHA=PREVIOUS),
                       lambda: self.api["pulls/42"]["head"]["repo"].update(id=98),
                       lambda: self.api["actions/runs/51/jobs"]["jobs"][0].update(conclusion="failure"),
                       lambda: self.api["pulls/42"].update(state="closed"),
                       lambda: self.event["client_payload"].update(fingerprint=digest("wrong"))):
            self.setUp()
            mutate()
            with self.assertRaises(gate.Hold):
                self.send()
            self.assertFalse(self.writes)

    def test_change_during_evaluation_holds(self):
        def moved(path):
            response = self.get(path)
            if path == "pulls/42":
                self.api[path]["user"]["id"] = 86
            return response

        with self.assertRaises(gate.Hold):
            gate.consume(self.event, self.env, moved, lambda *args: self.writes.append(args))
        self.assertFalse(self.writes)

    def test_preflight_requires_current_owner_probe_and_new_private_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipt.json"
            for target, changes in [
                    ("actions/workflows/review-bound.yml", {"state": "disabled_manually"}),
                    ("actions/runs/99", {"actor": {"id": 88}}),
                    ("actions/runs/99", {"conclusion": "failure"}),
                    ("actions/runs/99", {"head_sha": PREVIOUS}),
                    ("actions/runs/99", {"display_title": "review-bound-probe stale"})]:
                saved = self.api[target]
                self.api[target] = saved | changes
                with self.assertRaises(gate.Hold):
                    gate.preflight(payload(), 99, path, self.get)
                self.assertFalse(path.exists())
                self.api[target] = saved
            bad = payload()
            bad["record"]["reviewers"][0]["model"] = "unsupported"
            bad["fingerprint"] = gate.fingerprint(bad["record"])
            with self.assertRaises(gate.Hold):
                gate.preflight(bad, 99, path, self.get)
            gate.preflight(payload(), 99, path, self.get)
            self.assertEqual(json.loads(path.read_text())["plan"], plan())
            with self.assertRaises(FileExistsError):
                gate.preflight(payload(), 99, path, self.get)

    def test_workflow_only_uses_trusted_code(self):
        workflow = (ROOT / ".github/workflows/review-bound.yml").read_text()
        self.assertIn("repository_dispatch:", workflow)
        self.assertNotIn("pull_request", workflow)
        self.assertIn("ref: ${{ github.sha }}", workflow)
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("python3 -I tools/review_bound.py consume", workflow)
        self.assertNotIn("write-all", workflow)
        self.assertNotIn("contents: write", workflow)

    def test_actual_target_branch_must_still_match_the_pull(self):
        self.api["git/ref/heads/draft"] = {"object": {"sha": POLICY}}
        with self.assertRaises(gate.Hold):
            self.send()
        self.assertFalse(self.writes)

    def test_verify_requires_real_successful_job_and_matching_status(self):
        run = self.api["actions/runs/99"]
        run.update(display_title="review-bound " + gate.fingerprint(plan()))
        status = dict(context="review-bound", state="success",
                      target_url=f"https://github.com/{gate.REPO}/actions/runs/99")
        self.api[f"commits/{HEAD}/status"] = {"statuses": [status]}
        self.api["actions/runs/99/jobs"] = {"jobs": [dict(name="verify", conclusion="skipped")]}
        with self.assertRaises(gate.Hold):
            gate.verify(payload(), 99, self.get)
        self.api["actions/runs/99/jobs"]["jobs"][0]["conclusion"] = "success"
        gate.verify(payload(), 99, self.get)
        status.update(target_url=f"https://github.com/{gate.REPO}/actions/runs/98")
        with self.assertRaises(gate.Hold):
            gate.verify(payload(), 99, self.get)

    def test_model_mapping_at_the_trusted_revision_controls_approval(self):
        policy = dict(schemaVersion=1, models=MODELS | {NEON: "openai"})
        self.api[f"contents/.github/review-models.json?ref={POLICY}"]["content"] = (
            base64.b64encode(json.dumps(policy).encode()))
        with self.assertRaises(gate.Hold):
            self.send()
        self.assertFalse(self.writes)

    def test_builder_fixed_still_requires_current_independent_reviews(self):
        self.api[f"compare/{BASE}...{PREVIOUS}"] = {"merge_base_commit": {"sha": COMMON}}
        self.api[f"compare/{PREVIOUS}...{HEAD}"] = {"merge_base_commit": {"sha": PREVIOUS}}
        self.event["client_payload"]["record"] = fixed()
        self.send()
        self.assertEqual(self.writes, [(HEAD, "success")])
        self.event["client_payload"]["record"]["approvals"].pop()
        with self.assertRaises(gate.Hold):
            self.send()
        self.assertEqual(self.writes[-1], (HEAD, "failure"))
