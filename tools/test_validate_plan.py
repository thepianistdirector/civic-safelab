"""Regression tests for the dependency-free Civic Safelab plan validator.

Run with ``python3 -m unittest tools/test_validate_plan.py``. Every probe edits a
disposable copy of the repository and runs the real command-line validator there.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SOURCE_ROOT = Path(__file__).resolve().parents[1]
FOUNDATION_IDS = ("CS-F01", "CS-F02", "CS-F03")


class PlanValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="civic-safelab-plan-")
        self.root = Path(self._temporary.name) / "civic-safelab"
        shutil.copytree(
            SOURCE_ROOT,
            self.root,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "runs", ".venv", ".cache"),
        )

    def tearDown(self) -> None:
        self._temporary.cleanup()

    @property
    def plan_path(self) -> Path:
        return self.root / "plan" / "tasks.json"

    def read_plan(self) -> dict:
        """Return the accepted plan; every probe starts from it, not from an earlier probe."""
        return json.loads((SOURCE_ROOT / "plan" / "tasks.json").read_text(encoding="utf-8"))

    def write_plan(self, value: object) -> None:
        self.plan_path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")

    def task(self, plan: dict, task_id: str) -> dict:
        return next(task for task in plan["tasks"] if task["id"] == task_id)

    def edit_plan(self, task_id: str, **fields: object) -> None:
        plan = self.read_plan()
        self.task(plan, task_id).update(fields)
        self.write_plan(plan)

    def replace(self, relative: str, old: str, new: str, count: int = 1) -> None:
        path = self.root / relative
        content = path.read_text(encoding="utf-8")
        self.assertIn(old, content, f"probe text is no longer present in {relative}")
        path.write_text(content.replace(old, new, count), encoding="utf-8")

    def append(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")

    def run_validator(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(self.root / "tools" / "validate_plan.py")],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=False,
        )

    def assert_passes(self) -> str:
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def assert_clean_failure(self, message: str) -> None:
        result = self.run_validator()
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, output)
        self.assertIn("INVALID: ", result.stderr)
        self.assertIn(message, output)
        self.assertNotIn("Traceback", output)
        self.assertEqual(result.stdout, "")

    # The accepted foundation and its permitted transition.

    def test_current_plan_passes(self) -> None:
        output = self.assert_passes()
        self.assertIn("OK: 27 tasks across Waves 0-8; foundation DONE", output)

    def test_coherent_ready_for_review_foundation_is_accepted(self) -> None:
        plan = self.read_plan()
        for task_id in FOUNDATION_IDS:
            self.task(plan, task_id)["status"] = "READY_FOR_REVIEW"
        self.write_plan(plan)
        self.replace("README.md", "foundation | `DONE` |", "foundation | `READY_FOR_REVIEW` |")
        self.replace("ROADMAP.md", "all three are `DONE`", "all three are `READY_FOR_REVIEW`")
        self.replace("TASKS.md", "foundation tasks are **DONE**", "foundation tasks are **READY_FOR_REVIEW**")
        self.replace("TASKS.md", "status: **DONE**", "status: **READY_FOR_REVIEW**", 3)
        self.replace("STATUS.md", "| `DONE` |", "| `READY_FOR_REVIEW` |", 3)
        self.assertIn("foundation READY_FOR_REVIEW", self.assert_passes())

    def test_partial_foundation_transition_is_rejected(self) -> None:
        self.edit_plan("CS-F03", status="READY_FOR_REVIEW")
        self.assert_clean_failure("foundation tasks must transition coherently")

    def test_foundation_cannot_return_to_planned(self) -> None:
        plan = self.read_plan()
        for task_id in FOUNDATION_IDS:
            self.task(plan, task_id)["status"] = "PLANNED"
        self.write_plan(plan)
        self.assert_clean_failure("foundation tasks must be READY_FOR_REVIEW or DONE")

    def test_foundation_state_must_agree_in_every_view(self) -> None:
        probes = (
            ("README.md", "foundation | `DONE` |", "foundation | `PLANNED` |", "README.md does not reflect"),
            ("ROADMAP.md", "all three are `DONE`", "all three are `PLANNED`", "ROADMAP.md does not reflect"),
            ("TASKS.md", "foundation tasks are **DONE**", "foundation tasks are **PLANNED**", "TASKS.md does not reflect"),
            ("STATUS.md", "| `DONE` |", "| `PLANNED` |", "STATUS does not reflect all three tasks"),
        )
        for relative, old, new, message in probes:
            with self.subTest(document=relative):
                original = (self.root / relative).read_text(encoding="utf-8")
                self.replace(relative, old, new)
                self.assert_clean_failure(message)
                (self.root / relative).write_text(original, encoding="utf-8")

    # Plan root and identity.

    def test_unreadable_or_malformed_plan_fails_cleanly(self) -> None:
        probes = {
            "syntax": b"{",
            "invalid UTF-8": b'\xff\xfe{"schemaVersion": 1}',
            "deep nesting": b"[" * 100000 + b"]" * 100000,
        }
        for label, data in probes.items():
            with self.subTest(plan=label):
                self.plan_path.write_bytes(data)
                self.assert_clean_failure("cannot parse plan/tasks.json")
        self.plan_path.unlink()
        self.assert_clean_failure("cannot parse plan/tasks.json")

    def test_non_object_root_fails_cleanly(self) -> None:
        for value in ([], "plan", 1, None):
            with self.subTest(root=value):
                self.write_plan(value)
                self.assert_clean_failure("plan root must be an object")

    def test_root_identity_is_binding(self) -> None:
        probes = (
            ("schemaVersion", True, "schemaVersion must be integer 1"),
            ("schemaVersion", 2, "schemaVersion must be integer 1"),
            ("schemaVersion", 1.0, "schemaVersion must be integer 1"),
            ("project", "grid-horizons", "project must be civic-safelab"),
            ("contractVersion", "", "contractVersion must be a non-empty string"),
            ("contractVersion", 1, "contractVersion must be a non-empty string"),
            ("stateAuthority", "../README.md", "STATUS.md must be state authority"),
            ("stateAuthority", "\u0000", "STATUS.md must be state authority"),
            ("stateAuthority", None, "STATUS.md must be state authority"),
            ("tasks", {}, "tasks must be an array"),
        )
        for field, value, message in probes:
            with self.subTest(field=field, value=value):
                plan = self.read_plan()
                plan[field] = value
                self.write_plan(plan)
                self.assert_clean_failure(message)

    def test_base_task_set_cannot_shrink(self) -> None:
        plan = self.read_plan()
        plan["tasks"] = [task for task in plan["tasks"] if task["id"] != "CS-024"]
        self.write_plan(plan)
        self.assert_clean_failure("expected at least the 27 foundation/base tasks, found 26")
        plan = self.read_plan()
        self.task(plan, "CS-024")["id"] = "CS-025"
        self.write_plan(plan)
        self.assert_clean_failure("missing foundation/base task IDs: ['CS-024']")

    # Task fields.

    def test_malformed_task_fields_fail_cleanly(self) -> None:
        probes = (
            ("id", "", "has invalid id"),
            ("id", 7, "has invalid id"),
            ("wave", True, "wave must be a nonnegative integer"),
            ("wave", -1, "wave must be a nonnegative integer"),
            ("wave", 1.0, "wave must be a nonnegative integer"),
            ("wave", "1", "wave must be a nonnegative integer"),
            ("title", " ", "title must be a nonempty string"),
            ("status", "FINISHED", "has unsupported status"),
            ("status", None, "has unsupported status"),
            ("dependsOn", "CS-F03", "dependsOn must be an array"),
            ("dependsOn", [""], "dependencies must be nonempty strings"),
            ("dependsOn", [[]], "dependencies must be nonempty strings"),
            ("dependsOn", [False], "dependencies must be nonempty strings"),
            ("ownedPaths", [], "ownedPaths must be a nonempty array"),
            ("ownedPaths", "docs/benchmarks/", "ownedPaths must be a nonempty array"),
            ("ownedPaths", [" "], "owned paths must be nonempty strings"),
            ("ownedPaths", ["docs/benchmarks/", ""], "owned paths must be nonempty strings"),
            ("ownedPaths", ["docs/benchmarks/", 7], "owned paths must be nonempty strings"),
            ("acceptance", "", "needs nonempty acceptance"),
        )
        for field, value, message in probes:
            with self.subTest(field=field, value=value):
                self.edit_plan("CS-001", **{field: value})
                self.assert_clean_failure(message)
        plan = self.read_plan()
        del self.task(plan, "CS-001")["acceptance"]
        self.write_plan(plan)
        self.assert_clean_failure("missing fields: ['acceptance']")
        plan = self.read_plan()
        plan["tasks"][3] = "CS-001"
        self.write_plan(plan)
        self.assert_clean_failure("task 3 must be an object")

    # Dependency graph.

    def test_dependency_graph_defects_are_rejected(self) -> None:
        probes = (
            ("CS-002", ["CS-404"], "CS-002 depends on unknown task CS-404"),
            ("CS-002", ["CS-002"], "CS-002 depends on itself"),
            ("CS-002", ["CS-001", "CS-001"], "CS-002 repeats a dependency"),
            ("CS-001", ["CS-F03", "CS-002"], "CS-001 appears before dependency CS-002"),
        )
        for task_id, dependencies, message in probes:
            with self.subTest(task=task_id, dependsOn=dependencies):
                self.edit_plan(task_id, dependsOn=dependencies)
                self.assert_clean_failure(message)

    def test_dependency_on_a_later_wave_is_rejected(self) -> None:
        plan = self.read_plan()
        dependency = self.task(plan, "CS-001")
        dependent = self.task(plan, "CS-002")
        self.assertIn("CS-001", dependent["dependsOn"])
        dependency["wave"] = dependent["wave"] + 1
        self.write_plan(plan)
        self.assert_clean_failure("CS-002 depends on later-wave task CS-001")

    def test_duplicate_task_identity_is_rejected(self) -> None:
        plan = self.read_plan()
        plan["tasks"].append(dict(self.task(plan, "CS-024")))
        self.write_plan(plan)
        self.assert_clean_failure("task IDs must be unique")

    def test_foundation_chain_and_entry_gate_are_fixed(self) -> None:
        self.edit_plan("CS-F03", dependsOn=["CS-F01"])
        self.assert_clean_failure("CS-F03 dependencies differ")
        self.edit_plan("CS-F02", dependsOn=[])
        self.assert_clean_failure("CS-F02 dependencies differ")
        self.edit_plan("CS-001", dependsOn=[])
        self.assert_clean_failure("CS-001 must retain the foundation entry gate")

    # TASKS.md is a synchronized view of every contract field.

    def test_plan_drift_from_task_prose_is_rejected(self) -> None:
        probes = (
            ("title", "Define emergencies", "TASKS title differs from plan/tasks.json for CS-001"),
            ("status", "IN_PROGRESS", "TASKS status differs from plan/tasks.json for CS-001"),
            ("ownedPaths", ["docs/benchmarks/", "src/"], "TASKS ownedPaths differs from plan/tasks.json for CS-001"),
            ("ownedPaths", ["docs/"], "TASKS ownedPaths differs from plan/tasks.json for CS-001"),
            ("acceptance", "Specify observable event labels.", "TASKS acceptance differs from plan/tasks.json for CS-001"),
        )
        for field, value, message in probes:
            with self.subTest(field=field):
                self.edit_plan("CS-001", **{field: value})
                self.assert_clean_failure(message)

    def test_task_prose_drift_from_plan_is_rejected(self) -> None:
        heading = "## CS-001 — Define emergencies and benign confounders"
        probes = (
            (heading, heading + " (revised)", "TASKS title differs"),
            ("- Wave: 1; status: **PLANNED**", "- Wave: 2; status: **PLANNED**", "TASKS wave differs"),
            ("- Wave: 1; status: **PLANNED**", "- Wave: 1; status: **DONE**", "TASKS status differs"),
            ("- Dependencies: CS-F03.", "- Dependencies: CS-F02.", "TASKS dependsOn differs"),
            ("- Owned scope: `docs/benchmarks/`.", "- Owned scope: `docs/benchmarks/`, `tools/`.", "TASKS ownedPaths differs"),
            ("- Owned scope: `docs/benchmarks/`.", "- Owned scope: `docs/`.", "TASKS ownedPaths differs"),
            ("- Acceptance: Specify observable event labels", "- Acceptance: Specify event labels", "TASKS acceptance differs"),
        )
        for old, new, message in probes:
            with self.subTest(old=old, new=new):
                original = (self.root / "TASKS.md").read_text(encoding="utf-8")
                self.replace("TASKS.md", old, new)
                self.assert_clean_failure(message + " from plan/tasks.json for CS-001")
                (self.root / "TASKS.md").write_text(original, encoding="utf-8")

    def test_task_prose_structure_is_exact(self) -> None:
        probes = (
            ("- Wave: 1; status: **PLANNED**", "- Wave 1; status: **PLANNED**", "one exact wave/status line for CS-001"),
            ("- Wave: 1; status: **PLANNED**", "- Wave: " + "9" * 5000 + "; status: **PLANNED**", "one exact wave/status line for CS-001"),
            ("- Dependencies: CS-F03.", "- Dependencies: CS-F03.\n- Dependencies: CS-F02.", "one exact dependency line for CS-001"),
            ("- Dependencies: CS-F03.", "- Dependencies: CS-F03, .", "empty dependency entry for CS-001"),
            ("- Owned scope: `docs/benchmarks/`.", "- Owned: `docs/benchmarks/`.", "one exact owned-scope line for CS-001"),
            ("- Acceptance: Specify observable", "- Accepted: Specify observable", "one exact acceptance line for CS-001"),
        )
        for old, new, message in probes:
            with self.subTest(new=new[:60]):
                original = (self.root / "TASKS.md").read_text(encoding="utf-8")
                self.replace("TASKS.md", old, new)
                self.assert_clean_failure(message)
                (self.root / "TASKS.md").write_text(original, encoding="utf-8")

    def test_task_headings_must_match_plan_order_and_identity(self) -> None:
        original = (self.root / "TASKS.md").read_text(encoding="utf-8")
        self.replace("TASKS.md", "## CS-001 — ", "## CS-099 — ")
        self.assert_clean_failure("TASKS task headings/order differ from plan/tasks.json")
        (self.root / "TASKS.md").write_text(original, encoding="utf-8")
        self.replace("TASKS.md", "## CS-002 — ", "## CS-001 — ")
        self.assert_clean_failure("TASKS repeats heading for CS-001")
        (self.root / "TASKS.md").write_text("# Civic Safelab contributor tasks\n", encoding="utf-8")
        self.assert_clean_failure("TASKS contains no task contract headings")

    # Required documents and navigation.

    def test_missing_or_undecodable_documents_fail_cleanly(self) -> None:
        for relative in ("README.md", "ARCHITECTURE.md", "ROADMAP.md", "TASKS.md", "EXPERIMENTS.md", "SOURCES.md", "STATUS.md"):
            with self.subTest(document=relative):
                path = self.root / relative
                original = path.read_bytes()
                path.write_bytes(original + b"\xff\xfe")
                self.assert_clean_failure(f"cannot read required document {relative}")
                path.unlink()
                self.assert_clean_failure(f"missing required document {relative}")
                path.write_bytes(original)

    def test_readme_navigation_is_required(self) -> None:
        self.replace("README.md", "(plan/tasks.json)", "(plan/tasks.json )")
        self.assert_clean_failure("README navigation is missing (plan/tasks.json)")

    def test_broken_or_escaping_local_links_are_rejected(self) -> None:
        outside = Path(self._temporary.name) / "outside.md"
        outside.write_text("not part of the repository\n", encoding="utf-8")
        probes = (
            ("[missing](docs/no-such-document.md)", "SOURCES.md links to missing local target docs/no-such-document.md"),
            ("[missing](no-such-document.md#section)", "SOURCES.md links to missing local target no-such-document.md#section"),
            ("[long](" + "x" * 5000 + ")", "SOURCES.md links to missing local target xxx"),
            ("[nul](a\u0000b)", "SOURCES.md links to missing local target"),
            ("[outside](../outside.md)", "SOURCES.md links outside the repository: ../outside.md"),
            (f"[outside]({outside})", "SOURCES.md links outside the repository"),
        )
        for link, message in probes:
            with self.subTest(link=link[:40]):
                original = (self.root / "SOURCES.md").read_text(encoding="utf-8")
                self.append("SOURCES.md", f"\n{link}\n")
                self.assert_clean_failure(message)
                (self.root / "SOURCES.md").write_text(original, encoding="utf-8")
        self.append("SOURCES.md", "\n[anchor](#notes) [web](https://example.invalid/x) [file](README.md#first)\n")
        self.assert_passes()

    def test_roadmap_must_declare_every_wave_and_task(self) -> None:
        original = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        self.replace("ROADMAP.md", "## Wave 3: ", "## Phase 3: ")
        self.assert_clean_failure("ROADMAP is missing exact header for declared Wave 3")
        (self.root / "ROADMAP.md").write_text(original, encoding="utf-8")
        self.append("ROADMAP.md", "\n## Wave 3: repeated\n")
        self.assert_clean_failure("ROADMAP repeats an exact Wave header")
        (self.root / "ROADMAP.md").write_text(original.replace("CS-024", "CS-0XX"), encoding="utf-8")
        self.assert_clean_failure("ROADMAP is missing CS-024")
        (self.root / "ROADMAP.md").write_text(original + "\n## Wave " + "9" * 5000 + ": not a wave\n", encoding="utf-8")
        self.assert_passes()

    def test_truncated_status_table_fails_cleanly(self) -> None:
        path = self.root / "STATUS.md"
        content = path.read_text(encoding="utf-8")
        marker = "| `CS-F03`"
        path.write_text(content[: content.index(marker) + len(marker)], encoding="utf-8")
        self.assert_clean_failure("STATUS does not reflect all three tasks as DONE")


if __name__ == "__main__":
    unittest.main()
