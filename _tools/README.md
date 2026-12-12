# Building pages for the CMPE 249 final study guide

This folder holds the tools and rules for writing guide pages. Read all of it before writing a page.
Then read two finished pages as the model to copy: `m2/4-segmentation-metrics-losses.html` and
`m2/5-things-vs-stuff.html`. For a hub and a quiz, copy `m2/index.html` and `m2/quiz.html`.

## Who reads the guide

A CS student three days before a closed-book final (12 true/false, 12 multiple choice, 10 short
answers with sub-parts; short answers are compare-and-contrast, explain-why, explain-a-strategy;
no calculations). They say they do not understand this material well. Earlier lessons failed when
they were too dense or assumed prerequisites. So:

- Layer 1 must work for someone with no background in the topic. Define every term the first
  time it appears. Say what problem the method solves before saying how.
- Assume no intuition for tensor shapes or channel-level operations: when a shape appears, say
  what each axis means in words.
- One idea per paragraph. Short sentences. Plain words. No filler and no hype.
- **Length limits** (visible prose including questions; SVG and scripts not counted): a topic
  page is at most about 2,400 words; layer 1 about 400; layers 2 and 3 about 900 each. The
  Module 2 pages are 1,350 to 1,900. Put detail in a stepper, a compare table or a small table
  instead of paragraphs. `check.sh` reports the count and fails a page over 2,600 words or with
  a layer 1 over 480.
- Go deeper only in layers 2 and 3. Layer 3 holds what the exam can ask: trade-offs, the slide's
  own numbers and phrases, comparison tables, and the short answer.

## Content rules

1. **Slides are the source of truth.** The exam follows the professor's slides. Cite the deck and
   page for every claim that comes from a slide: `<span class="tag">L19 p7</span>` (lecture 19,
   page 7). Quote the slide's key phrases exactly, in quotation marks, where the wording matters.
2. **Read the slides as images, not only as text.** Extracted text silently drops formulas,
   diagrams and architecture figures. Open every on-outline slide that has a formula, a figure, a
   pipeline diagram or a table as a page image (Read tool, `pages` parameter) before writing about
   it. If the slide shows a formula, show that formula.
3. **Anything not on a slide is tagged.** `<span class="tag add">added for intuition</span>`,
   `<span class="tag add">my inference</span>`, `<span class="tag add">added precision</span>`.
   Add as little as needed for understanding. Never present an addition as slide content.
4. **Adjacent material** (same lecture, not on the exam outline) gets one short aside tagged
   `<span class="tag">adjacent, skim</span>`, or is left out.
5. **Do not turn an intuition into a rule.** These mistakes were caught in review of the pilot:
   - ranking methods "from worst to best" when the slide only lists them;
   - a multiple-choice stem with two defensible answers ("which metric *can* ...");
   - "objects must be box-shaped", "X needs no class list": overstated;
   - "A is why B" when there are two causes;
   - inferring a result from one factor alone ("95% of points, so 95% of the loss").
   Prefer "can", "tends to", and the slide's own wording. If the slide's wording is loose, keep
   it, quote it, and add one tagged line with the precise version; accept both in rubrics.
6. **If the outline names something the slides barely cover**, teach exactly what the slides give
   (after checking the slide image), then add
   `<p class="aside"><span class="tag">to be added</span> ...</p>` saying what is missing. Do not
   fill the hole from papers. Report it.
7. **Diagrams are redrawn** as inline SVG. No slide screenshots, no `<img>`, no external files,
   no CDN. The guide must work from `file://` and from a zip.
8. **No personal information**: no student, professor or university names in pages.
9. **Connect the dots.** Every topic says where it sits on the course path and where its idea
   returns in other modules, with links (see `sitemap.txt` for every page that will exist; link
   to planned pages freely, they are being written in parallel).

## Topic page skeleton

File name `mN/K-short-name.html`, exactly as listed in `sitemap.txt`.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>3.2 PointPillars</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/guide.js" defer></script>
<!-- only if a demo uses the toy LiDAR scan: <script src="../assets/scene.js" defer></script> -->
</head>
<body data-page="m3-2" data-path="m3/2-pointpillars.html" data-root="../">
<main>

<p class="crumbs"><a href="../index.html">Guide</a> › <a href="index.html">Module 3</a> › Topic 2 of 4</p>
<p class="kicker">Module 3 · 3D LiDAR detection · slides L19 p3–20</p>
<h1>PointPillars</h1>
<p class="subtitle">One sentence that says the idea.</p>

<div class="fit">
  <b class="hd">Where this fits</b>
  <div class="flow"><span>Sensor</span><i>→</i><span>Representation</span><i>→</i><span class="here">Network</span><i>→</i><span>Perception output</span><i>→</i><span>Planning</span></div>
  <dl>
    <dt>Builds on</dt><dd>link to the page it needs, and the one idea taken from it.</dd>
    <dt>Feeds</dt><dd>what later topics or modules reuse.</dd>
    <dt>Why driving needs it</dt><dd>one sentence.</dd>
  </dl>
</div>

<details class="layer" open>
<summary><span class="ln">1</span>Big picture</summary>
... the problem, the idea, one demo or diagram ...
... 2 true/false checks ...
</details>

<details class="layer">
<summary><span class="ln">2</span>How it works</summary>
... step-through pipeline, shapes in words, second demo or compare table ...
... 3 multiple-choice checks ...
</details>

<details class="layer">
<summary><span class="ln">3</span>Exam detail</summary>
... numbers, formulas, trade-off table, strengths and weaknesses, what it is compared against ...
... 1 short answer with 3 parts ...
</details>

<div class="dots">
  <b class="hd">Connect the dots</b>
  <ul><li><strong>Idea.</strong> Where it returns, with a <a href="../m5/1-lss.html">link</a>.</li></ul>
</div>

<p class="score"></p>
<nav class="lessons"><a href="1-benchmarks-metrics.html">← Previous title</a><a href="3-centerpoint.html">Next: title →</a></nav>

</main>
<script>
document.addEventListener("DOMContentLoaded", function () {
  // demo code; must be inside DOMContentLoaded because guide.js is deferred
});
</script>
</body>
</html>
```

The `.flow` strip can use a path that suits the module (for example
`Cameras → Image features → Lift to 3D → BEV grid → Heads`), with the current step as
`class="here"`. Layers 2 and 3 start closed; answering every check in a layer opens the next.

## Components (all handled by `assets/guide.js`)

**True/false**
```html
<div class="q" data-correct="f">
  <p class="prompt">Statement.</p>
  <div class="opts tf"><button data-opt="t">True</button><button data-opt="f">False</button></div>
  <div class="explain">False. Why, in one or two sentences.</div>
</div>
```
**Multiple choice**: four options, exactly one defensible answer, distractors that are real
misconceptions.
```html
<div class="q" data-correct="b">
  <p class="prompt">Question?</p>
  <div class="opts">
    <button data-opt="a">...</button><button data-opt="b">...</button>
    <button data-opt="c">...</button><button data-opt="d">...</button>
  </div>
  <div class="explain">Why b, and why the tempting wrong option is wrong.</div>
</div>
```
**Short answer**: a scenario prompt and 2–3 parts; each part has 3–4 rubric points that a slide
supports. Parts ask to compare, contrast, or explain why.
```html
<div class="q written">
  <p class="prompt">Scenario.</p>
  <div class="part">
    <p class="pp">(a) Compare X and Y ...</p>
    <textarea></textarea>
    <ul class="rubric"><li>point</li><li>point</li><li>point</li></ul>
  </div>
  <div class="part"> ... (b) ... </div>
  <div class="explain">One closing remark that ties the parts together.</div>
</div>
```
The closing `</div>` of every `.q` must be on its own line at column 0 (the checker relies on it).
Do not write `id` or `data-id` on questions; ids are stamped later.

**Step-through pipeline**: chips come from `data-label`; SVG groups with `data-s="2"` light up on
step 2 (`data-s="2,3"` for both).
```html
<div class="stepper">
  <svg class="diagram" viewBox="0 0 680 64" role="img" aria-label="describe the pipeline">
    <g data-s="1"><rect class="d-box" x="2" y="14" width="100" height="36" rx="4"/><text class="d-text" x="52" y="37" text-anchor="middle">Points</text></g>
    <path class="d-line" d="M102 32h14"/>
  </svg>
  <div class="step" data-label="Pillars"><h4>Step title</h4><p>What happens, and the shape in words.</p></div>
  <div class="step" data-label="Encoder"> ... </div>
</div>
```
**Compare tool**: any number of items; the reader picks two. It has a recall mode built in.
```html
<div class="compare" data-title="Pick two detectors" data-a="PointPillars" data-b="CenterPoint">
<script type="application/json">
{"axes":["Key idea","Strength","Weakness","When it wins"],
 "items":{"PointPillars":["...","...","...","..."],"CenterPoint":["...","...","...","..."]}}
</script>
</div>
```
**Order drill** (label the pipeline from memory): `<div class="drill order" data-answer="Pillars|Encoder|Scatter|2D backbone|Head"><p class="prompt"><strong>Rebuild the pipeline.</strong> Tap the stages in order.</p></div>`

**Sort drill**: `<div class="drill sort" data-bins="Anchor-based|Anchor-free"><p class="prompt"><strong>Sort them.</strong></p><span data-bin="Anchor-free" data-why="one line why">CenterPoint</span> ... </div>`

**Demo box**
```html
<div class="demo">
  <b class="hd">Demo: name</b>
  <div class="ctl"><span class="seg" id="x-mode"><button data-v="a" class="on">Mode A</button><button data-v="b">Mode B</button></span></div>
  <canvas id="x"></canvas>
  <div class="ctl"><label>Slider label <input type="range" id="x-s" min="0" max="10" value="3" step="1"></label></div>
  <div class="legend" id="x-leg"></div>
  <p class="read" id="x-read"></p>
  <p class="note">What to notice.</p>
</div>
```
A part that asks for "two examples" and lists more acceptable ones gets a cap:
`<ul class="rubric" data-need="2">` makes the part worth 2 points, so any 2 ticked lines are full
marks and the page says "Any 2 of these 4 earn full marks for this part." Without it every line
is a required point. When a part mixes required points with alternatives, write the alternatives
as slot lines: `<li>First valid example (A / B / C)</li><li>Second valid example from that list</li>`.

**Optional reading**: `<details class="more"><summary><b>Optional:</b> title</summary> ... </details>`
folds away neighbouring models, benchmark tables and other detail that no question depends on.

**Other classes**: `<p class="formula">`, `<div class="aside">`, `<div class="win">` (key
takeaway box), `<p class="caption">` under a diagram, `<div class="scroll"><table>` for tables,
`<span class="soon">` is no longer needed (every module exists now, so link instead).
SVG classes: `d-box d-line d-accent d-dash d-text d-small d-acc-text d-mut`. Use `viewBox`
width 680 so diagrams match the column.

## Demo code

```js
document.addEventListener("DOMContentLoaded", function () {
  var cv = document.getElementById("x"), s = document.getElementById("x-s"), read = document.getElementById("x-read");
  var redraw = FG.canvas(cv, function (ctx, w, h) {          // w, h in CSS pixels; called on resize and theme change
    var fg = FG.css("--fg"), mu = FG.css("--muted"), ac = FG.css("--accent"), rule = FG.css("--rule"),
        bg = FG.css("--bg"), ok = FG.css("--ok"), bad = FG.css("--bad");   // always take colours from the theme
    // draw with ctx ...
    read.textContent = "what the numbers are now";
  }, function (w) { return w < 460 ? 0.8 : 0.45; });         // height/width; taller on phones
  s.addEventListener("input", redraw);
  FG.seg(document.getElementById("x-mode"), function (v) { mode = v; redraw(); });
});
```
- `FG.mix(colorA, colorB, t)` blends two `#rrggbb` colours. `FG.css(name)` reads a theme colour.
- `assets/scene.js` gives a toy LiDAR sweep of a street (two cars, a pedestrian, a building, a
  hedge): `Scene.points` (`x, y, z, r, ai, ei, c, id`), `Scene.objects`, `Scene.classes`,
  `Scene.view`, `Scene.topView`, `Scene.drawSensor`. Read the file before using it. Do not edit it.
- A demo exists to make one idea click. Give it one or two controls and a `.read` line that puts
  the result in words. Say under it what to notice.
- **A toy demo must be self-consistent and must state its simplifications**, tagged as added
  (see the occupancy demo's rule line in `m2/5-things-vs-stuff.html`). A demo that shows
  something false is worse than no demo.
- Colours must work in light and dark themes and never be the only signal (add labels).
- Under 460 px wide, stack labels above bars instead of beside them.
- Animation must respect `prefers-reduced-motion` and must not be the only way to see the result.

What each topic page should contain, at minimum: one canvas demo or animated diagram that shows
the core idea; one step-through pipeline for the architecture or procedure; one compare table;
an order or sort drill where there is a pipeline or a classification to memorize.

## Hub, quiz, and the two extra files per module

- **Hub** `mN/index.html`: copy `m2/index.html` (module flow SVG with links, topic cards with
  `data-prog`, outline-coverage table). It loads `../assets/manifest.js` before `guide.js`.
- **Quiz** `mN/quiz.html` (`<body ... data-exam>`): 12 true/false, 12 multiple choice, 6 short
  answers with 2–3 parts, all new (not copies of the topic-page checks), spread across the
  module's topics, each `.explain` ending with a link back to its topic. Copy the two intro boxes
  and the `<p class="note" data-mode-note></p>` line from `m2/quiz.html`. A module built by two
  people has `quiz-a.html` and `quiz-b.html`, each 6 / 6 / 3.
- **Mock-exam questions** `mN/_mock.html` (or `_mock-a.html` / `_mock-b.html`): a bare fragment,
  no `<html>`, holding extra questions for the two cross-module mock exams, in the same markup,
  under three comment markers `<!-- TF -->`, `<!-- MCQ -->`, `<!-- SA -->`. Exam-level difficulty,
  not duplicates of the quiz. The count is given in your task.
- **Compare data** `mN/_compare.json` (or `_compare-a.json` / `_compare-b.json`): one or more families for the
  cross-module compare page:
  `[{"family":"3D LiDAR detectors","axes":["Key idea","Strength","Weakness","When it wins"],"items":{"PointPillars":[...]}}]`.
  Every cell must be supportable from the slides.

## Testing (required before you report)

```bash
export FG_SCRATCH=<the scratch folder given in your task>
_tools/check.sh <tag> mN/1-....html mN/2-....html mN/quiz.html     # static + browser click-through
_tools/shot.sh <tag> "mN/2-....html?all,only=.demo" $FG_SCRATCH/shots-<tag>/demo.png   # then Read the PNG
```
- `check.sh` must end with `CHECK PASSED` for every page you wrote.
- `python3 -I _tools/keys.py mN/quiz*.html mN/_mock*.html` must print no PROBLEM line. It checks
  that a question cannot be guessed from how it is built: the correct option is not usually the
  longest one, key letters do not repeat or cycle, true/false answers do not alternate. The same
  rules run inside `check.sh` for quiz and mock pages.
- Take a screenshot of every canvas demo and every SVG diagram and look at it (Read the PNG):
  labels readable and not overlapping, nothing clipped, the picture shows what the caption says.
  Check at least one demo per page at phone width (`... out.png 390 800`) and one in light theme
  (`... out.png 760 900 light`). `only=` takes any CSS selector, for example
  `only=.demo:has(%23my-canvas)`; click a mode first with its `data-v`, as in `?all,bev,only=.demo`.
- Never run `_tools/stamp.py` in the real guide, and never edit `assets/`, `_tools/`, the root
  pages, or another module's folder. Other people are writing those at the same time.

## Final self-audit (required)

Before reporting, re-open the slide images you cited and check, one by one: every number, every
formula, every quoted phrase, every answer key, every rubric point. Then check each multiple-choice
question for a second defensible answer, and each true/false for a reading under which the other
answer is right. Fix what you find.

## Sources

- **Lecture PDFs** sit one folder above the guide: `../CMPE249 Lecture19-1027.pdf` is lecture 19
  ("L19"). For lecture 9 use `Lecture9-0919`; the file `Lecture9.pdf` is a duplicate. Read page
  images with the Read tool's `pages` parameter (at most 20 pages per call).
- **Extracted text**, one file per deck with `===== PAGE n =====` markers, is in the folder named
  in your task. Fast to skim and search, but it has no formulas or figures.
- **Slide index** `../reference/slide-index.tsv`: one row per slide with columns
  `lecture, page, title, code, named, depth, note, repeat_of`. `code` is the outline bullet
  (for example M3a, M3b, M3c; M3x means same module but not on the outline). A row with
  `repeat_of` filled in is a copy of an earlier slide: skip it. List your slides with
  `awk -F'\t' '$4 ~ /^M3/ && $8 == ""' ../reference/slide-index.tsv`.

## What to report when you finish (keep it under 450 words)

1. Files written, and the last lines of `check.sh` (it must say `CHECK PASSED`).
2. Per topic page: the slides it is built from and the demos it has.
3. Outline items the slides barely cover, and what placeholder you left.
4. Anything you are unsure about, or where a slide was ambiguous or looked wrong.
5. Thread stops for `threads.html`: for each of these recurring ideas your pages touch, give the
   page and one sentence. Depth: measured or guessed · The bird's-eye-view grid · Most of space is
   empty · Things vs stuff · Class imbalance and losses · Who is responsible for this object
   (anchors, centres, queries) · IoU used again. Suggest a new thread if your module has one.
6. One line per topic page for its card on the home page.
