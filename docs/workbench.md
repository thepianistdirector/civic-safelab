# Rehearse an appeal in a browser

Download [second-response.html](second-response.html) as a file and open it locally
in a browser that allows local HTML. Without JavaScript all three cases are readable.
Enable local JavaScript for the interactive rehearsal. There are no external assets or
network requests. The file contains all three fictional teaching cases. Do not share
it when the recipient should see only a selected excerpt.

1. Start at Station. Read the argument under review. Check the denominator before
   accepting a shorter mean. Open the privacy disclosure and compare both ranges.
2. Switch to Market. Even the all-need P90 improves. Count the two missing obligations.
3. Select Missing evidence and inspect the local advisor's decision to defer.
4. Choose a response, preview it and change the selection. The old preview vanishes.
   Confirm only after reading the new remedy. Undo returns to the opening state.

The advisor uses fixed rules. No account or hosted inference is involved. Each tab keeps
its own rehearsal only until the page is reloaded. Saving a proposal downloads an inert
JSON file for a fresh local review of that case. It never edits an existing docket.
Use [the offline exchange](portable-review.md) to retain history, review a returned file
or disclose only a single section. For a market case, start with `--case market`.

## Regenerate

```bash
python3 -m civic_review.workbench > docs/second-response.html
python3 -m unittest discover -s tests -p test_workbench.py -v
```

The generated copy is checked byte for byte against the renderer. The
[CLI and agent guide](agent-review.md) provides a text path without a browser.
