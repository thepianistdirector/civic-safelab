# Challenge the average

Start with [the station ledger](service-ledger.md). All numbers are synthetic teaching
assumptions. From the checkout, run the same three operations a reviewer can call in
Python as `civic_review.operations.invoke(name, case)`.

```bash
python3 -m civic_review service.compare
python3 -m civic_review equity.report --case incomplete
python3 -m civic_review privacy.review
```

1. Count each service separately. In plan B, the fire obligation remains open for ten
   out of forty needs in the station group unable to call. The medical service met its
   obligations. The district total alone would hide the difference.
2. Read changes relative to A. Negative minutes mean shorter waits among the indicated
   denominator. UNREACHED means fewer than nine in ten could have received help. In
   the incomplete variant the unmet count lies between 10 and 15, including five
   unresolved outcomes at the upper end. The five known services missing timestamps
   affect the wait estimate only. Plan C has a shorter P90 and four additional privacy
   objections. Objections, recorded harms and false referrals remain separate.
3. Ask whether the mean in the reference group reached **20 minutes**. Group the
   whole minutes from zero. Take the weighted mean of the lower endpoints and then
   of the upper endpoints. Divide each sum by 40. A limit inside the range may be
   undecidable even when every wait was originally known.

| Width | Possible mean in minutes | Is it at least 20? |
| --- | --- | --- |
| 2 | 20.5–21.5 | SUPPORTED |
| 10 | 15–24 | INSUFFICIENT EVIDENCE |

Twenty waits of 10 and twenty of 20 give a mean of 15. Twenty of 19 and twenty of
29 give 24. Both produce the same coarse histogram. The uncertainty is from rounding,
not sampling. The two policies are shown together for teaching. Sharing both reveals
the narrower bound. A selective release must omit the fine answer as well as raw bins.

The time widths and question apply only to this development example. They set no real
response target, formal privacy threshold or experimental budget. Summary data alone
cannot establish anonymity or determine whether a programme should be adopted.

## Read the change when outcomes are unresolved

`unserved_change` compares confirmed counts only. Use `unserved_change_range` for
the difference in total unmet need. Subtract the reference upper bound from the
candidate lower bound, then the reference lower bound from the candidate upper
bound. For example, if A has zero confirmed unmet needs and five unknown outcomes
while B has two confirmed and none unknown, B minus A ranges from −3 to +2.
Either plan could have more unmet needs. A missing time for confirmed assistance
does not widen this range. These are possible counts, with no sampling assumption.
