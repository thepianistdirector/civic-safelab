#!/usr/bin/env python3
"""Validate Civic Safelab's documentation plan without third-party packages."""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "plan" / "tasks.json"
FOUNDATION_IDS = ("CS-F01", "CS-F02", "CS-F03")
ORIGINAL_IDS = tuple(f"CS-{number:03d}" for number in range(1, 25))
FOUNDATION_STATES = {"READY_FOR_REVIEW", "DONE"}
ALLOWED_STATES = {
    "PLANNED",
    "READY_FOR_REVIEW",
    "DONE",
    "IN_PROGRESS",
    "IN PROGRESS",
    "IMPLEMENTED",
    "AUTOMATED_PASS",
    "AUTOMATED PASS",
    "RUNTIME_VERIFIED",
    "RUNTIME VERIFIED",
    "USER_VALIDATED",
    "USER VALIDATED",
    "RELEASE_VERIFIED",
    "RELEASE VERIFIED",
    "NOT_TESTED",
    "NOT TESTED",
    "BLOCKED",
    "FAILED",
    "CANCELLED",
    "HOLD",
}
REQUIRED_FOUNDATION_DEPENDENCIES = {
    "CS-F01": (),
    "CS-F02": ("CS-F01",),
    "CS-F03": ("CS-F02",),
}
REQUIRED_DOCUMENTS = (
    "README.md",
    "ARCHITECTURE.md",
    "ROADMAP.md",
    "TASKS.md",
    "EXPERIMENTS.md",
    "SOURCES.md",
    "STATUS.md",
)


class PlanError(ValueError):
    """Raised when the plan contract is inconsistent."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PlanError(message)


def load_plan() -> dict[str, Any]:
    try:
        value = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as error:
        # ValueError covers JSON syntax and invalid UTF-8; deep nesting raises RecursionError.
        raise PlanError(f"cannot parse {PLAN_PATH.relative_to(ROOT)}: {error}") from error
    require(isinstance(value, dict), "plan root must be an object")
    return value


def validate_task_fields(tasks: list[dict[str, Any]]) -> None:
    required_fields = {"id", "wave", "title", "status", "dependsOn", "ownedPaths", "acceptance"}
    for index, task in enumerate(tasks):
        require(isinstance(task, dict), f"task {index} must be an object")
        missing = required_fields - set(task)
        require(not missing, f"task {index} missing fields: {sorted(missing)}")

        task_id = task["id"]
        require(isinstance(task_id, str) and bool(task_id.strip()), f"task {index} has invalid id")
        require(
            isinstance(task["wave"], int) and not isinstance(task["wave"], bool) and task["wave"] >= 0,
            f"{task_id} wave must be a nonnegative integer",
        )
        require(
            isinstance(task["title"], str) and bool(task["title"].strip()),
            f"{task_id} title must be a nonempty string",
        )
        require(
            isinstance(task["status"], str) and task["status"] in ALLOWED_STATES,
            f"{task_id} has unsupported status",
        )
        require(isinstance(task["dependsOn"], list), f"{task_id} dependsOn must be an array")
        require(
            all(isinstance(dependency, str) and bool(dependency.strip()) for dependency in task["dependsOn"]),
            f"{task_id} dependencies must be nonempty strings",
        )
        require(
            isinstance(task["ownedPaths"], list) and bool(task["ownedPaths"]),
            f"{task_id} ownedPaths must be a nonempty array",
        )
        require(
            all(isinstance(path, str) and bool(path.strip()) for path in task["ownedPaths"]),
            f"{task_id} owned paths must be nonempty strings",
        )
        require(
            isinstance(task["acceptance"], str) and bool(task["acceptance"].strip()),
            f"{task_id} needs nonempty acceptance",
        )


def validate_graph(tasks: list[dict[str, Any]]) -> None:
    ids = [task["id"] for task in tasks]
    require(len(ids) == len(set(ids)), "task IDs must be unique")
    by_id = {task["id"]: task for task in tasks}
    position = {task_id: index for index, task_id in enumerate(ids)}

    for task in tasks:
        task_id = task["id"]
        dependencies = task["dependsOn"]
        require(len(dependencies) == len(set(dependencies)), f"{task_id} repeats a dependency")
        for dependency in dependencies:
            require(dependency in by_id, f"{task_id} depends on unknown task {dependency}")
            require(dependency != task_id, f"{task_id} depends on itself")
            require(position[dependency] < position[task_id], f"{task_id} appears before dependency {dependency}")
            require(
                by_id[dependency]["wave"] <= task["wave"],
                f"{task_id} depends on later-wave task {dependency}",
            )

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise PlanError(f"dependency cycle reaches {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in by_id[task_id]["dependsOn"]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in ids:
        visit(task_id)


def parse_tasks_markdown(content: str) -> dict[str, dict[str, Any]]:
    heading_pattern = re.compile(r"^## (?P<id>CS-\S+) — (?P<title>[^\n]+)$", re.MULTILINE)
    headings = list(heading_pattern.finditer(content))
    require(headings, "TASKS contains no task contract headings")
    parsed: dict[str, dict[str, Any]] = {}

    for index, heading in enumerate(headings):
        task_id = heading.group("id")
        require(task_id not in parsed, f"TASKS repeats heading for {task_id}")
        section_end = headings[index + 1].start() if index + 1 < len(headings) else len(content)
        section = content[heading.end() : section_end]

        wave_status = re.findall(r"^- Wave: ([0-9]{1,9}); status: \*\*([^*]+)\*\*; .+$", section, re.MULTILINE)
        dependencies = re.findall(r"^- Dependencies: (.+)\.$", section, re.MULTILINE)
        owned_scopes = re.findall(r"^- Owned scope: (.+)$", section, re.MULTILINE)
        acceptances = re.findall(r"^- Acceptance: (.+)$", section, re.MULTILINE)
        require(len(wave_status) == 1, f"TASKS needs one exact wave/status line for {task_id}")
        require(len(dependencies) == 1, f"TASKS needs one exact dependency line for {task_id}")
        require(len(owned_scopes) == 1, f"TASKS needs one exact owned-scope line for {task_id}")
        require(len(acceptances) == 1, f"TASKS needs one exact acceptance line for {task_id}")

        dependency_text = dependencies[0]
        parsed_dependencies = [] if dependency_text == "none" else [
            dependency.strip() for dependency in dependency_text.split(",")
        ]
        require(
            all(parsed_dependencies),
            f"TASKS has an empty dependency entry for {task_id}",
        )
        parsed[task_id] = {
            "title": heading.group("title"),
            "wave": int(wave_status[0][0]),
            "status": wave_status[0][1],
            "dependsOn": parsed_dependencies,
            "ownedPaths": re.findall(r"`([^`]+)`", owned_scopes[0]),
            "acceptance": acceptances[0],
        }

    return parsed


def validate_tasks_markdown(tasks: list[dict[str, Any]], content: str) -> None:
    parsed = parse_tasks_markdown(content)
    expected_ids = [task["id"] for task in tasks]
    require(list(parsed) == expected_ids, "TASKS task headings/order differ from plan/tasks.json")

    for task in tasks:
        task_id = task["id"]
        prose = parsed[task_id]
        for field in ("title", "wave", "status", "dependsOn", "ownedPaths", "acceptance"):
            require(
                prose[field] == task[field],
                f"TASKS {field} differs from plan/tasks.json for {task_id}",
            )


def validate_documents(tasks: list[dict[str, Any]], foundation_state: str) -> None:
    texts: dict[str, str] = {}
    for relative in REQUIRED_DOCUMENTS:
        path = ROOT / relative
        require(path.is_file(), f"missing required document {relative}")
        try:
            texts[relative] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise PlanError(f"cannot read required document {relative}: {error}") from error

    readme_targets = (
        "(ARCHITECTURE.md)",
        "(ROADMAP.md)",
        "(TASKS.md)",
        "(EXPERIMENTS.md)",
        "(SOURCES.md)",
        "(STATUS.md)",
        "(plan/tasks.json)",
    )
    for target in readme_targets:
        require(target in texts["README.md"], f"README navigation is missing {target}")

    for relative, content in texts.items():
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = target.split("#", 1)[0]
            try:
                resolved = ((ROOT / relative).parent / target_path).resolve()
                present = resolved.exists()
            except (OSError, ValueError):
                # For example a name too long for the filesystem: not a usable target.
                resolved, present = None, False
            require(present, f"{relative} links to missing local target {target[:120]}")
            require(
                resolved == ROOT or ROOT in resolved.parents,
                f"{relative} links outside the repository: {target[:120]}",
            )

    roadmap_wave_headers = re.findall(r"^## Wave ([0-9]{1,9}): [^\n]+$", texts["ROADMAP.md"], re.MULTILINE)
    require(
        len(roadmap_wave_headers) == len(set(roadmap_wave_headers)),
        "ROADMAP repeats an exact Wave header",
    )
    declared_waves = {task["wave"] for task in tasks}
    header_waves = {int(wave) for wave in roadmap_wave_headers}
    for wave in sorted(declared_waves):
        require(wave in header_waves, f"ROADMAP is missing exact header for declared Wave {wave}")

    validate_tasks_markdown(tasks, texts["TASKS.md"])
    for task in tasks:
        task_id = task["id"]
        require(task_id in texts["ROADMAP.md"], f"ROADMAP is missing {task_id}")

    expected_status_fragments = {
        "README.md": f"| 0 | Architecture and research-programme foundation | `{foundation_state}` |",
        "ROADMAP.md": f"Current disposition: all three are `{foundation_state}`",
        "TASKS.md": f"The three Wave 0 foundation tasks are **{foundation_state}**",
    }
    for relative, fragment in expected_status_fragments.items():
        require(fragment in texts[relative], f"{relative} does not reflect foundation state {foundation_state}")

    status_rows = sum(
        f"| `CS-F0{number}`" in texts["STATUS.md"]
        and f"| `{foundation_state}` |" in texts["STATUS.md"].split(f"| `CS-F0{number}`", 1)[1].split("\n", 1)[0]
        for number in range(1, 4)
    )
    require(status_rows == 3, f"STATUS does not reflect all three tasks as {foundation_state}")


def validate_plan(plan: dict[str, Any]) -> str:
    require(type(plan.get("schemaVersion")) is int and plan["schemaVersion"] == 1, "schemaVersion must be integer 1")
    require(plan.get("project") == "civic-safelab", "project must be civic-safelab")
    require(
        isinstance(plan.get("contractVersion"), str) and bool(plan["contractVersion"]),
        "contractVersion must be a non-empty string",
    )
    try:
        state_authority = (PLAN_PATH.parent / str(plan.get("stateAuthority", ""))).resolve()
    except (OSError, ValueError):
        state_authority = None
    require(state_authority == (ROOT / "STATUS.md").resolve(), "STATUS.md must be state authority")

    tasks = plan.get("tasks")
    require(isinstance(tasks, list), "tasks must be an array")
    require(len(tasks) >= 27, f"expected at least the 27 foundation/base tasks, found {len(tasks)}")

    validate_task_fields(tasks)

    ids = tuple(task["id"] for task in tasks)
    missing_base_ids = set(FOUNDATION_IDS + ORIGINAL_IDS) - set(ids)
    require(not missing_base_ids, f"missing foundation/base task IDs: {sorted(missing_base_ids)}")
    by_id = {task["id"]: task for task in tasks}

    foundation_states = {by_id[task_id]["status"] for task_id in FOUNDATION_IDS}
    require(len(foundation_states) == 1, "foundation tasks must transition coherently")
    foundation_state = next(iter(foundation_states))
    require(foundation_state in FOUNDATION_STATES, "foundation tasks must be READY_FOR_REVIEW or DONE")

    for task_id, expected in REQUIRED_FOUNDATION_DEPENDENCIES.items():
        actual = tuple(by_id[task_id]["dependsOn"])
        require(actual == expected, f"{task_id} dependencies differ: expected {expected}, found {actual}")
    require("CS-F03" in by_id["CS-001"]["dependsOn"], "CS-001 must retain the foundation entry gate")

    validate_graph(tasks)
    validate_documents(tasks, foundation_state)
    return foundation_state


def validate_cycle_self_check(tasks: list[dict[str, Any]]) -> None:
    invalid = copy.deepcopy(tasks)
    invalid[0]["dependsOn"] = ["CS-F03"]
    try:
        validate_graph(invalid)
    except PlanError:
        return
    raise PlanError("cycle self-check failed to reject an invalid graph")


def validate_negative_wave_self_check(tasks: list[dict[str, Any]]) -> None:
    invalid = copy.deepcopy(tasks)
    invalid[0]["wave"] = -1
    try:
        validate_task_fields(invalid)
    except PlanError:
        return
    raise PlanError("negative-wave self-check failed to reject an invalid task")


def validate_tasks_prose_self_check(tasks: list[dict[str, Any]]) -> None:
    content = (ROOT / "TASKS.md").read_text(encoding="utf-8")
    first = tasks[0]
    alternate_status = "DONE" if first["status"] != "DONE" else "READY_FOR_REVIEW"
    status_drift = content.replace(
        f'status: **{first["status"]}**',
        f"status: **{alternate_status}**",
        1,
    )
    dependency_drift = content.replace("- Dependencies: none.", "- Dependencies: CS-F03.", 1)
    owned_scope_drift = content.replace("- Owned scope: `", "- Owned scope: `drift/`, `", 1)

    for label, invalid in (
        ("status", status_drift),
        ("dependency", dependency_drift),
        ("owned scope", owned_scope_drift),
    ):
        require(invalid != content, f"task-prose self-check could not create {label} drift")
        try:
            validate_tasks_markdown(tasks, invalid)
        except PlanError:
            continue
        raise PlanError(f"task-prose self-check failed to reject {label} drift")


def main() -> int:
    try:
        plan = load_plan()
        foundation_state = validate_plan(plan)
        validate_cycle_self_check(plan["tasks"])
        validate_negative_wave_self_check(plan["tasks"])
        validate_tasks_prose_self_check(plan["tasks"])
    except PlanError as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(plan['tasks'])} tasks across Waves "
        f"{min(task['wave'] for task in plan['tasks'])}-{max(task['wave'] for task in plan['tasks'])}; "
        f"foundation {foundation_state}; "
        "DAG, document/task consistency and invalid cycle/wave/prose-drift self-checks valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
