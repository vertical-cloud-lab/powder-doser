# Multi-doser poster C: on the first powder-doser poster's layouts, landscape and portrait

Asked for on PR 227 (5 Dec 2026): the same landscape layout as the single-doser poster, its cost comparison figure and
text word for word, headshots with names at the bottom, the BYU VCL and BYU logos, no "01/02" labels, no grey fine print,
no issue or PR numbers on the poster.

| File | What it is |
|---|---|
| [`poster.pdf`](poster.pdf) | Landscape, 54 × 36 in, for the printer |
| [`poster.png`](poster.png) | Landscape preview, 2400 px wide |
| [`poster.pptx`](poster.pptx) | Landscape as a one-slide PowerPoint: headings, names and prompts stay text |
| [`poster-portrait.pdf`](poster-portrait.pdf) | Portrait, 36 × 48 in, for the printer |
| [`poster-portrait.png`](poster-portrait.png) | Portrait preview, 2400 px wide |
| [`poster-portrait.pptx`](poster-portrait.pptx) | Portrait as a one-slide PowerPoint |
| [`poster-hiyer.pdf`](poster-hiyer.pdf) | **The landscape at HIYER's size, for HIYER's printer**: 26.7 × 20 in, HIYER's template slide. The landscape laid out again in the slide's 4:3 shape ([`poster-4x3.html`](poster-4x3.html), 48.06 × 36 in) and scaled by 5/9. Made by [`fit_hiyer.py`](fit_hiyer.py) |
| [`poster-hiyer.png`](poster-hiyer.png), [`poster-hiyer.pptx`](poster-hiyer.pptx) | Its preview (2400 px wide) and its PowerPoint copy, on a slide of exactly the template's size |
| [`poster.html`](poster.html), [`poster-portrait.html`](poster-portrait.html) | The sources the others are made from (open in Chrome), both written by [`make_poster.py`](make_poster.py) |
| [`SOURCES.md`](SOURCES.md) | Where every word, number and picture comes from (what used to be fine print) |
| [`chemistry-options/`](chemistry-options) | Other ways to draw the top-left chemistry panel, and published figures to borrow ideas from |
| [`options/`](options) | **Options from 10 Dec 2026** (Ethan on PR 227): three other pictographs, four other cost layouts, and four ways to make the four panels flow (linking words, arrows, a question over each heading), each in the HIYER file; the flow options as PDFs ready to print. Made by [`make_options.py`](make_options.py) ([README](options/README.md)) |
| [`billboard-options/`](billboard-options) | The billboards said in the 2026-12-04 poster review, set side by side in the plum column (made by [`billboard_options.py`](billboard_options.py)) |

| Place | Panel |
|---|---|
| Plum column | The billboard, "Our generatively prototyped **three-auger powder dispenser** could allow **chemists to go home at night**" (since 10 Dec 2026, Ethan on PR 227: "Change the title again from 'could be an answer to chemists' prayers' to 'could allow chemists to go home at night'"; the ending is Sterling's line from the 2026-12-04 review, option 4 of [`billboard-options/`](billboard-options)), and below it the by-hand vs. doser pictograph without its fine print. Its doser row says "can continue overnight" (Ethan on PR 227, 9 Dec 2026; it said "would" before). Since 10 Dec 2026 its secondary words (the times, "gone home: no doses until 8 AM", "loads the powders", the z's) are white instead of lavender grey, for printing small (Ethan on PR 227: "make any text on the graphic that is gray and not high contrast a higher contrast color like yellow or white"); other pictographs are in [`options/`](options/README.md#the-pictograph-pictographpng). From 9 to 10 Dec the billboard ended "could be an answer to chemists' prayers" (option 2, the student's line). Until 9 Dec it was billboard B, "We designed a three-powder doser to run overnight", with "via generative prototyping" under it in place of the title that sat at the top right until 5 Dec 2026; the billboards since say "generatively prototyped" themselves, so the via line went. No status line under the billboard since 5 Dec 2026 (Sterling on PR 227: no need for "not built yet") |
| Top left | The chemistry: when polymer chains grow dose by dose, the dosing schedule sets the polymer (same powders, three schedules, three chains) |
| Top right | The cost comparison: the first poster's heading word for word, and since 10 Dec 2026 one market comparison from its figure, so the pictures print bigger (Ethan on PR 227: "focus on only a few of the most relevant pictures in it so that they can be bigger (maybe only one market comparison)"): the Mettler Toledo Quantos ($75k) and the $500 trickler's jammed tube ("Jamming (fine powders)", "$500 + $1500 (scale)"), both cut unchanged from that figure (layout b of [`make_cost_focus.py`](make_cost_focus.py)). Until then the whole figure, word for word, as Sterling asked on 5 Dec 2026; it and layouts a, c and d are in [`options/`](options/README.md#the-cost-figure-costpng) |
| Bottom left | Generative prototyping as a chain: three real prompts from the #204 thread, each with what the agent sent back |
| Bottom right | The three-auger design over one beaker and one balance, with the dosing animation's three steps marked on it (1 Tilt, 2 Rotate, 3 Tap) and its price set like the first poster's ("$860 + $1500 (scale)") |
| Footer | QR code for #204's dosing animation on the lab's YouTube channel ([`youtu.be/1LzWxOoK2m8`](https://youtu.be/1LzWxOoK2m8), 35 s, since 10 Dec 2026, Ethan on PR 227; from 9 Dec it opened the project page's three-auger section, and before that the single-auger paper's page), labelled "Scan to watch it dose. More:" over the project page's address; the six authors' headshots with names, numbered affiliations (¹ BYU Mechanical Engineering, ² University of Utah Chemistry; Philip had an asterisk until 10 Dec 2026), the VCL and BYU logos, and the HIYER acknowledgement |

The portrait has the same panels, set out like the first poster's portrait version: a plum band across the top (the
billboard, with the pictograph beside it at full size), the wide card (chemistry | cost), the prompt chain and the
hardware side by side, and the footer. Without the title row, the pictograph is back to full size (its smallest words
32 pt; it was set at 91 % to keep the band's height while the title row was there).

**At HIYER's size** ([`poster-hiyer.pdf`](poster-hiyer.pdf), 26.7 × 20 in, the template's slide). Ethan asked for the
portrait at HIYER's size on 9 Dec 2026, then wrote "Meant landscape. Fix that." The landscape is 3:2 and the slide 4:3,
so [`make_poster.py`](make_poster.py) lays the landscape out again in the slide's shape at 9/5 of its size, 48.06 × 36 in
([`poster-4x3.html`](poster-4x3.html)), and [`fit_hiyer.py`](fit_hiyer.py) shrinks that by 5/9 onto the slide, as it did
the portrait. Same panels and words in the same places; the 6 in it is narrower than the 54 × 36 in landscape come from:
- the plum column, 18 in instead of 20.4 in: the billboard at 110 pt instead of 125 pt (still five lines), the pictograph at 92 % (its words 29 pt instead of 32 pt);
- the gutters either side of the cards, 1.6 in instead of 2.4 and 2.5 in;
- the top card's two drawings at 93 % (chemistry and the cost figure; the headings keep 48 pt), the chain card's prompts 6.3 in wide instead of 6.45 in, and smaller headshots (2.0 in) and logos in the footer.

HIYER's template notes and handout put its print at 150 % of the slide (40 × 30 in):

| | 48.06 × 36 in (poster-4x3.html) | HIYER file, 26.7 × 20 in | Printed at 150 %, 40 × 30 in |
|---|---|---|---|
| Billboard | 110 pt | 61 pt | 92 pt |
| Headings | 48 pt | 27 pt | 40 pt |
| Prompts, names, labels | 32–44 pt | 18–24 pt | 27–37 pt |
| Smallest live text (QR label, captions, affiliation) | 30 pt | 17 pt | 25 pt |
| Smallest type in the drawings | 26 pt | 14 pt | 22 pt |
| QR code | 7.0 cm | 3.9 cm | 5.8 cm |

The PowerPoint copy, rendered in LibreOffice, beside the PDF: [`previews/hiyer-pdf-vs-pptx.jpg`](previews/hiyer-pdf-vs-pptx.jpg). The QR code
decodes from both. The portrait at HIYER's size (20 × 26.7 in, upright) is no longer in the folder; `python fit_hiyer.py
--portrait` makes it again.

## From the 2026-12-04 poster review

The meeting with the student about this poster is transcribed (redacted) in
[`../../2026-12-04-poster-review-transcript.md`](../../2026-12-04-poster-review-transcript.md). Its "Points for the
poster", against poster C (landscape and portrait alike). Where the meeting and a later comment on PR 227 differ, the
comment wins (the 01:35 UTC "try again": layout, cost figure word for word, no grey fine print or issue numbers); where
the meeting differs from Philip's own comments on the chemistry, Philip's words win.

| Point (time in the recording) | Poster C |
|---|---|
| A message, not a description ([14:21], [17:21]) | The billboard is one full sentence. Since 10 Dec 2026 it ends with Sterling's line from the meeting, "could allow chemists to go home at night" (Ethan on PR 227). The meeting's candidates are set side by side in [`billboard-options/`](billboard-options) |
| Lean on the chemistry ([16:07], [24:42], [1:01:56]) | Chemistry top left, the pictograph in the plum column, Philip's question in the prompt chain, his affiliation in the footer. Left out on purpose, going with Philip: continuous dosing every few seconds (he asked for a wait between doses, "dose once, then wait an hour, then dose the other") and the glove box as a must ("We can do it in the glovebox or outside!", #117) |
| Audience: mostly mechanical engineers, little jargon ([21:19]-[23:12]) | About 220 words of live text. Changed in that round: "In a living polymerization," became "When polymer chains grow dose by dose,". The title, and with it "self-driving chemistry labs", is gone since 5 Dec 2026 |
| Flow: chemistry, by hand vs. automated, "why didn't you just buy one?", labelled render ([24:42], [36:21], [40:15]-[41:07], [47:10]-[47:52]) | In the places the 01:35 comment set: chemistry top left, cost top right (word for word), labelled render bottom right, the by-hand vs. doser pictograph in the plum column |
| Generative prototyping, not generative CAD ([19:20]-[19:59]) | The billboard says "generatively prototyped" (since 9 Dec 2026; from 5 to 9 Dec it ended "via generative prototyping", in place of the title, which led with it); the chain heading says "We prototyped the doser with an AI agent". The three outputs shown are CAD |
| The student's role through prompts ([27:22], [30:09]-[31:36]) | Bottom left: three real prompts, two of them the student's, shortened with ellipses, each with what came back, drawn for presenting rather than as GitHub screenshots |
| Animations first, then static figures ([43:11]) | The pictograph and the prompt chain are stills of the two animations in [`../animations/`](../animations). The YouTube playlist and its QR code aren't made yet |
| Show the animation's stages as a still ([03:00]) | Added in this round: the doser's own animation (tri-star dosing, from #204) wasn't on C; its three steps, 1 Tilt, 2 Rotate, 3 Tap, are now marked on the render |
| Surprise and delight; no Star Trek ([48:31]) | The sleeping chemist, the moon and "the night shift" in the pictograph; no space theme |
| Template and size ([04:40]-[04:45], [37:45]-[38:40]) | HIYER's template isn't used. Size: 54 x 36 in and 36 x 48 in until the student hears back from HIYER |
| HIYER acknowledgement ([58:30]) | Added in this round, under the affiliation line, in the wording of the student's draft |
| Authors, with pictures ([58:38]-[1:01:56]) | The student first, Philip second to last with his affiliation, Sterling last, three lab members between them (in the draft's order), headshots with names |
| The Claude sessions ([08:17], [51:29]-[57:52]) | All on PR 227's branch, with PowerPoint copies for tweaks by hand. HIYER's rubric items (a caption on every visual, a references section) are held back, as the meeting asked |
| Timeline ([49:12]-[49:37]) | To BYU print services by the last day of class, Thursday 10 December, as the student said |

Not acted on here, as asked: the tri-auger design review (1:02:52 to 1:07:08, on #229) and the single-auger
manuscript and project page.

## Rebuilding

```bash
pip install playwright python-pptx segno pillow fonttools brotli
export CHROME=/usr/bin/google-chrome

python make_chem_variants.py                       # ../panels/chem_v1..v6.html
python make_cost_focus.py                          # assets/cost/*.png, ../panels/cost_focus_a..d.html (b is on the poster)
(cd ../panels && python build_panels.py cost_focus_a.html cost_focus_b.html cost_focus_c.html cost_focus_d.html --dpi 200)
(cd ../panels && python make_panels.py)            # ../panels/p0_pictograph_c.html (and the A/B panels, unchanged)
(cd ../panels && python build_panels.py chem_v1.html chem_v2.html chem_v3.html chem_v4.html chem_v5.html chem_v6.html \
                p0_pictograph_c.html --dpi 200)
python make_poster.py                              # poster.html, poster-portrait.html
python billboard_options.py                        # billboard-options/ (optional)
python build.py && python build.py poster-portrait.html     # PDFs, PNGs, build/check-*.txt
(cd .. && python html_to_pptx.py landscape-c/poster.html && python html_to_pptx.py landscape-c/poster-portrait.html)
cp build/poster.pptx build/poster-portrait.pptx .
pip install pymupdf zxing-cpp
python build.py poster-4x3.html                    # the landscape in HIYER's 4:3 shape, 48.06 x 36 in (not committed)
python fit_hiyer.py                                # poster-hiyer.pdf, .png, .pptx: that at HIYER's size; checks the QR code
# python fit_hiyer.py --portrait                   # the portrait at HIYER's size, upright (poster-portrait-hiyer.*)
```

`build.py` takes the page size from the HTML and checks the live text (smallest 30 pt in both; nothing off the page). The
text inside the drawings is checked by `build_panels.py` when they are made (28 pt or more).

## Before printing

1. Ask Philip whether he is happy to be listed as an author and to have his question quoted.
2. The billboard is Ethan's choice of 10 Dec 2026 (`BILL` in [`make_poster.py`](make_poster.py)); the chemistry
   drawing (top left) is v3, with the others in [`chemistry-options/`](chemistry-options).
3. Board size: [`poster-hiyer.pdf`](poster-hiyer.pdf) is the landscape at the size of HIYER's template slide
   (26.7 × 20 in). If HIYER prints it at that size rather than at 150 %, the smallest type is 14–17 pt (comfortable
   from about 0.7–0.8 m) and the QR code 3.9 cm (it scans from about half a metre). The 54 × 36 in landscape and the
   36 × 48 in portrait are still here for other boards.
4. HIYER's checklist (the student's handout on PR 227) also asks for a caption on every visual, a references section
   and the source of funding. None is on the poster yet.
5. Scan the QR code from the printed size. It opens the dosing animation on YouTube, which is live now, so it no
   longer waits on a merge. The video's description links the project page's three-auger section, which goes live
   once [PR 234](https://github.com/vertical-cloud-lab/powder-doser/pull/234) (or PR 227) is merged; until then that
   link opens the top of the page, the single-auger paper's.
6. Send the poster to BYU print services by Thursday 10 December.
