#!/usr/bin/env python3
"""Turn the raw output of check.sh's browser run into one verdict line per page."""
import html, json, sys

txt = open(sys.argv[1], encoding="utf-8").read()
fails = []
for block in txt.split("##PAGE ")[1:]:
    name, _, rest = block.partition("\n")
    rest = rest.strip()
    if not rest:
        fails.append(f"{name}: the page produced no test output (script error before load, or the page did not open)")
        continue
    o = json.loads(html.unescape(rest))
    bad = []
    if o.get("jsError"): bad.append("script error: " + o["jsError"])
    if o.get("exception"): bad.append("test exception: " + o["exception"][:300])
    e = o.get("expect", {})
    if not o.get("exception"):
        if o["questions"] and not o["idsStamped"]: bad.append("questions without ids")
        if not o.get("exam") and e.get("layers") and o["layersOpenAfter"] != e["layers"]:
            bad.append(f"only {o['layersOpenAfter']} of {e['layers']} layers open after answering every check")
        for k, label in (("steppers", "steppers reached their last step"), ("compare", "compare tables worked by click"),
                         ("compareKeyboard", "compare tables worked by keyboard"), ("order", "order drills accepted the right order")):
            want = e.get("compare" if k == "compareKeyboard" else k, 0)
            if o.get(k, 0) != want: bad.append(f"{o.get(k, 0)} of {want} {label}")
        if o.get("sort", 0) != e.get("sortRows", 0): bad.append(f"{o.get('sort', 0)} of {e.get('sortRows', 0)} sort-drill rows responded")
        zero = [c for c in o.get("canvases", []) if c.startswith("0x") or c.endswith("x0")]
        if zero: bad.append(f"{len(zero)} canvas(es) have zero size")
        if o.get("emptyReads"): bad.append(f"{o['emptyReads']} demo readout(s) are empty")
        st = o.get("store", {})
        if o.get("page") and st.get("mine") != o["questions"]: bad.append(f"{st.get('mine')} of {o['questions']} answers were saved")
        if o.get("page") and not st.get("otherTabKept"): bad.append("a result saved by another tab was lost")
        if o.get("exam"):
            b = o["examBeforeSubmit"]
            leaks = {k: v for k, v in b.items() if k in ("done", "feedbackShown", "explainShown", "rubricShown", "revealButtonsShown", "marked", "saved") and v}
            if leaks: bad.append("exam mode leaked before submit: " + json.dumps(leaks))
            if o["examAfterSubmit"]["done"] != o["questions"]: bad.append("not every question was graded after submit")
    line = f"{'FAIL' if bad else 'ok  '} {name}: {o.get('questions', 0)} questions, {o.get('score') or 'no score line'}"
    line += f", {e.get('canvases', 0)} canvas, {e.get('steppers', 0)} stepper, {e.get('compare', 0)} compare, {e.get('order', 0)} order drill"
    print(line)
    for b in bad: print("       -", b)
    if bad: fails.append(name)
print("BROWSER RESULT:", "all pages passed" if not fails else f"{len(fails)} page(s) failed: " + ", ".join(fails))
sys.exit(1 if fails else 0)
