"""Read original owner attestations. No command or program in a record is executed."""
import hashlib
import json
import re

from tools import review_bound as gate

require = gate.require
OPUS = "claude-opus-5-5"
ASTRA = "gpt-6.3-astra"
MARKER = "<!-- review-bound v1 -->"
MISSING = "Need two independent cross-family approvals"

# Key by PR, round and reviewed SHA. The sealed receipts identify reports, not
# historical PR descriptions. No authenticated per-round body pins were supplied.
CORRECTION_BODIES: dict[tuple[int, int, str], str] = {}

# The final pair is pinned in grouped-reviews.json. Earlier corrected rounds
# also have known literal heads and outcomes in this project's evidence ledger.
EARLIER = {
    24: (("7fec062a5d25a60ab0e8b7b6afc710b55c413233", "APPROVE", "FINDINGS"),
         ("7b0d9fe649e81c3925f67a2e3df39d6127261839", "APPROVE", "CLEAR")),
    30: (("530dff2f6fe9cd075542fbfa6ed9cb0ed5bd6c2f", "CHANGES", "FINDINGS"),
         ("1b556764d2ff3ad2ada3aa0ff6fbb4bb4c35a92a", "CHANGES", "FINDINGS")),
}


def rounds(number, pin):
    return (*EARLIER.get(number, (None, None)), (pin["reviewed"], pin["opus"], pin["astra"]))


def positive(n):
    return type(n) is int and n > 0


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate evidence field")
    return obj


def invalid_number(_):
    raise gate.Hold("non-JSON number")


def owner_records(comments, owner):
    records = {}
    for c in comments:
        if c["user"]["id"] != owner["id"] or c["user"]["login"] != owner["login"]:
            continue
        text = c["body"].strip()
        if not text.startswith(MARKER):
            continue
        key = c["id"]
        require(positive(key) and key not in records and c["user"]["type"] == "User"
                and c["created_at"] and c["created_at"] == c["updated_at"], "edited owner record")
        block = re.fullmatch(re.escape(MARKER) + r"\s*```json\s+(.*?)\s*```", text, re.S)
        require(block and text.count("```") == 2, "malformed owner record")
        try:
            row = json.loads(block[1], object_pairs_hook=unique, parse_constant=invalid_number)
        except (ValueError, RecursionError):
            raise gate.Hold("malformed owner JSON") from None
        require(type(row) is dict and row, "missing evidence")
        records[key] = row
    return dict(sorted(records.items()))


def declaration(pr, models):
    body = pr["body"]
    require(type(body) is str)
    def one(key):
        entries = [line[len(key):].strip() for line in body.splitlines() if line.startswith(key)]
        require(len(entries) == 1, "exact author and effort required")
        return entries[0]
    person = dict(model=one("Built-by:"), effort=one("Built-by-effort:"))
    gate.family(person, models)
    return person, hashlib.sha256(body.encode("utf-8")).hexdigest()


def matches(row, expected):
    return all(type(row.get(k)) is type(v) and row[k] == v for k, v in expected.items())


def check_ci(final, live, read):
    run_id = final["check_run_id"]
    require(positive(run_id) and run_id == live["ci"])
    require(type(final["checks"]) is str and final["checks"].strip())
    commit = read("commits/" + live["head"])
    require(commit["sha"] == live["head"] and
            [p["sha"] for p in commit["parents"]] == [final["reviewed_parent"]])
    run = read(f"actions/runs/{run_id}")
    require(matches(run, dict(id=run_id, event="pull_request", status="completed",
                              path=".github/workflows/ci.yml", head_sha=live["head"],
                              conclusion="success")))
    require(all((run.get(k) or {}).get("full_name") == gate.REPO
                for k in ("repository", "head_repository")))
    require(any(p["number"] == live["pr"] and p["head"]["sha"] == live["head"]
                for p in run["pull_requests"]))


def proof(final, live, findings, seen, read):
    fixes = final["fixes"]
    require(findings and type(fixes) is list)
    for fix in fixes:
        gate.fields(fix, "id finding correction test before after")
        require(all(type(v) is str and v.strip() for v in fix.values()))
        require(fix["id"] in findings and fix["before"].strip() != fix["after"].strip())
        findings.remove(fix["id"])
    require(not findings, "unresolved findings")
    for key, sha, outcome in (("before", final["reviewed_parent"], "FAIL"),
                              ("after", live["head"], "PASS")):
        gate.fields(final[key], "sha outcome evidence")
        require(matches(final[key], dict(sha=sha, outcome=outcome)))
        gate.evidence(final[key], seen)
    check_ci(final, live, read)


def archived(records, owner, live, binding, archive, read):
    number = live["pr"]
    require(number in (20, 22, 23, 24, 30) and live["authorId"] == owner["id"])
    require(binding["author_model"] == ASTRA and archive.get("repository") == gate.REPO)
    pin = archive["pulls"][str(number)]
    fixed = number in EARLIER
    require((pin["opus"], pin["astra"]) == ("APPROVE", "FINDINGS" if fixed else "CLEAR"))
    require(pin["candidate"] == live["head"] and pin["base"] == live["mergeBase"])
    final_id = max(records)
    final = records[final_id]
    require(matches(final, dict(binding, repo=gate.REPO, pull_number=number, round=3,
                                kind="builder_correction" if fixed else "grouped_review",
                                verdict="BUILDER_FIXED" if fixed else "RECORDED",
                                mode="neon-quota-outage", evidence_sha256=pin["digest"],
                                quota_evidence_sha256=archive["quotaEvidence"])))
    require("reviewer_model" not in final and pin["round"] == 3)
    seen = set()
    for value in (pin["digest"], archive["quotaEvidence"]):
        gate.evidence({"evidence": value}, seen)
    if fixed:
        require(final["reviewed_parent"] == pin["reviewed"] != live["head"])
        steps = final["rounds"]
        require(type(steps) is list and len(steps) == 3)
    else:
        require(pin["reviewed"] == live["head"])
        steps = [final]
    references, findings = [], set()
    previous = None
    for index, step in enumerate(steps, 1 if fixed else 3):
        head, technical, supplemental = rounds(number, pin)[index-1]
        base = gate.identifier(gate.common_base(read, live["base"], head), 40)
        require(matches(step, dict(round=index, head_sha=head, base_sha=base)))
        if index == 3:
            require(base == pin["base"])
        if previous and previous != head:
            require(gate.common_base(read, previous, head) == previous)
        previous = head
        body = binding["pr_body_sha256"]
        if fixed:
            body = gate.identifier(CORRECTION_BODIES.get((number, index, head)), 64)
        for link, source, name, verdict in (("technical", "opus", OPUS, technical),
                                            ("supplementary", "astra", ASTRA, supplemental)):
            ref = step[link]
            require(positive(ref) and ref in records)
            references.append(ref)
            row = records[ref]
            expected = dict(reviewer_model=name, author_model=ASTRA, round=index,
                            author_effort=binding["author_effort"], verdict=verdict,
                            head_sha=head, base_sha=base, review_id=archive["sources"][str(index)][source])
            require(matches(row, expected) and row["effort"] in ("high", "xhigh"))
            gate.evidence({"evidence": row["review_id"]}, seen)
            require(gate.identifier(row["pr_body_sha256"], 64) == body,
                    "description differs from reviewed revision")
            if not fixed or "evidence_sha256" in row:
                gate.identifier(row["evidence_sha256"], 64)
                if index == 3:
                    require(row["evidence_sha256"] == pin["digest"])
            ids = row["findings"]
            require(type(ids) is list and all(type(x) is str and x.strip() for x in ids))
            require(len(set(ids)) == len(ids) and bool(ids) == (verdict not in ("APPROVE", "CLEAR")))
            findings.update(ids)
    # No owner record may supersede, interrupt or follow the referenced sequence.
    require(list(records)[-len(references)-1:] == references + [final_id], "superseded evidence")
    require(not any(row.get("head_sha") == live["head"] for key, row in records.items()
                    if key < references[0]), "unreferenced candidate evidence")
    if fixed:
        proof(final, live, findings, seen, read)


def decide(pr, owner, live, models, archive, comments, read):
    require(live["pr"] != 31 and live["authorId"] == pr["user"]["id"], "policy PR excluded")
    person, body = declaration(pr, models)
    require("body" not in live or body == live["body"], "description changed")
    author = gate.family(person, models)
    binding = dict(author_model=person["model"], author_effort=person["effort"],
                   head_sha=live["head"], target_sha=live["base"], base_sha=live["mergeBase"],
                   pr_body_sha256=body)
    records = owner_records(comments, owner)
    # A disposition on this exact head always requires the complete archive.
    # A superseded disposition separates history from fresh ordinary votes.
    cutoff = 0
    for key, row in records.items():
        if (row.get("kind") in ("builder_correction", "grouped_review")
                or row.get("verdict") == "BUILDER_FIXED"):
            if gate.identifier(row.get("head_sha"), 40) == live["head"]:
                require(models.get(ASTRA) == "openai" and models.get(OPUS) == "anthropic")
                archived(records, owner, live, binding, archive, read)
                return
            cutoff = key
    votes = {}
    for key, row in records.items():
        if key <= cutoff:
            continue
        if type(row.get("head_sha")) is not str or not re.fullmatch(r"[a-f0-9]{40}", row["head_sha"]):
            votes.clear()
            continue
        if row["head_sha"] != live["head"]:
            continue
        name = row.get("reviewer_model")
        family = models.get(name) if type(name) is str else None
        if family not in gate.FAMILIES:
            votes.clear()
            continue
        if row.get("verdict") in ("FINDINGS", "UNVERIFIED"):
            votes.clear()
            continue
        votes.pop(family, None)
        if (family != author and matches(row, binding) and row.get("verdict") == "APPROVE"
                and positive(row.get("round")) and row["round"] <= 3 and row.get("findings") == []):
            gate.family(dict(model=name, effort=row.get("effort")), models)
            votes[family] = (name, row["effort"], gate.identifier(row.get("evidence_sha256"), 64))
    require(set(votes) == gate.FAMILIES - {author} and len({v[2] for v in votes.values()}) == 2,
            MISSING)
    return {(name, effort) for name, effort, _ in votes.values()}


def pages(path, read):
    for page in range(1, 101):
        items = read(f"{path}per_page=100&page={page}")
        require(type(items) is list)
        yield from items
        if len(items) < 100:
            return
    raise gate.Hold("incomplete GitHub evidence")


def matching(head, read):
    return [pr["number"] for pr in pages("pulls?state=open&", read) if pr["head"]["sha"] == head]


def status_key(pr, live):
    return gate.fingerprint([live, pr["body"]])


def revocation(number):
    return f"Owner evidence changed on PR #{number}"


def check_revocations(number, head, read):
    """The latest status alone can hide a removal. History can only veto."""
    for status in pages(f"commits/{head}/statuses?", read):
        if status["context"] == gate.SUBMIT:
            require(type(status["description"]) is str and status["description"] != revocation(number),
                    "owner evidence changed on this revision")


def changed_record(payload):
    if payload["action"] not in ("edited", "deleted"):
        return False
    changed = payload["comment"]
    if changed["user"]["id"] != payload["repository"]["owner"]["id"]:
        return False
    old = payload.get("changes", {}).get("body", {}).get("from")
    if payload["action"] == "edited" and type(old) is not str:
        return True  # Cannot rule out removal of a marker.
    return any(body.strip().startswith(MARKER) for body in (old or "", changed["body"]))


def event(payload, env, read, write):
    """Use notifications only to locate an open PR. Read all evidence afresh."""
    import subprocess
    require(env["GITHUB_REPOSITORY"] == gate.REPO)
    source = env["GITHUB_EVENT_NAME"]
    trigger = None
    if source == "issue_comment":
        if not payload["issue"].get("pull_request"):
            return
        number = payload["issue"]["number"]
    elif source == "workflow_run":
        if payload["workflow_run"]["event"] != "pull_request":
            return
        trigger = gate.identifier(payload["workflow_run"]["head_sha"], 40)
        numbers = matching(trigger, read)
        if not numbers:
            return
        number = numbers[0]
    else:
        raise gate.Hold("unsupported notification")
    require(positive(number))
    path = f"pulls/{number}"
    pr = read(path)
    head = gate.identifier(pr["head"]["sha"], 40)
    if pr["state"] != "open" or pr["merged"] or (trigger and trigger != head):
        return
    # Preserve the notification even when CI is unavailable. The original text
    # of a deleted record is absent from every subsequent comment listing.
    if source == "issue_comment" and changed_record(payload):
        repo = read("")
        require(repo["id"] == payload["repository"]["id"] == pr["base"]["repo"]["id"]
                and repo["owner"]["id"] == payload["repository"]["owner"]["id"])
        write(head, "failure", revocation(number))
        raise gate.Hold("owner evidence edited or deleted")

    state, detail = "failure", "Review evidence unavailable or invalid"
    try:
        repo, live = gate.snapshot(number, read, exact=True)
        require(repo["id"] == payload["repository"]["id"] and live["policy"] == env["GITHUB_SHA"])
        require(head == live["head"] and pr["base"]["ref"] == live["target"])
        models = gate.trusted_models(live["policy"], read)
        archive = json.loads((gate.ROOT / ".github/grouped-reviews.json").read_text(),
                             object_pairs_hook=unique)
        comments = f"issues/{number}/comments?"
        rows = list(pages(comments, read))
        try:
            decide(pr, repo["owner"], live, models, archive, rows, read)
            result = "success"
        except gate.Hold as exc:
            if str(exc) != MISSING:
                raise
            result = "failure"
        require(matching(head, read) == [number] and rows == list(pages(comments, read)))
        require(gate.snapshot(number, read, exact=True)[1] == live)
        check_revocations(number, head, read)
        detail = ("Verified" if result == "success" else MISSING) + " " + status_key(pr, live)
        state = result
    except (ValueError, TypeError, AttributeError, KeyError, OSError, RecursionError,
            subprocess.SubprocessError):
        pass
    current = read(path)
    if current["state"] != "open" or current["merged"] or current["head"]["sha"] != head:
        return
    if (current["body"] != pr["body"] or current["base"]["ref"] != pr["base"]["ref"]
            or current["user"]["id"] != pr["user"]["id"]):
        state, detail = "failure", "Pull request changed"
    write(head, state, detail)
    require(state == "success", detail)


WORKFLOW_PATH = ".github/workflows/" + gate.WORKFLOW
FILES = (WORKFLOW_PATH, ".github/workflows/review-metadata.yml",
         "tools/review_bound.py", "tools/review_comments.py",
         ".github/review-models.json", ".github/grouped-reviews.json")


def precheck(plan, read, user_id, submission=None):
    """Validate deployment and status provenance, then recompute the current decision."""
    import base64
    number = plan["binding"]["pr"]
    repo, live = gate.snapshot(number, read, exact=True)
    owner = repo["owner"]
    require(user_id == owner["id"] and repo["permissions"]["push"], "owner access required")
    pr = read(f"pulls/{number}")
    require(not pr["locked"] and matching(live["head"], read) == [number])
    workflow = read("actions/workflows/" + gate.WORKFLOW)
    require(workflow["state"] == "active" and workflow["path"] == WORKFLOW_PATH)
    for path in FILES:
        data = read(f"contents/{path}?ref={live['policy']}")
        require(base64.b64decode(data["content"]) == (gate.ROOT / path).read_bytes(),
                "trusted consumer or policy differs from deployment")
    models = gate.trusted_models(live["policy"], read)
    gate.check_plan(plan, live, models)
    require(declaration(pr, models)[0] == plan["author"], "wrong declared author")
    statuses = read(f"commits/{live['head']}/status")["statuses"]
    matches_status = [s for s in statuses if s["context"] == gate.SUBMIT]
    require(len(matches_status) == 1, "missing definitive status")
    status = matches_status[0]
    require(status["creator"]["login"] == "github-actions[bot]")
    prefix = f"https://github.com/{gate.REPO}/actions/runs/"
    run_id = status["target_url"].removeprefix(prefix)
    require(re.fullmatch("[1-9][0-9]*", run_id) and status["target_url"] == prefix + run_id)
    run = read(f"actions/runs/{run_id}")
    require(run["workflow_id"] == workflow["id"] and run["id"] == int(run_id)
            and run["path"] == WORKFLOW_PATH and run["event"] in ("workflow_run", "issue_comment")
            and run["head_sha"] == live["policy"] and run["status"] == "completed"
            and run["conclusion"] == status["state"] and run["run_attempt"] == 1)
    jobs = read(f"actions/runs/{run_id}/jobs")["jobs"]
    require([j["conclusion"] for j in jobs if j["name"] == "verify"] == [status["state"]])
    comments = list(pages(f"issues/{number}/comments?", read))
    archive = json.loads((gate.ROOT / ".github/grouped-reviews.json").read_text())
    try:
        votes = decide(pr, owner, live, models, archive, comments, read)
        if votes is not None:
            require(votes == {(r["model"], r["effort"]) for r in plan["reviewers"]},
                    "reviews differ from the plan")
        result, reason = "success", "Verified"
    except gate.Hold as exc:
        if str(exc) != MISSING or submission is not None:
            raise
        result, reason = "failure", MISSING
    require(status["description"] == reason + " " + status_key(pr, live) and status["state"] == result)
    require(submission is None or int(run_id) == submission)
    require(read(f"pulls/{number}") == pr and gate.snapshot(number, read, exact=True)[1] == live
            and comments == list(pages(f"issues/{number}/comments?", read)), "live evidence changed")
    check_revocations(number, live["head"], read)
