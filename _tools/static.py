#!/usr/bin/env python3
"""Static checks for guide pages: links, inline scripts, compare JSON, answer keys, structure.

    python3 -I _tools/static.py <guide-root> [page ...]

With no pages, every page under the root is checked. A link is valid if the file exists or
is listed in _tools/sitemap.txt (a page that is planned but not written yet).
Exit code 1 if any problem is found.
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # -I leaves the script folder off the path
import keys

root = Path(sys.argv[1]).resolve()
only = sys.argv[2:]
sitemap = set()
sm = root / "_tools" / "sitemap.txt"
if sm.exists():
    sitemap = {l.strip() for l in sm.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}

pages = [root / p for p in only] if only else sorted(p for p in root.rglob("*.html") if "_tools" not in p.parts and not p.name.startswith("_"))
problems, notes = [], []


def layers_of(text):
    """The inner HTML of each <details class="layer">, up to its own closing tag (folds inside it are skipped over)."""
    out = []
    for m in re.finditer(r'<details class="layer"', text):
        depth, end = 0, len(text)
        for t in re.finditer(r"<details\b|</details>", text[m.start():]):
            depth += 1 if t.group(0) != "</details>" else -1
            if depth == 0:
                end = m.start() + t.start(); break
        out.append(text[m.start():end])
    return out


def count(pattern, text):
    return len(re.findall(pattern, text))


for p in pages:
    rel = p.relative_to(root).as_posix()
    if not p.exists():
        problems.append(f"{rel}: file does not exist"); continue
    s = p.read_text(encoding="utf-8")
    depth = rel.count("/")
    # links and sources
    for m in re.finditer(r'(?:href|src)="([^"]+)"', s):
        u = m.group(1)
        if u.startswith("#"): continue
        if re.match(r"^[a-z][a-z0-9+.-]*:", u, re.I):
            if m.group(0).startswith("src"): problems.append(f"{rel}: external src {u} (the guide must work offline)")
            continue
        target = (p.parent / u.split("#")[0].split("?")[0]).resolve()
        try: trel = target.relative_to(root).as_posix()
        except ValueError: trel = None
        if not target.exists() and trel not in sitemap: problems.append(f"{rel}: broken link {u}")
    if "<img" in s: problems.append(f"{rel}: <img> found (diagrams are redrawn as inline SVG, no slide screenshots)")
    # scripts
    for i, m in enumerate(re.finditer(r"<script>(.*?)</script>", s, re.S)):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f: f.write(m.group(1))
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True); os.unlink(f.name)
        if r.returncode: problems.append(f"{rel}: inline script {i + 1} does not parse: {r.stderr.strip().splitlines()[-1]}")
        if re.search(r"\b(FG|Scene)\.", m.group(1)) and "DOMContentLoaded" not in m.group(1):
            problems.append(f"{rel}: inline script {i + 1} uses FG/Scene outside DOMContentLoaded (guide.js is deferred)")
    for m in re.finditer(r'<script type="application/json">(.*?)</script>', s, re.S):
        try:
            d = json.loads(m.group(1)); n = len(d["axes"])
            if len(d["items"]) < 2: problems.append(f"{rel}: compare table needs at least two items")
            for k, v in d["items"].items():
                if len(v) != n: problems.append(f"{rel}: compare item '{k}' has {len(v)} cells for {n} axes")
        except Exception as e: problems.append(f"{rel}: compare JSON invalid: {e}")
    # questions
    for m in re.finditer(r'<div class="q"([^>]*)>(.*?)\n</div>', s, re.S):
        key = re.search(r'data-correct="([^"]+)"', m.group(1))
        if not key: problems.append(f"{rel}: objective question without data-correct"); continue
        body = m.group(2)
        if f'data-opt="{key.group(1)}"' not in body: problems.append(f"{rel}: no option matches answer '{key.group(1)}'")
        if 'class="explain"' not in body: problems.append(f"{rel}: question without .explain: {body.strip()[:60]}")
        if 'class="opts tf"' in body and key.group(1) not in ("t", "f"): problems.append(f"{rel}: true/false key must be t or f")
        if 'class="opts"' in body and count(r"data-opt=", body) != 4: notes.append(f"{rel}: multiple choice with {count(r'data-opt=', body)} options (4 expected)")
    for m in re.finditer(r'<div class="q written"[^>]*>(.*?)\n</div>', s, re.S):
        body = m.group(1)
        parts = count(r'class="part"', body)
        if parts < 2: problems.append(f"{rel}: short answer with {parts} part(s); the exam has sub-parts")
        if count(r"<textarea", body) != parts or count(r'class="rubric"', body) != parts:
            problems.append(f"{rel}: short answer parts, textareas and rubrics do not line up")
    for tag in ("div", "details", "ul", "ol", "table", "svg", "p", "li", "span", "g", "dl", "button"):
        o, c = count(rf"<{tag}[\s>]", s), count(rf"</{tag}>", s)
        if o != c: problems.append(f"{rel}: <{tag}> opened {o} times, closed {c}")
    # structure
    body = re.search(r"<body[^>]*>", s)
    body = body.group(0) if body else ""
    want_root = "../" * depth
    if f'data-root="{want_root}"' not in body: problems.append(f'{rel}: body needs data-root="{want_root}"')
    nq = count(r'<div class="q[ "]', s)
    if nq:
        if "data-page=" not in body: problems.append(f"{rel}: has questions but no data-page on <body>")
        if f'data-path="{rel}"' not in body: problems.append(f'{rel}: body needs data-path="{rel}"')
        if 'class="score"' not in s: problems.append(f"{rel}: no <p class=\"score\"></p>")
    if "data-prog" in s and "manifest.js" not in s: problems.append(f"{rel}: shows progress but does not load manifest.js")
    if "manifest.js" in s and s.find("manifest.js") > s.find("guide.js"): problems.append(f"{rel}: manifest.js must be loaded before guide.js")
    name = p.name
    if re.match(r"^\d+-", name):          # a topic page
        layers = layers_of(s)
        if len(layers) != 3: problems.append(f"{rel}: topic page needs exactly 3 layers, found {len(layers)}")
        else:
            got = [count(r'<div class="q[ "]', L) for L in layers]
            if got[0] < 2 or got[1] < 3 or got[2] < 1: problems.append(f"{rel}: questions per layer are {got}; need at least 2, 3, 1")
            if 'class="q written"' not in layers[2]: problems.append(f"{rel}: layer 3 needs a short answer (.q.written)")
        for cls, what in (("fit", "Where this fits strip"), ("dots", "Connect the dots box"), ("lessons", "prev/next nav")):
            if f'class="{cls}"' not in s: problems.append(f"{rel}: missing {what}")
        if not re.search(r'class="(demo|stepper|compare|drill)', s): problems.append(f"{rel}: no interactive block at all")
        if 'class="tag"' not in s: problems.append(f"{rel}: no slide citations (<span class=\"tag\">L19 p7</span>)")
        # Length: the reader has three days. Visible prose including questions, without SVG and scripts.
        vis = re.sub(r"<(script|svg)\b.*?</\1>", " ", s, flags=re.S)
        words = lambda h: len(re.sub(r"<[^>]+>", " ", h).split())
        total, per = words(vis), [words(L) for L in layers_of(vis)]
        if total > 2600: problems.append(f"{rel}: {total} words (layers {per}); the limit is about 2,400. Trim paragraphs, keep formulas and questions")
        elif len(per) == 3 and per[0] > 480: problems.append(f"{rel}: layer 1 has {per[0]} words; the big picture must stay near 400")
        else: notes.append(f"{rel}: {total} words, layers {per}")
    for m in re.finditer(r'<ul class="rubric" data-need="(\d+)">(.*?)</ul>', s, re.S):
        if not 0 < int(m.group(1)) < count(r"<li>", m.group(2)):
            problems.append(f"{rel}: data-need=\"{m.group(1)}\" on a rubric with {count(r'<li>', m.group(2))} lines; it must be smaller than the number of lines")
    if name.startswith(("quiz", "mock-")):
        summary, key_problems, key_warn = keys.check(s)
        notes.append(f"{rel}: {summary}")
        problems += [f"{rel}: {x}" for x in key_problems]
        notes += [f"{rel}: {x}" for x in key_warn]
    if name.startswith("quiz"):
        if "data-exam" not in body: problems.append(f"{rel}: quiz page needs data-exam on <body>")
        tf = count(r'class="opts tf"', s); wr = count(r'class="q written"', s)
        notes.append(f"{rel}: {tf} true/false, {nq - tf - wr} multiple choice, {wr} short answers")

print(f"static: {len(pages)} page(s), {len(problems)} problem(s)")
for x in problems: print("  PROBLEM", x)
for x in notes: print("  note   ", x)
sys.exit(1 if problems else 0)
