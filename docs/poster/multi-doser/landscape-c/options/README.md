# Poster C: options for the pictograph, the cost figure and the flow between the panels

> **Since the second round on 10 Dec 2026** the poster has moved on from these: Ethan kept the pictograph on the poster (with its two chemist scenes redrawn), chose cost layout **a** with a "Rotation-only" note on the Autotrickler, and asked for bigger panels and a link between the two top panels. The files here were made before that, so they show cost layout b, the first chemists and the old margins. See [`../README.md`](../README.md).

Asked for on PR 227 by Ethan (10 Dec 2026): "On the left panel make any text on the graphic that is gray and not high
contrast a higher contrast color like yellow or white. Also provide some other options for that graphic. This will be
printed very small, so also adjust the cost comparison figure to focus on only a few of the most relevant pictures in it
so that they can be bigger (maybe only one market comparison). I received some feedback that the flow between the four
panels can be hard to follow. Look at some options to make the ideas connect and flow through the four panels better."

On the poster itself ([`../poster-hiyer.pdf`](../poster-hiyer.pdf), and the 54 × 36 in and 36 × 48 in copies):
- **The pictograph's grey words are white**: the times, "gone home: no doses until 8 AM", "loads the powders" and the
  z's. They were lavender grey (#c9b8c7). Yellow stays for the doser's words ("can continue overnight", "the night
  shift"), so it keeps pointing at the message. Before and after: [`../previews/contrast-cost-before-after.png`](../previews/contrast-cost-before-after.png).
- **The cost figure is cost layout b**: one market comparison, the Mettler Toledo Quantos ($75k), against the $500
  trickler's jammed tube ("Jamming (fine powders)", "$500 + $1500 (scale)"). Two pictures instead of six, so the tube
  prints about 2.4 times as wide. Both pictures are cut unchanged from the first poster's figure, with its own labels.
  The heading is unchanged.

Everything else here is an option. Each is the HIYER file (26.7 × 20 in) with one thing changed, made by
[`../make_options.py`](../make_options.py) from poster-4x3.html.

## The pictograph ([`pictograph.png`](pictograph.png))

![](pictograph.png)

| Option | What it shows | Whole poster |
|---|---|---|
| On the poster now | The two strips, by hand and with the doser, with the words in white | [`../poster-hiyer.png`](../poster-hiyer.png) |
| Clocks | Two 24-hour dials, 8 AM at the top: a dot for each hourly dose, day and night shaded. By hand the dots stop at 5 PM | [`picto-clocks/poster-hiyer.png`](picto-clocks/poster-hiyer.png) |
| Powder added | Powder added against time over a day and a night: by hand the line goes flat after work, the doser's keeps climbing. Each step is coloured by its powder | [`picto-mass/poster-hiyer.png`](picto-mass/poster-hiyer.png) |
| Simpler strips | The same two strips without the people and benches: bigger dots and words ("doses by day", "no doses", "you load it", "it doses") | [`picto-simple/poster-hiyer.png`](picto-simple/poster-hiyer.png) |

All four use the same example (a dose of A or B every hour from 8 AM; the last dose by hand at 5 PM). Every word is
white or yellow, at 32 pt or more at the 54 × 36 in size. Made by
[`../make_pictograph_options.py`](../make_pictograph_options.py) (`../../panels/p0c_*.html`).

## The cost figure ([`cost.png`](cost.png))

![](cost.png)

| Layout | Pictures | Whole poster |
|---|---|---|
| **b, on the poster** | Quantos $75k; the trickler's jammed tube, biggest, with $500 + $1500 (scale) on it | [`../poster-hiyer.png`](../poster-hiyer.png) |
| a | Quantos $75k; the Autotrickler v4 and its jammed tube side by side, $500 + $1500 (scale) under them | [`cost-a/poster-hiyer.png`](cost-a/poster-hiyer.png) |
| c | Quantos $75k; the Autotrickler v4 alone, at full height, with the price and "Jamming (fine powders)" as words | [`cost-c/poster-hiyer.png`](cost-c/poster-hiyer.png) |
| d | The CHRONECT XPR ($300k, the dearest) in place of the Quantos, then as a | [`cost-d/poster-hiyer.png`](cost-d/poster-hiyer.png) |
| The first poster's whole figure | Quantos, MTI, CHRONECT XPR, Autotrickler, Rotation-only, jammed tube (poster C until 10 Dec 2026) | [`cost-full/poster-hiyer.png`](cost-full/poster-hiyer.png) |

Made by [`../make_cost_focus.py`](../make_cost_focus.py). To put another layout on the poster, set `COST_IMG` in
[`../make_poster.py`](../make_poster.py) (`../figures/bottleneck_panel.png` is the whole figure) and rebuild as in
[`../README.md`](../README.md#rebuilding).

## The flow between the four panels ([`flow.png`](flow.png))

The panels already tell a story: the chemistry needs doses on a schedule, buying a dispenser is expensive (and the cheap
one jams), so we prototyped one with an AI agent, and this is the design. What's missing is anything that says so
between the panels. Three ways to add it, each a complete poster ready to print:

![](flow.png)

| Option | What changes | Ready to print |
|---|---|---|
| 1. Linking words | Two headings start with the link to the panel before: "**So** we prototyped a doser with an AI agent:" and "**Our design:** three augers share one beaker and one balance, …". No new elements; the cost heading stays word for word | [PDF](flow-words/poster-hiyer.pdf) · [PNG](flow-words/poster-hiyer.png) |
| 2. Arrows | Plum arrows from heading to heading in reading order: chemistry → cost, a line from under the cost figure back to the prompt chain, prompt chain → hardware | [PDF](flow-arrows/poster-hiyer.pdf) · [PNG](flow-arrows/poster-hiyer.png) |
| 3. A question over each heading | "Why dose on a schedule?", "Why not just buy one?", "How we designed it", "What we designed", in plum. The second is the question from the 2026-12-04 review ([36:21]) | [PDF](flow-questions/poster-hiyer.pdf) · [PNG](flow-questions/poster-hiyer.png) |
| **1 + 2. Words and arrows** (suggested) | Both: the words say why each panel follows, the arrows say where to look next | [PDF](flow-words-arrows/poster-hiyer.pdf) · [PNG](flow-words-arrows/poster-hiyer.png) |

Option 3 is the most explicit, but it is close to the "01 Cost" kickers Sterling asked to drop on 5 Dec 2026 ("You don't
need that '01', '02' … It's self-evident"). The pictograph and the cost layout in these PDFs are the poster's. In
[`../make_poster.py`](../make_poster.py), `FLOW = ("arrows",)` or `("kickers",)` and the headings `H_CHAIN` and `H_HW`
put an option on the poster itself.

## Rebuilding

```bash
cd docs/poster/multi-doser/landscape-c
export CHROME=/usr/bin/google-chrome
python make_cost_focus.py && python make_pictograph_options.py
(cd ../panels && python build_panels.py cost_focus_a.html cost_focus_b.html cost_focus_c.html cost_focus_d.html \
                p0c_clocks.html p0c_mass.html p0c_simple.html --dpi 200)
python make_options.py --build --sheets      # every option (or name some), then cost.png, pictograph.png, flow.png
```

`--build` keeps each option's PNG, and the PDF of the flow options; it deletes the PowerPoint copies (3.5 MB each) and
the 48 × 36 in sources. `python make_options.py --build --pptx flow-words-arrows` keeps that option's PowerPoint copy
(`options/flow-words-arrows/poster-hiyer.pptx`).
