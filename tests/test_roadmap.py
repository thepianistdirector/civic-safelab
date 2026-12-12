"""Catch stale projections, lost prerequisites and recycled task IDs in CI."""
import copy
import json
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
