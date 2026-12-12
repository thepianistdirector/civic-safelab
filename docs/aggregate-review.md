# Can the reviewer defend a mean of at least 20?

**SOFTWARE MEASUREMENT · offline development exercise.** Four invented whole counts illustrate what disappears when a reviewer receives buckets. No detector, benchmark, real observations, protected evaluation or deployment is involved.

Run from the repository root with Python 3.12. Open the resulting HTML file locally or use the text version.

```bash
python3 tools/review_counts.py
python3 tools/review_counts.py --html > review.html
python3 tools/review_counts.py --case worked --json
```

## Check by hand

[The built-in fixture](../tools/review_counts.py) contains 12, 18, 24 and 29. The [exercise rule](privacy/privacy-policy-v0.1.schema.json) groups whole counts by tens. The first two become 10–19 and the other two become 20–29. The decision function receives only these ranges.

| Quantity | Calculation | Meaning |
| --- | --- | --- |
| Lowest possible mean | (10 + 10 + 20 + 20) / 4 = 15 | Every compatible dataset meets 15. |
| Highest possible mean | (19 + 19 + 29 + 29) / 4 = 24 | None reaches 25. |
| Rounding error bar | 19.5 ± 4.5 | Both endpoints are attainable. They disagree about 20. |

The answer for 20 is **INSUFFICIENT EVIDENCE**. The original mean of 20.75 is deliberately unavailable to the decision function. Returning that number would defeat the exercise. The midpoint describes the range. Sampling uncertainty is **NOT ESTIMATED** because there is no sampling design.

## Reproduce the failure cases

Run each command separately. The two refusals intentionally exit with code 2 and emit a redacted reason. An empty but valid input exits with code 0, reports an undefined mean and abstains on all three questions.

| Command | Expected evidence |
| --- | --- |
| `python3 tools/review_counts.py --case forbidden --json` | REFUSED before aggregation because of an extra field |
| `python3 tools/review_counts.py --case over-budget --json` | REFUSED with `window budget exceeded or malformed` (the fixture has 17 windows and the limit is 16) |
| `python3 tools/review_counts.py --case empty --json` | NO WINDOWS, null bounds and three abstentions |

Save the full output with the source commit, including failures. Each receipt identifies a public case and digests of the fixture and rulebook (SHA-256 over sorted, compact ASCII JSON). The CLI accepts no user datasets, URLs or paths. A digest is for reproducibility only. The source fixtures remain visible, so the exercise offers no secrecy or disposal guarantee.

The one-field budget, count range, window cap and three questions are **MODEL ASSUMPTIONS** for this example. The summary contains no input rows. Formal [retention limits](privacy/threat-model-v0.1.md) remain UNSET. No differential privacy, statistical coverage or scientific result is claimed.
