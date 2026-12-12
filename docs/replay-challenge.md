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
The negative control uses the station medical group **able** to call from the
actual A and B reports. Both should agree with the hand count of 40 timed duties,
a 9.5-minute mean and a 14-minute P90. Expect NO_MATCH.
Check the digest of the two source histograms as well. Both must have 30 waits
at eight minutes and 10 at fourteen. Replacing the first bin with 15 waits at
seven minutes and 15 at nine preserves the mean and P90 but fails the control,
even if both plans change. The report omits the source bins. This consistency check
cannot establish external validity. A discrepancy stops advice and makes the
packet read-only. Run the control regression without mocks from the project root.

```bash
python3 -m unittest discover -s tests -p test_replay.py -k test_actual_control -v
```

The test changes a development histogram in memory and checks CONTROL_FAILED.
For both plans the lab deliberately withholds wait estimates whenever a qualified
timestamp is missing, even if a particular percentile might still be inferred.
When outcomes are complete, missing times alone cannot justify a request for
missing outcomes. That comparison yields no proposed edit.
An entirely unserved group has no answered mean, even with complete records.

Read `unserved_change` as a difference of confirmed counts only. The
`unserved_change_range` includes unresolved outcomes in both plans. With five
unresolved needs in A and two confirmed unmet in B, the market difference
could range from −3 to +2. The comparison must defer.

The rule proposes an appeal for a person to judge. It never ranks a community,
infers an individual's outcome, supplies dispatch advice or changes the source evidence.

## Reproduction receipt

Record the Git revision, Python version, exercise name, input and evidence digests,
finding, denominator, P90 change, unanswered count and control. Replay in a clean
directory and compare all fields. Record any mismatch and stop. A matching digest
only confirms this public development example. Independent reproduction on unchanged
unseen cases remains a separate programme gate.
