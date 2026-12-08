#!/usr/bin/env python3
"""Validate Civic Safelab's Tanduna contributor quests without third-party packages."""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
QUESTS_PATH = ROOT / "tanduna" / "quests.json"
PLAN_PATH = ROOT / "plan" / "tasks.json"
ALLOWED_DIFFICULTIES = {"easy", "medium", "hard"}
ALLOWED_SIZES = {"XS", "S", "M", "L"}
REQUIRED_QUEST_FIELDS = {
    "id",
    "title",
    "milestone",
    "difficulty",
    "size",
    "tier",
    "good_first_issue",
    "labels",
    "depends_on",
    "objective",
    "acceptance_criteria",
    "scope_paths",
    "test_command",
    "expected_deliverable",
    "github_issue",
}


class QuestError(ValueError):
    """Raised when tanduna/quests.json violates the contributor quest contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise QuestError(message)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise QuestError(f"cannot load {path.relative_to(ROOT)}: {error}") from error
    require(isinstance(value, dict), f"{path.relative_to(ROOT)} root must be an object")
    return value


def validate_quests(data: dict[str, Any], plan: dict[str, Any]) -> None:
    require(type(data.get("schemaVersion")) is int and data["schemaVersion"] == 1, "schemaVersion must be integer 1")
    require(data.get("project") == "civic-safelab", "project must be civic-safelab")
    require(
        data.get("repository") == "https://github.com/thepianistdirector/civic-safelab",
        "repository must match https://github.com/thepianistdirector/civic-safelab",
    )
    quests = data.get("quests")
    require(isinstance(quests, list), "quests must be an array")
    require(6 <= len(quests) <= 12, f"expected 6-12 contributor quests, found {len(quests)}")

    plan_tasks = {task["id"]: task for task in plan.get("tasks", []) if isinstance(task, dict) and "id" in task}
    seen_ids: set[str] = set()
    seen_issues: set[str] = set()
    repo_url = data["repository"]
    issue_pattern = re.compile(rf"^{re.escape(repo_url)}/issues/[1-9][0-9]*\Z")

    for index, quest in enumerate(quests):
        require(isinstance(quest, dict), f"quest {index} must be an object")
        missing = REQUIRED_QUEST_FIELDS - set(quest)
        require(not missing, f"quest {index} missing required fields: {sorted(missing)}")

        qid = quest["id"]
        require(isinstance(qid, str) and bool(qid.strip()), f"quest {index} has invalid id")
        require(qid not in seen_ids, f"duplicate quest id {qid}")
        seen_ids.add(qid)
        require(qid in plan_tasks, f"quest {qid} does not exist in plan/tasks.json")

        for text_field in ("title", "milestone", "tier", "objective", "test_command", "expected_deliverable", "github_issue"):
            val = quest[text_field]
            require(isinstance(val, str) and bool(val.strip()), f"{qid} {text_field} must be a non-empty string")

        issue_url = quest["github_issue"]
        require(bool(issue_pattern.fullmatch(issue_url)), f"{qid} github_issue {issue_url!r} must match {repo_url}/issues/<n>")
        require(issue_url not in seen_issues, f"duplicate github_issue URL {issue_url}")
        seen_issues.add(issue_url)

        require(quest["difficulty"] in ALLOWED_DIFFICULTIES, f"{qid} difficulty must be one of {sorted(ALLOWED_DIFFICULTIES)}")
        require(quest["size"] in ALLOWED_SIZES, f"{qid} size must be one of {sorted(ALLOWED_SIZES)}")
        require(isinstance(quest["good_first_issue"], bool), f"{qid} good_first_issue must be a boolean")

        for list_field in ("labels", "acceptance_criteria", "scope_paths"):
            items = quest[list_field]
            require(isinstance(items, list) and bool(items), f"{qid} {list_field} must be a non-empty array")
            require(all(isinstance(item, str) and bool(item.strip()) for item in items), f"{qid} {list_field} items must be non-empty strings")

        require("quest" in quest["labels"], f"{qid} labels must include 'quest'")
        if quest["good_first_issue"]:
            require("good first issue" in quest["labels"], f"{qid} marked good_first_issue must include 'good first issue' label")

        depends_on = quest["depends_on"]
        require(isinstance(depends_on, list), f"{qid} depends_on must be an array")
        require(len(depends_on) == len(set(depends_on)), f"{qid} repeats a dependency")
        for dep in depends_on:
            require(isinstance(dep, str) and dep in plan_tasks, f"{qid} depends on unknown task {dep}")
            require(dep != qid, f"{qid} cannot depend on itself")

        plan_task = plan_tasks[qid]
        require(
            quest["title"] == plan_task["title"],
            f"{qid} title {quest['title']!r} does not match plan title {plan_task['title']!r}",
        )
        require(
            depends_on == plan_task["dependsOn"],
            f"{qid} depends_on {depends_on} does not match plan dependsOn {plan_task['dependsOn']}",
        )
        require(
            quest["milestone"] == f"W{plan_task['wave']}",
            f"{qid} milestone {quest['milestone']} does not match plan wave W{plan_task['wave']}",
        )
        require(
            set(quest["scope_paths"]) == set(plan_task["ownedPaths"]),
            f"{qid} scope_paths {quest['scope_paths']} must equal plan ownedPaths {plan_task['ownedPaths']}",
        )


def run_self_checks(data: dict[str, Any], plan: dict[str, Any]) -> None:
    bad_empty = copy.deepcopy(data)
    bad_empty["quests"][0]["acceptance_criteria"] = []
    try:
        validate_quests(bad_empty, plan)
    except QuestError:
        pass
    else:
        raise QuestError("self-check failed: empty acceptance_criteria was not rejected")

    bad_id = copy.deepcopy(data)
    bad_id["quests"][0]["id"] = "CS-999"
    try:
        validate_quests(bad_id, plan)
    except QuestError:
        pass
    else:
        raise QuestError("self-check failed: unknown task id was not rejected")

    bad_scope = copy.deepcopy(data)
    bad_scope["quests"][0]["scope_paths"].append("extra/")
    try:
        validate_quests(bad_scope, plan)
    except QuestError:
        pass
    else:
        raise QuestError("self-check failed: extra scope_paths entry was not rejected")

    bad_issue = copy.deepcopy(data)
    bad_issue["quests"][1]["github_issue"] = bad_issue["quests"][0]["github_issue"]
    try:
        validate_quests(bad_issue, plan)
    except QuestError:
        pass
    else:
        raise QuestError("self-check failed: duplicate github_issue was not rejected")

    bad_issue_nl = copy.deepcopy(data)
    bad_issue_nl["quests"][1]["github_issue"] = bad_issue_nl["quests"][0]["github_issue"] + "\n"
    try:
        validate_quests(bad_issue_nl, plan)
    except QuestError:
        pass
    else:
        raise QuestError("self-check failed: trailing-newline github_issue was not rejected")


def main() -> int:
    try:
        plan = load_json(PLAN_PATH)
        data = load_json(QUESTS_PATH)
        validate_quests(data, plan)
        run_self_checks(data, plan)
    except QuestError as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 1

    print(f"OK: {len(data['quests'])} Tanduna contributor quests validated against plan/tasks.json (with negative self-checks).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
