# Multi-doser poster C: on the first powder-doser poster's landscape layout

Asked for on PR 227 (5 Dec 2026): the same landscape layout as the single-doser poster, its cost comparison figure and
text word for word, headshots with names at the bottom, the BYU VCL and BYU logos, no "01/02" labels, no grey fine print,
no issue or PR numbers on the poster.

| File | What it is |
|---|---|
| [`poster.pdf`](poster.pdf) | 54 × 36 in, for the printer |
| [`poster.png`](poster.png) | Preview, 2400 px wide |
| [`poster.pptx`](poster.pptx) | One-slide PowerPoint copy, 54 × 36 in: headings, names and prompts stay text |
| [`poster.html`](poster.html) | The source the three are made from (open in Chrome) |
| [`SOURCES.md`](SOURCES.md) | Where every word, number and picture comes from (what used to be fine print) |
| [`chemistry-options/`](chemistry-options) | Other ways to draw the top-left chemistry panel, and published figures to borrow ideas from |

| Place | Panel |
|---|---|
| Plum column | Billboard B, "We designed a **three-powder doser** to **run overnight**", the design status, and the by-hand vs. doser pictograph without its fine print |
| Top left | The chemistry: in a living polymerization, the dosing schedule sets the polymer (same powders, three schedules, three chains) |
| Top right | The cost comparison from the first poster, word for word |
| Bottom left | Generative prototyping as a chain: three real prompts from the #204 thread, each with what the agent sent back |
| Bottom right | The three-auger design over one beaker and one balance, with its price set like the first poster's ("$860 + $1500 (scale)") |
| Footer | QR code and address of the project page, the six authors' headshots with names, the VCL and BYU logos |

## Rebuilding

```bash
pip install playwright python-pptx segno pillow fonttools brotli
export CHROME=/usr/bin/google-chrome

python make_chem_variants.py                       # ../panels/chem_v1..v4.html
(cd ../panels && python build_panels.py chem_v1.html chem_v2.html chem_v3.html chem_v4.html p0_pictograph_c.html --dpi 200)
python make_poster.py                              # poster.html
python build.py                                    # poster.pdf, poster.png, build/check.txt
(cd .. && python html_to_pptx.py landscape-c/poster.html) && cp build/poster.pptx .
```

`build.py` checks the live text (smallest 30 pt; nothing off the page). The text inside the drawings is checked by
`build_panels.py` when they are made (28 pt or more).

## Before printing

1. Ask Philip whether he is happy to be listed as an author and to have his question quoted.
2. Pick the chemistry drawing (top left) from [`chemistry-options/`](chemistry-options).
3. Check the board size. This is 54 × 36 in, like the first poster; HIYER's template is 40 × 30 in (74 %).
4. Scan the QR code from the printed size.
