"""Catch stale projections, lost prerequisites and recycled task IDs in CI."""
import copy
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import render_roadmap


class RoadmapTests(unittest.TestCase):
    def test_outputs_match(self):
        subprocess.run([sys.executable, str(ROOT / "tools/render_roadmap.py"), "--check"],
                       check=True)

    def test_invalid_graphs(self):
        plan = json.loads((ROOT / "tanduna/quarter-plan.json").read_text())
        for fault in ("duplicate", "missing", "cycle", "gate", "retired"):
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                data = copy.deepcopy(plan)
                rule, scene = data["waves"][0]["quests"]
                if fault == "duplicate":
                    scene["taskId"] = rule["taskId"]
                elif fault == "missing":
                    scene["dependsOn"] = ["tsk_unknown"]
                elif fault == "cycle":
                    rule["dependsOn"] = [scene["taskId"]]
                elif fault == "gate":
                    data["waves"][1]["quests"][0]["requiresMerge"] = []
                else:
                    data["retired"].append(rule["taskId"])
                render_roadmap.validate(data)

    def test_service_challenges_respect_publication_boundaries(self):
        plan = json.loads((ROOT / "tanduna/quarter-plan.json").read_text())
        roadmap = json.loads((ROOT / "tanduna/roadmap.json").read_text())
        self.assertEqual(len(plan["serviceProposals"]), 6)
        self.assertEqual(len(render_roadmap.validate(plan)), 50)
        calendar, guide = render_roadmap.render(plan, roadmap)
        self.assertIn("2036", calendar)
        self.assertIn("90th", calendar)
        for item in plan["serviceProposals"]:
            self.assertNotIn("taskId", item)
            for field in ("title", "first", "check", "command", "scope", "exclude"):
                self.assertIn(item[field], guide)
        for field, value in (("related", "CS-999"), ("check", ""),
                             ("taskId", plan["waves"][0]["quests"][0]["taskId"])):
            bad = copy.deepcopy(plan)
            bad["serviceProposals"][0][field] = value
            with self.assertRaises(ValueError):
                render_roadmap.validate(bad)

    def test_deleting_a_published_edge_or_hold_is_not_a_regeneration(self):
        for code, key in (("CS-003-B", "dependsOn"), ("CS-009-B", "hold")):
            with self.subTest(code=code), self.assertRaises(ValueError):
                plan = json.loads((ROOT / "tanduna/quarter-plan.json").read_text())
                quest = next(q for w in plan["waves"] for q in w["quests"] if q["id"] == code)
                quest[key] = [] if key == "dependsOn" else ""
                render_roadmap.validate(plan)

    def test_scope_mismatches_are_visible(self):
        text = (ROOT / "tanduna/QUESTS.md").read_text()
        rule = text.split("### [CS-002]")[1].split("###")[0]
        self.assertIn("tests/test_privacy_contract.py", rule)
        self.assertNotIn("`tests/`", rule)
        world = text.split("### [CS-004-A]")[1].split("###")[0]
        self.assertIn("Scope conflict", world)
        self.assertIn("src/world/", world)
        self.assertIn("src/civic_safelab/world/", world)
        self.assertIn("discover -s src/world", world)

    def test_rehearsal_proof_and_target_boundaries(self):
        plan = json.loads((ROOT / "tanduna/quarter-plan.json").read_text())
        checks = [p["command"] for p in plan["serviceProposals"]]
        for index, required in enumerate([["service.compare"], ["appeal.review", "appeal.propose"],
                                          ["test_appeal.py", "test_exchange.py"],
                                          ["privacy.review", "test_exchange.py"],
                                          ["service.compare", "equity.report"],
                                          ["market", "incomplete", "test_replay.py"]]):
            for operation in required:
                with self.subTest(index=index, operation=operation):
                    self.assertIn(operation, checks[index])
        roadmap = (ROOT / "ROADMAP.md").read_text()
        self.assertIn("cannot validate the 30% target", roadmap)
        self.assertNotIn("police assistance obligations", roadmap)

    def check_service_links(self, root, readme, charter):
        """Accept one pinned checkout or a complete local exercise in both guides."""
        repo = "https://github.com/thepianistdirector/civic-safelab"

        def targets(text):
            return [link for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
                    if link.endswith(("second-response.html", "agent-review.md",
                                      "portable-review.md"))
                    or "/tree/" in link or link in (".", "..")]

        first, second = targets(readme), targets(charter)
        self.assertEqual(len(first), 2)
        self.assertEqual(len(second), 4)
        proof = "python3 -m unittest discover -s tests -p test_replay.py -k test_actual_control -v"
        self.assertIn(f"```bash\n{proof}\n```", readme)
        page = "second-response.html"
        guides = ["agent-review.md", "portable-review.md"]
        if "." in first:
            self.assertCountEqual(first, ["docs/" + page, "."])
            self.assertCountEqual(second, [page, "..", *guides])
            for path in [page, *guides]:
                self.assertTrue((root / "docs" / path).is_file(), path)
            return "local"

        pins = [link.rsplit("/", 1)[-1] for link in first if "/tree/" in link]
        self.assertEqual(len(pins), 1)
        self.assertRegex(pins[0], r"^[0-9a-f]{40}$")
        checkout = f"{repo}/tree/{pins[0]}"
        docs = f"{repo}/blob/{pins[0]}/docs/"
        self.assertCountEqual(first, [docs + page, checkout])
        self.assertCountEqual(second, [docs + page, checkout, *(docs + g for g in guides)])
        return "pinned"

    def test_control_rehearsal_matches_the_download(self):
        readme = (ROOT / "README.md").read_text()
        charter = (ROOT / "docs/service-charter.md").read_text()
        if self.check_service_links(ROOT, readme, charter) == "local":
            page = subprocess.check_output([sys.executable, "-m", "civic_review.workbench"],
                                           cwd=ROOT, timeout=15)
            self.assertEqual(page, (ROOT / "docs/second-response.html").read_bytes())
            proof = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests",
                                    "-p", "test_replay.py", "-k", "test_actual_control", "-v"],
                                   cwd=ROOT, capture_output=True, text=True, check=True, timeout=30)
            self.assertRegex(proof.stderr, r"Ran [1-9]\d* tests? in")

    def test_service_link_transition_rejects_stale_or_missing_evidence(self):
        from tempfile import TemporaryDirectory
        repo = "https://github.com/thepianistdirector/civic-safelab"
        sha = "a" * 40
        docs, tree = f"{repo}/blob/{sha}/docs/", f"{repo}/tree/{sha}"
        proof = "```bash\npython3 -m unittest discover -s tests -p test_replay.py -k test_actual_control -v\n```"
        readme = f"[Exercise](docs/second-response.html) [Root](.)\n{proof}"
        charter = ("[Exercise](second-response.html) [Root](..) "
                   "[Agent](agent-review.md) [Exchange](portable-review.md)")
        draft = readme.replace("](docs/", "](" + docs).replace("](.)", f"]({tree})")
        pinned = (f"[Exercise]({docs}second-response.html) [Root]({tree}) "
                  f"[Agent]({docs}agent-review.md) [Exchange]({docs}portable-review.md)")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(self.check_service_links(root, draft, pinned), "pinned")
            (root / "docs").mkdir()
            for name in ("agent-review.md", "portable-review.md"):
                (root / "docs" / name).touch()
            with self.assertRaises(AssertionError):
                self.check_service_links(root, readme, charter)
            (root / "docs/second-response.html").touch()
            self.assertEqual(self.check_service_links(root, readme, charter), "local")
            for left, right in [(draft, charter), (readme, pinned), (draft, pinned.replace(sha, "b" * 40)),
                                (draft, pinned.replace(sha, "b" * 40, 1)),
                                (draft.replace(sha, "main"), pinned.replace(sha, "main")),
                                (readme.replace(proof, ""), charter)]:
                with self.subTest(left=left, right=right), self.assertRaises(AssertionError):
                    self.check_service_links(root, left, right)

    def test_author_family_is_excluded_from_required_reviewers(self):
        guide = (ROOT / "CONTRIBUTING.md").read_text()
        policy = json.loads((ROOT / ".github/review-models.json").read_text())
        families = set(policy["models"].values())
        for author in families:
            reviewers = ", ".join(sorted(families - {author}))
            self.assertIn(f"| {author} | {reviewers} |", guide)
        self.assertIn("exact head SHA", guide)

    def test_missing_parent_is_reported_before_rendering(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        plan = json.loads((ROOT / "tanduna/quarter-plan.json").read_text())
        roadmap = json.loads((ROOT / "tanduna/roadmap.json").read_text())
        with TemporaryDirectory() as tmp, patch.object(render_roadmap, "ROOT", Path(tmp)):
            for name in ("plan/tasks.json", "tanduna/quests.json"):
                target = Path(tmp) / name
                target.parent.mkdir()
                target.write_text((ROOT / name).read_text())
            (Path(tmp) / "plan/tasks.json").write_text('{"tasks":[]}')
            with self.assertRaisesRegex(ValueError, "missing parent contract for CS-002"):
                render_roadmap.render(plan, roadmap)
