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
