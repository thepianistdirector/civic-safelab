"""Validate owner-attested review receipts using only the trusted default checkout."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
REPO = "thepianistdirector/civic-safelab"
WORKFLOW = "review-bound.yml"
PROBE = "review-bound-probe"
SUBMIT = "review-bound"
PLAN = "binding author reviewers"
HISTORICAL_AUTHORS = {"gpt-6.2-astra": "openai"}
FAMILIES = {"openai", "anthropic", "google"}


class Hold(ValueError):
    """Missing, inconsistent or unsupported evidence blocks integration."""


def require(ok, reason="invalid review evidence"):
    if not ok:
        raise Hold(reason)


def fields(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), "unexpected receipt fields")


def identifier(value, width):
    require(type(value) is str and re.fullmatch(f"[0-9a-f]{{{width}}}", value)
            and value != "0" * width, "invalid revision or digest")
    return value


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def fingerprint(plan):
    return hashlib.sha256(canonical(plan).encode()).hexdigest()


def family(person, models, *, author=False):
    fields(person, "model effort")
    name = person["model"]
    require(type(name) is str and name != "gemini-4-neon-medium"
            and person["effort"] in ("high", "xhigh"), "unsupported model or effort")
    known = models.get(name)
    if author and name in HISTORICAL_AUTHORS:
        known = HISTORICAL_AUTHORS[name]
    require(known in FAMILIES, "unrecognized model identity")
    return known


def check_plan(plan, live, models):
    fields(plan, PLAN)
    require(canonical(plan["binding"]) == canonical(live), "stale pull request or CI")
    builder = family(plan["author"], models, author=True)
    people = plan["reviewers"]
    require(type(people) is list and len(people) == 2, "two reviewers required")
    require({family(p, models) for p in people} == FAMILIES - {builder},
            "independent reviewer families required")


def evidence(item, seen):
    value = identifier(item["evidence"], 64)
    require(value not in seen, "reused evidence")
    seen.add(value)


def history(record, live, models, common, seen):
    rounds = record["rounds"]
    require(type(rounds) is list and len(rounds) == 3, "three rounds required")
    findings = set()
    last = None
    for i, row in enumerate(rounds, 1):
        fields(row, "number head base mergeBase opus astra findings")
        require(type(row["number"]) is int and row["number"] == i)
        head, base = identifier(row["head"], 40), identifier(row["base"], 40)
        require(common(base, head) == identifier(row["mergeBase"], 40), "wrong reviewed base")
        if last and last != head:
            require(common(last, head) == last, "unrelated reviewed revision")
        last = head
        for key, name, verdicts in (
            ("opus", "claude-opus-5-5", ("APPROVE", "CHANGES", "NEEDS_EVIDENCE")),
            ("astra", "gpt-6.3-astra", ("CLEAR", "FINDINGS")),
        ):
            entry = row[key]
            fields(entry, "model effort verdict evidence")
            family(dict(model=entry["model"], effort=entry["effort"]), models)
            require(entry["model"] == name and entry["verdict"] in verdicts,
                    "incomplete or mislabeled round")
            evidence(entry, seen)
        ids = row["findings"]
        require(type(ids) is list and all(type(x) is str and x.strip() for x in ids))
        require(len(ids) == len(set(ids)))
        adverse = row["opus"]["verdict"] != "APPROVE" or row["astra"]["verdict"] != "CLEAR"
        require(bool(ids) == adverse, "missing or contradictory findings")
        findings.update(ids)

    fix = record["correction"]
    fields(fix, "head reviewed fixes change command before after")
    require(last == fix["reviewed"] and last != live["head"] == fix["head"])
    require(common(last, live["head"]) == last, "correction must descend from R3")
    require(findings and type(fix["fixes"]) is list
            and all(type(x) is str for x in fix["fixes"])
            and sorted(fix["fixes"]) == sorted(findings), "unresolved findings")
    for key in ("command", "change"):
        require(type(fix[key]) is str and fix[key].strip(), "missing correction or test")
    for key, sha, outcome in (("before", last, "FAIL"), ("after", live["head"], "PASS")):
        result = fix[key]
        fields(result, "sha outcome evidence")
        require(result["sha"] == sha and result["outcome"] == outcome)
        evidence(result, seen)


def validate(record, live, models, common):
    """Historical findings never substitute for the two independent current reviews."""
    require(type(record) is dict and record.get("route") in ("APPROVAL", "BUILDER_FIXED"))
    fixed = record["route"] == "BUILDER_FIXED"
    fields(record, PLAN + " route approvals" + (" rounds correction" if fixed else ""))
    check_plan({k: record[k] for k in PLAN.split()}, live, models)
    seen = set()
    if fixed:
        history(record, live, models, common, seen)
    reviews = record["approvals"]
    require(type(reviews) is list and len(reviews) == 2, "two approvals required")
    for person, review in zip(record["reviewers"], reviews):
        fields(review, "model effort verdict head base mergeBase evidence")
        require(review["verdict"] == "APPROVE")
        require(all(review[k] == person[k] for k in ("model", "effort")))
        require(all(review[k] == live[k] for k in ("head", "base", "mergeBase")),
                "approval covers another revision")
        evidence(review, seen)


def get(path):
    url = "repos/" + REPO + ("/" + path if path else "")
    return json.loads(subprocess.check_output(["gh", "api", url], timeout=20))


def publish(head, state, detail):
    run = int(os.environ["GITHUB_RUN_ID"])
    subprocess.run(["gh", "api", "--method", "POST", f"repos/{REPO}/statuses/{head}",
                    "-f", "description=" + detail,
                    "-f", "context=review-bound", "-f", "state=" + state,
                    "-f", f"target_url=https://github.com/{REPO}/actions/runs/{run}"],
                   check=True, stdout=subprocess.DEVNULL, timeout=20)


def common_base(read, base, head):
    return read(f"compare/{base}...{head}")["merge_base_commit"]["sha"]


def snapshot(number, read, *, exact=False):
    require(type(number) is int and number > 0, "missing PR")
    repo = read("")
    require(repo["default_branch"] == "main" and repo["owner"]["type"] == "User")
    policy = identifier(read("git/ref/heads/main")["object"]["sha"], 40)
    pr = read(f"pulls/{number}")
    require(pr["number"] == number and pr["state"] == "open" and not pr["merged"])
    require(pr["head"]["repo"]["id"] == pr["base"]["repo"]["id"] == repo["id"])
    head, base = (identifier(pr[k]["sha"], 40) for k in ("head", "base"))
    target = quote(pr["base"]["ref"], safe="/")
    require(read("git/ref/heads/" + target)["object"]["sha"] == base, "target moved")
    merge_base = identifier(common_base(read, base, head), 40)
    runs = read("actions/workflows/ci.yml/runs?event=pull_request&head_sha=" + head)
    current = [run for run in runs["workflow_runs"] if run["head_sha"] == head
               and any(p["number"] == number and p["head"]["sha"] == head
                       and p["base"]["sha"] == base for p in run["pull_requests"])]
    require(current, "missing CI on this head and base")
    ci = max(current, key=lambda run: run["id"])
    require(ci["conclusion"] == "success", "CI has not passed")
    jobs = read(f"actions/runs/{ci['id']}/jobs")["jobs"]
    require([j["conclusion"] for j in jobs if j["name"] == "validate"
             and j["head_sha"] == head] == ["success"], "missing successful validation")
    binding = dict(pr=number, authorId=pr["user"]["id"], target=pr["base"]["ref"],
                   head=head, base=base, mergeBase=merge_base, policy=policy, ci=ci["id"])
    if exact:
        branch = quote(pr["head"]["ref"], safe="/")
        require(read("git/ref/heads/" + branch)["object"]["sha"] == head, "source moved")
        require(type(pr["body"]) is str, "missing PR description")
        binding["body"] = hashlib.sha256(pr["body"].encode("utf-8")).hexdigest()
    return repo, binding


def trusted_models(policy, read):
    source = read("contents/.github/review-models.json?ref=" + policy)
    data = json.loads(base64.b64decode(source["content"]))
    require(data["schemaVersion"] == 1, "unsupported review policy")
    return data["models"]


def prepare(payload, read, *, exact=False):
    fields(payload, "fingerprint record")
    plan = {k: payload["record"].get(k) for k in PLAN.split()}
    require(fingerprint(plan) == payload["fingerprint"], "plan changed")
    repo, live = snapshot(plan["binding"]["pr"], read, exact=exact)
    models = trusted_models(live["policy"], read)
    check_plan(plan, live, models)
    return repo, live, models


def consume(event, env, read, write, *, exact=False):
    """Keep the offline receipt validator. The workflow exposes only the probe."""
    require(env["GITHUB_EVENT_NAME"] == "repository_dispatch" and env["GITHUB_REPOSITORY"] == REPO)
    require(env["GITHUB_RUN_ATTEMPT"] == "1" and event["action"] in (PROBE, SUBMIT))
    payload = event["client_payload"]
    repo, live, models = prepare(payload, read, exact=exact)
    owner, sender = repo["owner"], event["sender"]
    require(event["repository"]["id"] == repo["id"] and sender["type"] == "User"
            and sender["id"] == owner["id"] and sender["login"] == owner["login"]
            == env["GITHUB_ACTOR"] == env["GITHUB_TRIGGERING_ACTOR"], "owner required")
    require(env["GITHUB_SHA"] == live["policy"], "workflow no longer current")
    record = payload["record"]
    if event["action"] == PROBE:
        fields(record, PLAN)
        return
    try:
        validate(record, live, models, lambda a, b: common_base(read, a, b))
    except Hold:
        write(live["head"], "failure")
        raise
    require(snapshot(live["pr"], read)[1] == live, "pull request moved")
    write(live["head"], "success")


def attest_run(read, owner, policy, run_id, action, token):
    workflow = read("actions/workflows/" + WORKFLOW)
    require(workflow["state"] == "active", "consumer inactive")
    run = read(f"actions/runs/{run_id}")
    require(run["workflow_id"] == workflow["id"] and run["id"] == run_id
            and run["event"] == "repository_dispatch" and run["run_attempt"] == 1
            and run["actor"]["id"] == owner and run["head_sha"] == policy
            and run["display_title"] == f"{action} {token}" and run["conclusion"] == "success",
            "missing successful owner run for this exact plan")
    jobs = read(f"actions/runs/{run_id}/jobs")["jobs"]
    require([j["conclusion"] for j in jobs if j["name"] == "verify"] == ["success"],
            "review consumer did not run")


def preflight(payload, run_id, out, read, *, exact=False):
    fields(payload["record"], PLAN)
    repo, live, _ = prepare(payload, read, exact=exact)
    attest_run(read, repo["owner"]["id"], live["policy"], run_id, PROBE, payload["fingerprint"])
    require(not out.resolve().is_relative_to(ROOT), "receipt must be outside the checkout")
    receipt = dict(probe=run_id, plan=payload["record"])
    with open(out, "x", encoding="utf-8", opener=lambda p, flags: os.open(p, flags, 0o600)) as file:
        file.write(canonical(receipt) + "\n")


def verify(payload, run_id, read):
    """Recheck a status immediately before integration, including after a base change."""
    fields(payload["record"], PLAN)
    repo, live, _ = prepare(payload, read)
    attest_run(read, repo["owner"]["id"], live["policy"], run_id, SUBMIT, payload["fingerprint"])
    statuses = read(f"commits/{live['head']}/status")["statuses"]
    matches = [s for s in statuses if s["context"] == SUBMIT]
    require(len(matches) == 1 and matches[0]["state"] == "success"
            and matches[0]["target_url"] == f"https://github.com/{REPO}/actions/runs/{run_id}",
            "current review-bound status missing")


def planned_model(value):
    name, separator, effort = value.partition("@")
    return dict(model=name, effort=effort if separator else "high")


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("consume")
    plan = sub.add_parser("plan")
    plan.add_argument("number", type=int)
    plan.add_argument("models", nargs=3)
    for name in ("preflight", "verify"):
        cmd = sub.add_parser(name)
        cmd.add_argument("plan", type=Path)
        cmd.add_argument("run", type=int)
        if name == "preflight":
            cmd.add_argument("receipt", type=Path)
    args = parser.parse_args()
    # Isolated mode omits the checkout from the import search path.
    sys.path.insert(0, str(ROOT))
    sys.modules["tools.review_bound"] = sys.modules[__name__]
    from tools import review_comments
    if args.mode == "consume":
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        if os.environ["GITHUB_EVENT_NAME"] == "repository_dispatch":
            require(event["action"] == PROBE, "dispatch is probe-only")
            consume(event, os.environ, get, None, exact=True)
        else:
            review_comments.event(event, os.environ, get, publish)
    elif args.mode == "plan":
        _, live = snapshot(args.number, get, exact=True)
        author, *reviewers = map(planned_model, args.models)
        models = trusted_models(live["policy"], get)
        declared, body = review_comments.declaration(get(f"pulls/{args.number}"), models)
        require(declared == author and body == live["body"], "author or description changed")
        data = dict(binding=live, author=author, reviewers=reviewers)
        check_plan(data, live, models)
        print(canonical(dict(fingerprint=fingerprint(data), record=data)))
    else:
        payload = json.loads(args.plan.read_text(encoding="utf-8"))
        fields(payload, "fingerprint record")
        require(fingerprint(payload["record"]) == payload["fingerprint"])
        owner_id = int(subprocess.check_output(["gh", "api", "user", "--jq", ".id"], timeout=20))
        submission = args.run if args.mode == "verify" else None
        review_comments.precheck(payload["record"], get, owner_id, submission)
        if args.mode == "preflight":
            preflight(payload, args.run, args.receipt, get, exact=True)


if __name__ == "__main__":
    try:
        main()
    except Hold as error:
        sys.exit(f"HOLD: {error}")
    except (OSError, ValueError, TypeError, AttributeError, KeyError, subprocess.SubprocessError):
        sys.exit("HOLD: incomplete event or unavailable evidence")
