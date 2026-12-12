# Reuse a challenge across communities

A fictional station panel challenged an investment because counting only answered
obligations rewarded a plan for leaving the second service unassigned. Can a different
community reproduce that argument? Transfer the question, never the panel's authority.

```bash
python3 -m civic_review challenge.replay --case station
python3 -m civic_review challenge.replay --case market
python3 -m civic_review challenge.replay --case incomplete
```

The operation is also available through the [agent interface](agent-review.md).
The hand-built policy and these fixtures are MODEL ASSUMPTION examples, not estimates.

| Exercise | Duty under review | Plan B compared with A | Expected finding |
| --- | --- | --- | --- |
| Station | Fire | 10 of 40 go unserved. All-need P90 is unreachable. | CHALLENGE_REPRODUCED |
| Market | Medical | 2 of 40 go unserved even though all-need P90 falls from 29 to 24 minutes. | CHALLENGE_REPRODUCED |
| Incomplete station | Fire | 10 unserved and 5 unknown outcomes. No defensible mean comparison. | INSUFFICIENT_EVIDENCE |

## Try to disprove the match

For the market group unable to call, 12 obligations received qualified assistance
in 12 minutes, 14 in 18 and 12 in 24. Only 38 were met. Rank 36 falls in the last
bin. Plan A met all 40 obligations but reached rank 36 in 29 minutes. A lower P90 can
therefore coexist with more unmet need.

The precedent requires a lower answered mean, an increase in unmet obligations
and a known accountability gap. Count the other service separately. If both match, the
finding is BOTH_SERVICES_REPRODUCED and the appeal still merits UPHOLD.
The negative control compares two copies of a fixed fully served histogram
outside the plans. Expect NO_MATCH. A changed copy or an unexpected match stops
advice and yields a read-only packet. Investigate the control before continuing.
The rule proposes an appeal for a person to judge. It never ranks a community,
infers an individual's outcome, supplies dispatch advice or changes the source evidence.

## Reproduction receipt

Record the Git revision, Python version, exercise name, input and evidence digests,
finding, denominator, P90 change, unanswered count and control. Replay in a clean
directory and compare all fields. Record any mismatch and stop. A matching digest
only confirms this public development example. Independent reproduction on unchanged
unseen cases remains a separate programme gate.
