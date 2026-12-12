#!/usr/bin/env python3
"""Answer-key patterns: can a question be guessed from how it is built?

  python3 -I _tools/keys.py m3/quiz.html m3/_mock.html ...

For each file it prints the true/false keys, the multiple-choice keys, and how often the
correct option is the longest one, and it exits 1 when a pattern would help a guesser:
the correct option is usually the longest, the same letter repeats, the letters cycle, or
true/false answers come in long runs. static.py applies the same rules to quiz and mock pages.
"""
import html, re, sys

Q_BLOCK = re.compile(r'<div class="q"([^>]*)>(.*?)\n</div>', re.S)


def _text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()


def _run(seq):
    best = cur = 0
    for i, x in enumerate(seq):
        cur = cur + 1 if i and x == seq[i - 1] else 1
        best = max(best, cur)
    return best


def check(source, fragment=False):
    """Return (summary, problems, warnings) for one page or _mock fragment."""
    tf, mc, longest, standout, warn = [], [], 0, 0, []
    for m in Q_BLOCK.finditer(source):
        key = re.search(r'data-correct="([^"]+)"', m.group(1))
        if not key:
            continue
        key, body = key.group(1), m.group(2)
        if 'class="opts tf"' in body:
            tf.append(key)
            continue
        opts = {o.group(1): len(_text(o.group(2))) for o in re.finditer(r'<button data-opt="(\w)">(.*?)</button>', body, re.S)}
        if key not in opts or len(opts) < 2:
            continue
        mc.append(key)
        others = sorted((v for k, v in opts.items() if k != key), reverse=True)
        if opts[key] > others[0]:
            longest += 1
            if opts[key] >= 1.25 * others[0]:
                standout += 1
        ex = re.search(r'<div class="explain">(.*?)</div>', body, re.S)
        if ex and re.search(rf"\b[Oo]ption {key}\b", _text(ex.group(1))):
            prompt = _text(re.search(r'<p class="prompt">(.*?)</p>', body, re.S).group(1))[:50]
            warn.append(f'explanation speaks of "option {key}", which is the key: "{prompt}..."')
    problems, n = [], len(mc)
    if n:
        if longest > max(1, round(n / 3)):
            problems.append(f"the correct option is the longest in {longest} of {n} multiple-choice questions (at most {max(1, round(n / 3))})")
        if standout > max(1, n // 6):
            problems.append(f"the correct option is 25% longer than every other option in {standout} of {n} (at most {max(1, n // 6)})")
        counts = {k: mc.count(k) for k in "abcd"}
        if n >= 8:
            if _run(mc) >= 3: problems.append(f"multiple-choice keys repeat a letter 3 times in a row: {''.join(mc)}")
            if any(abs(c - n / 4) > 1 for c in counts.values()): problems.append(f"multiple-choice keys are uneven: {counts}")
            if all(mc[i] == mc[i - 4] for i in range(4, n)): problems.append(f"multiple-choice keys cycle: {''.join(mc)}")
        elif n >= 5:
            if _run(mc) >= 2 or max(counts.values()) > 2: problems.append(f"multiple-choice keys repeat: {''.join(mc)}")
        elif fragment and len(set(mc)) != n:
            problems.append(f"a fragment's multiple-choice keys must all differ: {''.join(mc)}")
    t = len(tf)
    if t:
        true = tf.count("t")
        if t >= 6:
            if _run(tf) >= 4: problems.append(f"true/false keys have a run of {_run(tf)}: {''.join(tf)}")
            if not t / 3 <= true <= 2 * t / 3: problems.append(f"true/false keys are lopsided: {true} true of {t}")
            flips = sum(1 for i in range(1, t) if tf[i] != tf[i - 1])
            if t >= 8 and flips > 0.8 * (t - 1): problems.append(f"true/false keys almost always alternate: {''.join(tf)}")
        elif fragment and true * 2 != t:
            problems.append(f"a fragment needs as many true as false statements: {''.join(tf)}")
    summary = f"T/F {''.join(tf) or '-'} | MCQ {''.join(mc) or '-'} | longest option is the key in {longest} of {n}, clearly longest in {standout}"
    return summary, problems, warn


if __name__ == "__main__":
    bad = 0
    for path in sys.argv[1:]:
        src = open(path, encoding="utf-8").read()
        summary, problems, warn = check(src, fragment="/_mock" in path or path.startswith("_mock"))
        print(f"{path}: {summary}")
        for x in problems: print("  PROBLEM", x)
        for x in warn: print("  check  ", x)
        bad += len(problems)
    sys.exit(1 if bad else 0)
