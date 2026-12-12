# A right to qualified help · proposed research charter

**2036 ambition.** A person unable to call should have the same chance of prompt,
competent assistance as someone able to explain an emergency, anywhere in the country.
Privacy must be an enforceable right. A country would need public authority, oversight
and independent evidence to make such a guarantee. This project tests agreements
with synthetic aggregate exercises only.

[Download the draft exercise](https://github.com/thepianistdirector/civic-safelab/blob/071eee9472f2a6b16b493f9ba70de908f43f267d/docs/second-response.html)
using GitHub's raw file download. The commands below require the
[pinned service checkout](https://github.com/thepianistdirector/civic-safelab/tree/071eee9472f2a6b16b493f9ba70de908f43f267d)
with Python 3.12. This charter and that code are separate proposals.
Before integration, land the reviewed service stack through #29 and the aggregate
example through #22. Replace draft links with repository-relative paths only once
their files are present and check every command against the integration revision.
Switch the download, checkout and guide links together. Link the repository root
as `.` from the README and `..` from this charter. The local check regenerates the
download in memory and runs the control tests against that same checkout.

## What a resident can demand

1. **A responsible service for each obligation.** In a fictional station a visitor
   needs medical and fire assistance. Record each obligation separately. A receipt,
   referral or the other service's success earns no credit. Show an unassigned duty
   as a gap. Never infer a person or a linked history from aggregate counts.
2. **A reasoned decision.** The panel records the unmet obligation, the disputed
   proposal and its remedy. It can require an accountable service, defer for missing
   evidence or open a privacy review. The original failure remains in the ledger.
3. **A privacy appeal.** A resident can challenge what the report reveals, ask for
   narrower disclosure and see the proposed remedy. A wider bucket may remove the
   evidence needed to justify a conclusion. The same question must remain visible.
4. **Independent challenge.** A second community can test the argument against
   another fictional service and publish a disagreement after appropriate review.
   Repeated failures should give elected bodies and independent panels a documented
   basis for suspension under applicable law. No software decision suspends a service.

Community service panels, fire and medical service reviewers,
residents and advocates are intended reviewers of fictional agreements. The current
exercise has two services. Additional service categories are targets only. No real
feeds, surveillance, operational detection, individual tracking, live response or
dispatch belong in the product. Any case for increased observation must justify
service benefit and privacy separately. A faster average cannot buy away a right.

## Try to overturn the argument

```bash
python3 -m civic_review service.compare
python3 -m civic_review equity.report --case incomplete
python3 -m civic_review privacy.review
python3 -m civic_review appeal.review
python3 -m civic_review challenge.replay --case market
```

| Exercise | Apparent improvement | Reason to challenge |
| --- | --- | --- |
| Station | B's mean among served obligations falls from 20.75 to 18 minutes. | Ten of forty fire obligations are unserved. The all-need P90 is UNREACHED. |
| Market | B's all-need P90 improves from 29 to 24 minutes. | Two medical obligations still lack qualified help. Count the other duty separately. Check the unchanged station medical group able to call against both plans. |
| Incomplete station | An answered-only argument might ignore missing records. | Ten unmet, five unresolved and five qualified without a recorded time. Defer the wait comparison. |
| Privacy | Plan C has shorter waits. | Four additional objections require separate review. An objection and a proven harm are different measures. |

All numbers are **MODEL ASSUMPTION** examples. For A, ten obligations fall at each
of four waits of 12, 18, 24 and 29 minutes. Compute the mean of the lower and upper endpoints of each
bucket. Two-minute groups yield 20.5–21.5, enough to support a mean of at least 20.
Ten-minute groups yield 15–24. The answer becomes **INSUFFICIENT EVIDENCE**.
Sampling uncertainty is unestimated. Neither a disclosure refusal nor an event
UNKNOWN counts as an unserved obligation without independent outcome evidence.

## What an assistant may do

A local rules-based advisor and a human can disagree. The same read operations
serve the browser renderer, Python module, CLI, local JSON API and MCP. An agent
can return a versioned proposal. Only a person should approve a previewed diff
through the separate local workflow. Preserve manual edits, reject a stale base
and restore prior decisions without losing the record.

- [Agent guide](https://github.com/thepianistdirector/civic-safelab/blob/071eee9472f2a6b16b493f9ba70de908f43f267d/docs/agent-review.md)
  covers the local read protocol. Codex, Claude Code, Antigravity and T3 Code are
  prospective clients. Named-client compatibility remains to be independently tested.
- [Portable exchange](https://github.com/thepianistdirector/civic-safelab/blob/071eee9472f2a6b16b493f9ba70de908f43f267d/docs/portable-review.md)
  supports a disconnected review with Markdown, selected JSON and an editable proposal.
  A future Earth comparison may receive approved fictional aggregates only.
  No other platform is required.
- Keep analysis on device by default. Remote inference needs an explicit decision
  about the destination, allowed fields and cost. Preserve each client's own local
  sign-in. No token relay, assumed API entitlement, hidden charge or silent fallback.
  An embedded or hosted model requires a separately supported provider route.

## Decide what counts as evidence

The year-one **target** is at least 30% shorter 90th-percentile time from need to
qualified help in rehearsal. The hand-built cases cannot validate the 30% target.
Plan C reaches 16 minutes instead of 29 by construction. It provides no estimate
of an improvement. The target cannot supply an acceptance threshold. Keep limits
UNSET pending independent review. Before comparison, register the baseline, scenarios,
equal resource budgets, service definitions, support, missingness rules, uncertainty
method and thresholds. Compare the same obligation mix, preserving district, service,
language and ability-to-call strata. Do not drop unserved cases to compute the tail.
Report unserved share, unresolved outcomes, false referrals, harms and objections
separately. A regression in unmet need or privacy harms blocks success. An unreachable
or undefined baseline, missing subgroup evidence or unresolved threshold blocks a
percentage claim. No field benefit follows from a synthetic result.

For each of two unseen fictional cases, independent contributors must reproduce
the pinned build and approved inputs offline under CS-022 after the isolation gate.
Match input and policy digests, obligation counts, UNKNOWN counts, decisions and
rounding bounds. Compare event, service and privacy metrics within preregistered
tolerances. Record environment, commands, failed controls and discrepancies. Hold
on any mismatch or UNSET requirement. A repeated public example cannot substitute
for either independent run. Keep frozen data, evaluators and sealed sets intact.

## Where to contribute

Accessibility groups can test a translated explanation without colour. Emergency
professionals can dispute a fictional definition of qualified assistance. Privacy
advocates can challenge an unnecessary field. Municipal developers can reproduce a
failed handoff and contribute a controlled test. Share the fictional question, the
contradictory evidence and the decision rule. A second jurisdiction must be free to
reach a different conclusion.

The six [proposed rehearsals](../tanduna/QUESTS.md) preserve the published work.
CS-009-G remains the separate v0.1 reproduction quest. Nothing here grants a claim,
changes task status or lifts a prerequisite. The three-policy plaza comparison and
the scientific gates in the [roadmap](../ROADMAP.md) remain in force.
