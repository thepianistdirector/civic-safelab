"""Offline presentation for the built-in arithmetic exercise."""
from html import escape

PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>What survived aggregation? · Civic SafeLab</title>
<style>
*{box-sizing:border-box}
body{margin:auto;padding:3rem 5%;max-width:60rem;background:#faf9f4;color:#152f39;
font:1rem/1.5 system-ui,sans-serif}
header,footer{border-top:2px solid;padding-top:.8rem;font-size:.85rem}
header{font-weight:750;letter-spacing:.08em;text-transform:uppercase;color:#145c56}
h1{font:normal clamp(2.1rem,5vw,3.6rem)/1.05 Georgia,serif;margin:.6em 0 .3em}
h2{font-size:1.1rem;margin:1.6rem 0 .4rem}
p{margin:.6em 0}figure{margin:1.4rem 0;padding:1rem 1.25rem;background:#e3eee9}
strong{font-variant-numeric:tabular-nums}figcaption,small{font-size:.95rem}
.bar{border-inline:3px solid #154c4c;height:1.2rem;display:flex;align-items:center}
.bar:before,.bar:after{content:"";flex:1;background:#154c4c;height:3px}
.bar span{width:12px;height:12px;background:#154c4c;border-radius:50%}
.labels{display:flex;justify-content:space-between;align-items:center}
table{width:100%;border-collapse:collapse;text-align:left}
td,th{padding:.75rem .4rem;border-bottom:1px solid #bacbc6}
td{font-size:.9rem;font-weight:700}tr.focus{background:#ffedc4}
footer{margin-top:2rem}code{overflow-wrap:anywhere}
@media(max-width:32rem){body{padding:1.3rem 4%}th,td{font-size:.8rem}figure{padding:.75rem}}
@media print{body{padding:0;font-size:10pt}figure,table{break-inside:avoid}}
</style>
<header>Civic SafeLab &nbsp; / &nbsp; Synthetic development exercise</header>
<main><h1>What survived aggregation?</h1>
"""


def render(result):
    parts = [PAGE]
    if result["status"] == "REFUSED":
        parts.append(f"<h2>REFUSED</h2><p>{escape(result['reason'])}. No decision issued.</p>")
    else:
        budget = result["budget"]
        parts.append(f"<p>{escape(result['question'])}</p>")
        if result["windows"]:
            lo, hi = result["mean_bounds"]
            parts.append(f"""
<figure><figcaption>Possible mean across {result['windows']} windows</figcaption>
<div class="labels"><strong>{lo:g}</strong>
<strong>{(lo+hi)/2:g} ± {(hi-lo)/2:g}</strong><strong>{hi:g}</strong></div>
<div class="bar" aria-hidden="true"><span></span></div>
<p>Every mean from the lower to the upper bound must support a claim before
we accept it. The dot marks the midpoint. The buckets alone cannot determine the exact mean.</p></figure>""")
        else:
            parts.append("<p>No windows. The mean is undefined.</p>")
        parts.append('<table><thead><tr><th scope="col">Mean count</th>'
                     '<th scope="col">Decision</th></tr></thead><tbody>')
        for target, answer in result["decisions"]:
            style = ' class="focus"' if answer == "INSUFFICIENT EVIDENCE" else ""
            parts.append(f'<tr{style}><th scope="row">At least {target}</th>'
                         f'<td>{escape(answer)}</td></tr>')
        parts.append(f"""</tbody></table>
<h2>What the rule removes</h2>
<p>Read one field of whole counts from 0 to {budget['max_count']}.
Group counts in buckets of {budget['bucket_width']}. Keep only the bounds for the calculation.
Drop exact values and order from the report. The built-in examples remain public.</p>
<p>Window budget used <strong>{result['windows']} of {budget['max_windows']}</strong>.
Zero input fields in the summary. Experiment retention limits remain UNSET.</p>
<p>Any error bar reflects rounding uncertainty only. Sampling interval NOT ESTIMATED.</p>""")
    parts.append(f"""</main><footer>SOFTWARE MEASUREMENT · {escape(result['case'])} · No field use
<p>Reproduce with <code>python3 tools/review_counts.py --case {escape(result['case'])} --html</code></p>
Fixture SHA-256 <code>{result['fixture_sha256']}</code><br>
Policy SHA-256 <code>{result['policy_sha256']}</code></footer></html>""")
    return "\n".join(parts)
