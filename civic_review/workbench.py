"""Render an offline human review. Only reviewed, built-in exercises can be rendered."""
import json
from pathlib import Path
from urllib.parse import quote

from .appeals import current, decide, new, preview, suggest
from .operations import CASES, invoke

LABELS = {"station": "Station", "market": "Market", "incomplete": "Missing evidence"}
ACTIONS = {"UPHOLD": "Uphold the appeal", "DEFER": "Request more evidence",
           "PRIVACY": "Open a privacy review"}


def _time(value):
    return value if isinstance(value, str) else f"{value:g} min"


def _bounds(policy):
    bounds = policy["bounds"]
    interval = ("Bounds unavailable" if bounds is None
                else f"{bounds[0]:g}–{bounds[1]:g} minutes")
    return f"<p><b>{policy['width_minutes']}-minute groups</b> · {interval} · {policy['decision']}</p>"


def _options(case, proposed):
    docket = new(case)
    for action, label in ACTIONS.items():
        offer = suggest(docket, action)
        diff = preview(docket, offer)
        state = current(decide(docket, offer, confirm=diff["confirmation"]))
        payload = quote(json.dumps(offer, sort_keys=True))
        yield f"""
        <div class="option" data-action="{action}" {'' if action == proposed else 'hidden'}>
          <p class="change">{" → ".join(diff["changes"]["disposition"])}</p>
          <p>Remedy · {state["remedy"].lower().replace('_', ' ')}</p>
          <button class="accept" type="button">Confirm in rehearsal</button>
          <a download="{case}-proposal.json" href="data:application/json,{payload}">Save proposal</a>
        </div>"""


def _unmet(row):
    count, total, missing = row["unserved"], row["needed"], row["unknown"]
    if not missing:
        return f"{count} / {total}"
    return (f"{count} confirmed / {total}<br>{missing} unknown"
            f"<br>{count}–{count + missing} potentially unmet")


def _table(rows):
    yield """<table><caption>Equal budgets · 100 fictional units per plan</caption>
    <thead><tr><th scope="col">Plan</th><th scope="col">Mean of served</th>
    <th scope="col">P90 of all needs</th><th scope="col">Unserved</th>
    <th scope="col">Objections</th></tr></thead><tbody>"""
    for plan, row in rows.items():
        yield f"""<tr><th scope="row">{plan}</th><td data-label="Mean of served">{_time(row['mean_minutes'])}</td>
        <td data-label="P90 of all needs">{_time(row['need_p90'])}</td>
        <td data-label="Unserved">{_unmet(row)}</td>
        <td data-label="Privacy objections">{row['privacy_objections']}</td></tr>"""
    yield "</tbody></table>"


def _exercise(case):
    ledger = invoke("service.compare", case)
    replay = invoke("challenge.replay", case)
    privacy = invoke("privacy.review", case)
    appeal = invoke("appeal.review", case)
    suggestion = invoke("appeal.propose", case)
    proposed = suggestion["proposal"] and suggestion["proposal"]["change"]
    district, service, call = replay["subject"]
    other = replay["other"]["subject"][1].lower()
    rows = {k: next(g for g in plan["groups"] if (g["district"], g["service"], g["call"]) ==
                    (district, service, call)) for k, plan in ledger["plans"].items()}
    b = rows["B"]
    outcome = appeal["evidence"]["other_obligation"]
    other_summary = (f"The {other} service met its obligations." if outcome == "FULFILLED"
                     else f"The {other} service · {outcome}.")
    lo, hi = replay["target"]["unserved_change_range"]
    difference = f"{lo:+d} to {hi:+d}" if lo != hi else f"{lo:+d}"
    acknowledged = ("all" if b["acknowledged"] == b["needed"]
                    else f"{b['acknowledged']} of")
    choice = appeal["flawed_suggestion"]["plan"]
    if choice in ("A", "B"):
        argument = f"Choose {choice}. Its answered mean is shorter."
    elif "UNKNOWN" in (rows["A"]["mean_minutes"], b["mean_minutes"]):
        argument = "The answered mean is unknown. Defer the comparison."
    else:
        argument = "The answered means are equal."
    if not b["qualified"]:
        missing = "Plan B has no confirmed qualified responses in this group."
    elif b["untimed"]:
        missing = f"Plan B has {b['untimed']} qualified responses without a recorded wait."
    else:
        missing = "Every qualified response in B has a recorded wait."
    cells = "".join(
        f'<i class="{key}"></i>' * b[key] for key in ("qualified", "unserved", "unknown"))
    actions = "".join(f'<option value="{action}" {"selected" if action == proposed else ""}>'
                      f'{label}</option>' for action, label in ACTIONS.items())
    bounds = "".join(_bounds(policy) for policy in privacy["policies"])
    controls = f"""
    <details open><summary>Local advisor · {ACTIONS[proposed]}</summary>
    <p>{suggestion['reason']} This is a rule-based suggestion. You decide.</p></details>
    <label for="choice-{case}">Your proposed response</label>
    <select id="choice-{case}">{actions}</select>
    <button class="preview" type="button">Preview change →</button>
    <div class="diff" hidden>{''.join(_options(case, proposed))}</div>
    <div role="status" aria-live="polite">OPEN · No decision recorded</div>
    <button type="button" class="undo" hidden>Undo rehearsal</button>
    <small>Changes last only in this tab. A downloaded proposal needs separate local review.</small>
    """ if proposed else f"<p>{suggestion['reason']}</p>"
    return f"""
    <article id="{case}">
    <p class="kicker">{district} &nbsp; / &nbsp; {service} SERVICE &nbsp; / &nbsp; UNABLE TO CALL</p>
    <h1>Who owes the second response?</h1>
    <p class="lead">{other_summary} The {service.lower()} service
    acknowledged {acknowledged} {b['needed']} needs. Did qualified help follow?</p>
    <div class="layout"><section>
    <h2>Plan B <span>· service obligations</span></h2>
    <div class="strip" aria-hidden="true">{cells}</div>
    <div class="legend"><b>{b['qualified']} received help</b>
    <b>{b['unserved']} unserved</b><b>{b['unknown']} unknown</b></div>
    <div class="evidence" tabindex="0" role="region" aria-label="Comparison of three plans">
    {''.join(_table(rows))}</div>
    <p>{b['unassigned']} obligations lack an accountable service.
    {missing}
    Plan B includes {b['false_referrals']} false referrals and {b['harms']} recorded harms.</p>
    <details><summary>Why can the average mislead?</summary>
    <p>Count every need. An acknowledgement earns nothing. The mean covers only served
    obligations. P90 asks when nine in ten needs received help. UNREACHED means coverage
    falls short even under optimistic assumptions. UNKNOWN means the evidence is incomplete.</p>
    <p>Possible change in unmet obligations from A to B · {difference}.
    The station medical group able to call serves as a consistency check. It returned {replay['control']['finding']}.</p></details>
    <details><summary>What does a stricter privacy rule hide?</summary>
    <p>Plan A · {privacy['question']}</p>{bounds}
    <p>Any bounds shown reflect rounding. Sampling uncertainty is unestimated. Sharing both
    intervals discloses the finer result. Objections are a separate measure.</p></details>
    <details><summary>Reproduce this exercise</summary>
    <code>python3 -m civic_review challenge.replay --case {case}</code>
    <p>Evidence SHA-256</p><code>{replay['evidence_digest']}</code></details>
    </section>
    <aside><div class="argument"><div class="kicker">Argument under review</div>
    <blockquote>“{argument}”</blockquote></div>
    <div class="review">
    <h2>Resident appeal</h2><p>{appeal['appeal']}</p>
    {controls.strip()}
    </div></aside></div></article>"""


def render():
    template = Path(__file__).with_name("workbench.html").read_text(encoding="utf-8")
    buttons = "".join(f'<button aria-controls="{case}" aria-pressed="{str(case == "station").lower()}">'
                      f'{LABELS[case]}</button>' for case in ("station", "market", "incomplete"))
    return template.replace("<!-- cases -->", buttons).replace(
        "<!-- exercises -->", "".join(_exercise(case) for case in CASES))


if __name__ == "__main__":
    print(render(), end='')
