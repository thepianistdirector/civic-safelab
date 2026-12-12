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
