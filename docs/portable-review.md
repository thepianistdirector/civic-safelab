# Return an appeal without an account

A resident wants to contest a missing obligation. A second reviewer may have a different
assistant, no MCP client or no connection. Both can use this folder exchange. Use Python
3.12 in a clean checkout and new, trusted local directories outside the repository.
The example uses a temporary directory. Choose persistent storage for a real rehearsal.

```bash
work=$(mktemp -d)
python3 -m civic_review.exchange start "$work/local"
python3 -m civic_review.exchange export "$work/local" "$work/out" --section appeal
cat "$work/out/REVIEW.md"
cat "$work/out/proposal.json"
python3 -m civic_review.exchange preview "$work/local" < "$work/out/proposal.json"
```

The preview shows OPEN changing to UPHOLD_APPEAL and the remedy becoming
REQUIRE_ACCOUNTABILITY. This is a proposal. Read the diff before deciding.

## Send less and keep control

Choose one section per export. **appeal** includes the unassigned count and the other
obligation. **equity** includes the unmet ranges for A and B,
the possible change from A to B and aggregate harms. **privacy** includes
only the coarse finding on plan A. No section includes personal details, full histograms,
the local action history or a precise mean. The selection is data minimization, not
anonymization. A revision digest can link repeated exports of this public exercise.
Share only the selected folder if authorized. Never share the private review directory.

A second reviewer can read REVIEW.md and report.json and edit the `change` value in
proposal.json without installing anything. Return just proposal.json. Keep the base
and version unchanged. Treat returned text as untrusted data. There is no remote write
authority. For a human decision, paste the confirmation digest from the reviewed preview.

```bash
read -r confirmation
python3 -m civic_review.exchange apply "$work/local" --confirm "$confirmation" < "$work/out/proposal.json"
python3 -m civic_review.exchange show "$work/local"
```

## Challenge a stale return and recover

Preview the same proposal again after applying. Expect exit 2 and a stale refusal.
To preserve a local edit such as TEXT_ONLY, generate a fresh proposal from the latest
state. A new disposition changes only its own fields. To undo the most recent edit,
preview RESTORE and repeat the confirmation step with that new diff.

```bash
python3 -m civic_review.exchange propose "$work/local" RESTORE > "$work/restore.json"
python3 -m civic_review.exchange preview "$work/local" < "$work/restore.json"
```

Each accepted edit adds a numbered revision. Keep all snapshots together. A missing or
inconsistent interior revision blocks editing. A local writer with filesystem access
could truncate or replace history. The confirmation digest binds a diff to a revision,
not a person's identity. This is a single-reviewer exercise, not access control. Use a
private filesystem supporting hard links. Prior revisions remain readable by the owner.

Review the action, revision, remaining capacity and next undo destination as well as
the changed fields. RESTORE and a new decision can show the same remedy while leaving
different histories. A null change is an inactive template, never a recommendation.
At 63 actions the remaining slot is reserved for local recovery. At 64 actions no
edit is possible. Both revisions still export a read-only report with a null proposal.
Only three-digit snapshot filenames count as revisions. Keep other files separate.
