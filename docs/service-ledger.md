# Who owes the second response?

Run `python3 -m civic_review.ledger` from the repository root with Python 3.12.
For a missing-evidence check call `civic_review.ledger.compare("incomplete")`.
These hand-built aggregates describe fictional obligations only. Nobody is observed.
The exercise has no connection to live assistance, real infrastructure or protected evaluation.

## Read the ledger

Imagine a station where a visitor cannot call and needs both medical and fire assistance.
Each service owes its own qualified help. One response cannot discharge both obligations.
A designated service is accountable until qualified help is delivered or responsibility
is explicitly accepted. An unassigned obligation is a gap in the fictional agreement.
An acknowledgement earns no credit.

Every plan uses 100 invented budget units and the same eight groups across two fictional
districts, two services and two call conditions. Each group has 40 obligations. The counts
cannot identify unique people or establish that particular recipients overlap. Waits are
minutes from need to qualified help. Histogram bins are [minute, frequency].

In STATION / FIRE / UNABLE, A has ten observations at each of 12, 18, 24 and 29 minutes.
B has the first three bins and ten unmet obligations with no accountable service.
Its answered mean falls from 20.75 to 18, while one quarter go unserved. C has no gap
but records four privacy objections. All figures are MODEL ASSUMPTION examples.
False referrals, objections and harms are separate counts of affected obligations.
They can overlap. No scoring weights or scientific conclusions follow.

## Denominators and uncertainty

Need equals timed qualified help plus untimed qualified help plus known unserved plus
unknown outcome. Unassigned is a subset of unserved. Report known unserved / all needs
with the unknown count alongside. Suppress time estimates if a qualified wait is missing
or an outcome is unknown. Do not reinterpret a missing timestamp as zero.

Use nearest-rank P90 separately for qualified obligations and for all needs. In the latter,
known unserved cases never receive a finite time. Report UNREACHED if even the most
optimistic coverage is below 90%, UNKNOWN for other incomplete evidence or zero exposure.
The fixtures have no sampling design. No sampling interval is estimated.

The fixture bounds (10,000 obligations per group, 60 bins and one day in minutes)
limit the exercise only. No empirical threshold, retention permission or eligibility
for the gated plaza experiment is implied. The fixed cases and digest are inspectable
in [the ledger](../civic_review/ledger.py). No external input is accepted by the command.
