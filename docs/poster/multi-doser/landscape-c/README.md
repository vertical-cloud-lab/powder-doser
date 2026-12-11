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
| [`poster-hiyer.pdf`](poster-hiyer.pdf) | **The landscape at HIYER's size, for HIYER's printer**: 26.7 × 20 in, HIYER's template slide. The landscape laid out again in the slide's 4:3 shape ([`poster-4x3.html`](poster-4x3.html), 48.06 × 36 in) and scaled by 5/9. Made by [`fit_hiyer.py`](fit_hiyer.py). The acknowledgements are the footer's last two lines, at the bottom right (since 11 Dec 2026, below) |
| [`poster-hiyer.png`](poster-hiyer.png), [`poster-hiyer.pptx`](poster-hiyer.pptx) | Its preview (2400 px wide) and its PowerPoint copy, on a slide of exactly the template's size |
| [`poster.html`](poster.html), [`poster-portrait.html`](poster-portrait.html) | The sources the others are made from (open in Chrome), both written by [`make_poster.py`](make_poster.py) |
| [`SOURCES.md`](SOURCES.md) | Where every word, number and picture comes from (what used to be fine print) |
| [`chemistry-options/`](chemistry-options) | Other ways to draw the top-left chemistry panel, and published figures to borrow ideas from |
| [`options/`](options) | **Options from 10 Dec 2026, first round** (Ethan on PR 227; made before the second round, so they show cost layout b, the old chemists, the old margins and the old, fainter card shadow): three other pictographs, four other cost layouts, and four ways to make the four panels flow (linking words, arrows, a question over each heading), each in the HIYER file; the flow options as PDFs ready to print. Made by [`make_options.py`](make_options.py) ([README](options/README.md)) |
| [`billboard-options/`](billboard-options) | The billboards said in the 2026-12-04 poster review, set side by side in the plum column (made by [`billboard_options.py`](billboard_options.py)) |

| Place | Panel |
|---|---|
| Plum column | The billboard, "Our generatively prototyped **three-auger powder dispenser** could allow **chemists to go home at night**" (since 10 Dec 2026, Ethan on PR 227: "Change the title again from 'could be an answer to chemists' prayers' to 'could allow chemists to go home at night'"; the ending is Sterling's line from the 2026-12-04 review, option 4 of [`billboard-options/`](billboard-options)), and below it the by-hand vs. doser pictograph without its fine print. Its doser row says "can continue overnight" (Ethan on PR 227, 9 Dec 2026; it said "would" before). Since 10 Dec 2026 its secondary words (the times, "gone home: no doses until 8 AM", "loads the powders", the z's) are white instead of lavender grey, for printing small (Ethan on PR 227: "make any text on the graphic that is gray and not high contrast a higher contrast color like yellow or white"); other pictographs are in [`options/`](options/README.md#the-pictograph-pictographpng). From 9 to 10 Dec the billboard ended "could be an answer to chemists' prayers" (option 2, the student's line). Until 9 Dec it was billboard B, "We designed a three-powder doser to run overnight", with "via generative prototyping" under it in place of the title that sat at the top right until 5 Dec 2026; the billboards since say "generatively prototyped" themselves, so the via line went. No status line under the billboard since 5 Dec 2026 (Sterling on PR 227: no need for "not built yet"). Since the second round on 10 Dec 2026, the pictograph's two day scenes are redrawn (Ethan on PR 227: "Keep the original graphic for the left panel but do some work on the two images of the chemist working (dosing by hand and loading the augers)"): by hand, the chemist tips a spatula of A into the flask, the grains falling into its mouth, with jars of A and B on the bench and a wall clock with a looping arrow (again every hour); with the doser, the chemist pours a jar of A into the hopper on A's auger, with the jars of B and C waiting, and the doser has a hopper on each auger, day and night. The figure is new too: in profile, with safety glasses, a smile on the face rather than on the chin, outlined sleeves and blue gloves (`cartoon.chemist_dosing`, `cartoon.chemist_pouring`; before and after: [`previews/chemists-before-after.png`](previews/chemists-before-after.png)). From 10 to 11 Dec 2026 the landscapes also had the acknowledgements at the foot of the plum column, in white; since 11 Dec they are in the footer (below), and the billboard and pictograph sit centred in the column's height |
| Top left | The chemistry: when polymer chains grow dose by dose, the dosing schedule sets the polymer (same powders, three schedules, three chains). On 10 Dec 2026 only, a link to the cost panel sat under the drawing ("These doses are powders, so to automate them, / a lab needs a **powder doser**", with a plum arrow to the Quantos; [`previews/top-panels-link.png`](previews/top-panels-link.png)); it went on 11 Dec 2026 (Ethan on PR 227: "Remove the sentence below the first panel and the arrow to the second one. Better without it."), so the top card is 1.58 in shorter. `BRIDGE` in [`make_poster.py`](make_poster.py) puts it back |
| Top right | The cost comparison: the first poster's heading word for word, and one market comparison from its figure (Ethan on PR 227, 10 Dec 2026). Since the second round that day, layout a ("For the cost comparison, go with option a and add the note about rotation only for the autotrickler"): the Mettler Toledo Quantos ($75k), then the Autotrickler v4 photo beside its jammed tube, with "$500 + $1500 (scale)" under the two, and the first figure's "Rotation-only" on a dark band across the foot of the Autotrickler photo, with a turning arrow, set like the photo's own "Autotrickler v4" band. All three pictures are cut unchanged from the first poster's figure ([`make_cost_focus.py`](make_cost_focus.py)). For a day before that, layout b (the Quantos and the jammed tube alone); until then the whole figure, word for word, as Sterling asked on 5 Dec 2026. The whole figure and layouts b, c and d are in [`options/`](options/README.md#the-cost-figure-costpng) |
| Bottom left | Generative prototyping as a chain: three real prompts from the #204 thread, each with what the agent sent back. Heading since 11 Dec 2026: "We prototyped a powder dispensing solution / **with an AI agent: each prompt became CAD** / and each result set up the next prompt" (Ethan on PR 227: "Change the sentence above the third panel to say 'prototyped a dispensing solution' rather than 'prototyped the doser'", then "change the third panel sentence to 'powder dispensing solution' instead of just 'dispensing solution'"; the old first line with the new words is too long at 48 pt for the column, so "with an AI agent:" starts the bold line and "in plain words" went. The first line is 13.1 in, inside its 13.4 in box on the HIYER layout). For a few hours that day: "We prototyped a dispensing solution / …". Before: "We prototyped the doser with an AI agent: / **each prompt in plain words became CAD** / …" ([`previews/thanks-heading-before-after.png`](previews/thanks-heading-before-after.png)). The orange arrows from each result to the next prompt are redrawn since 11 Dec 2026 (Ethan on PR 227: "Fix the arrows between prompts in panel three such that the little arrow v doesn't intersect the horizontal arrow line (do something to make it cleaner looking without changing spacing a lot)"): each leaves its picture's left side level with the caption and turns down at one rounded corner onto the next prompt, with a v the size of the black arrows'. Before, it ran down from the picture's foot and along the gap between the rows, and its v crossed the line. Nothing else moved ([`previews/chain-arrows-before-after.png`](previews/chain-arrows-before-after.png)) |
| Bottom right | The three-auger design over one beaker and one balance, with the dosing animation's three steps marked on it (1 Tilt, 2 Rotate, 3 Tap) and its price set like the first poster's ("$860 + $1500 (scale)") |
| Footer | QR code for #204's dosing animation on the lab's YouTube channel ([`youtu.be/1LzWxOoK2m8`](https://youtu.be/1LzWxOoK2m8), 35 s, since 10 Dec 2026, Ethan on PR 227; from 9 Dec it opened the project page's three-auger section, and before that the single-auger paper's page), labelled "Scan to watch it dose. More:" over the project page's address; the six authors' headshots with names, numbered affiliations (¹ BYU Mechanical Engineering, ² University of Utah Chemistry; Philip had an asterisk until 10 Dec 2026), the VCL and BYU logos, and the HIYER acknowledgement. At its full size: headshots 2.0 in on the HIYER layout (2.15 in on the full-size posters), names 32 pt, affiliations 30 pt, the QR code 2.75 in (Ethan on PR 227, 10 Dec 2026, 23:40 UTC: "Don't make the footer smaller, just make the other things bigger"; for a few minutes that day it was compact: headshots 1.55 in, names and affiliations 29 pt, QR code 2.5 in). The acknowledgements are the footer's last two lines at 30 pt, centred under the affiliations, on every layout since 11 Dec 2026 (Ethan on PR 227, after comparing the two HIYER versions: "Leave acknowledgements at the the bottom on the right. I like that better."): the HIYER program, then "We thank Taylor Sparks (University of Utah, Materials Science and Engineering) for his support and collaboration." (Ethan's wording, 11 Dec 2026; "Add Taylor Sparks to the acknowledgements (not authors)", 10 Dec; his department earlier on 11 Dec, as "(Materials Science and Engineering, University of Utah)"). From 10 to 11 Dec they sat out of the footer, at the foot of the plum column on the landscapes and of the plum band on the portrait; `ack_footer=False` on each layout in [`make_poster.py`](make_poster.py) puts them back there. The comparison Ethan chose from: [`previews/ack-plum-vs-footer.png`](previews/ack-plum-vs-footer.png), close up [`previews/ack-plum-vs-footer-closeup.png`](previews/ack-plum-vs-footer-closeup.png) |

The portrait has the same panels, set out like the first poster's portrait version: a plum band across the top (the
billboard, with the pictograph beside it at full size), the wide card (chemistry | cost), the prompt chain and the
hardware side by side, and the footer. Without the title row, the pictograph is back to full size (its smallest words
32 pt; it was set at 91 % to keep the band's height while the title row was there).

**The cards' shadow** (since 11 Dec 2026; Ethan on PR 227: "make the panels pop with the shading like the current
doser-poster"). The three white cards that hold the four panels have the first poster's shadow, in its size and
direction (0.79 in blur, 0.125 in down and to the right), at 25 % black instead of its 10 % (`CARD_SHADOW` in
[`make_poster.py`](make_poster.py)). At 10 % it barely showed in the HIYER file, where it is drawn at 5/9 with
everything else, and the PowerPoint copies had a thin light grey outline in its place. They now have the same shadow as
a PowerPoint shadow ([`../html_to_pptx.py`](../html_to_pptx.py)). Nothing moved: every pixel that changed got darker,
by at most 22 of 255 levels. Before and after at HIYER's size:
[`previews/card-shadow-before-after.png`](previews/card-shadow-before-after.png).

**At HIYER's size** ([`poster-hiyer.pdf`](poster-hiyer.pdf), 26.7 × 20 in, the template's slide). Ethan asked for the
portrait at HIYER's size on 9 Dec 2026, then wrote "Meant landscape. Fix that." The landscape is 3:2 and the slide 4:3,
so [`make_poster.py`](make_poster.py) lays the landscape out again in the slide's shape at 9/5 of its size, 48.06 × 36 in
([`poster-4x3.html`](poster-4x3.html)), and [`fit_hiyer.py`](fit_hiyer.py) shrinks that by 5/9 onto the slide, as it did
the portrait. Same panels and words in the same places; the 6 in it is narrower than the 54 × 36 in landscape come
from the plum column, 18 in instead of 20.4 in: the billboard at 110 pt instead of 125 pt (still five lines), the
pictograph at 92 % (its words 29 pt instead of 32 pt).

**Bigger panels** (since 10 Dec 2026; Ethan on PR 227: "see what can be done to maximize the size of things on the 4
panel area so that it is more readable (more concerned about the 4 panels than the authors and such below)"). On the
48.06 × 36 in layout behind the HIYER file:
- the cards start 0.75 in from the top (1.8 in before), 0.9 in after the plum column (1.6 in) and end 0.75 in from the right edge (1.6 in), so they are 28.4 in wide instead of 26.9 in;
- the top card's chemistry and cost drawings are at 99 % (93 % before); since 11 Dec 2026 the card is 11.15 in tall, without the link between them (12.6 in with it, on 10 Dec);
- the rows are 0.75 in apart (1.25 in), the footer starts 0.5 in under the lower cards (1.25 in) and ends 0.5 in above the page's foot (1.1 in); the acknowledgements moved to the foot of the plum column, and since 11 Dec 2026 are back in the footer, as its last two lines;
- the footer keeps its full size: headshots 2.0 in, names 32 pt, affiliations 30 pt, the QR code 2.75 in, the logos 5.2 in wide. Ethan, 23:40 UTC: "Don't make the footer smaller, just make the other things bigger". For a few minutes it was compact (headshots 1.55 in, names and affiliations 29 pt, QR code 2.5 in, logos 4.6 in): [`298bfc3`](https://github.com/vertical-cloud-lab/powder-doser/commit/298bfc3) to [`0170816`](https://github.com/vertical-cloud-lab/powder-doser/commit/0170816);
- so the lower cards were 14.2 in tall instead of 12.3 in on 10 Dec 2026, and are 14.7 in since the link went and the acknowledgements came back to the footer on 11 Dec (15.8 in for a few hours with them in the plum column): the prompts are 36 pt (32 pt before) with 32 pt captions (30 pt) and the price 48 pt (44 pt); the agent's pictures were 4.2 in tall (3.6 in before), and two of them are 4.4 in now (the clearance picture, limited by its width, 4.1 in); the top drawings are 13.3 in wide (12.5 in);
- the render is cut at the empty white strips either side of it ([`assets/tristar_balance_crop.jpg`](assets/tristar_balance_crop.jpg), made by `write_render_crop()`), and its labels' column is only as wide as its widest label, so the render was 10.6 in tall (8.8 in) and its labels and step names are 40 pt (36 pt). The labels sit flush right in the card. Since 11 Dec 2026 the chain card is 13.0 in wide instead of 13.4 in (the render is limited by its card's width, the taller rows by then had room), so the render is 11.1 in tall in both versions.

The 54 × 36 in landscape got the same treatment (cards from 21.4 to 53.1 in, top drawings at 111 %, the full footer
with 2.15 in headshots, the cut render with 40 pt labels). The portrait got the link between the top panels, the full
footer and the cut render (its labels stay 36 pt: its render is smaller, and at 40 pt "Rotate" would crowd auger A's
turning arrow). Both have the acknowledgements in the footer since 11 Dec 2026, like the HIYER file, which takes 1.06 in
from their lower cards: the render is 11.8 in tall on the 54 × 36 in landscape (12.75 in with them in the plum column)
and 9.2 in on the portrait (10.3 in, when they sat at the foot of its plum band). Before and after at
HIYER's size: [`previews/full-footer-before-after.png`](previews/full-footer-before-after.png) (23:09, the compact
footer at 23:45, and now) and [`previews/bigger-panels-before-after.png`](previews/bigger-panels-before-after.png)
(23:09 and 23:45 only).

HIYER's template notes and handout put its print at 150 % of the slide (40 × 30 in):

| | 48.06 × 36 in (poster-4x3.html) | HIYER file, 26.7 × 20 in | Printed at 150 %, 40 × 30 in |
|---|---|---|---|
| Billboard | 110 pt | 61 pt | 92 pt |
| Headings, price | 48 pt | 27 pt | 40 pt |
| Labels on the render (and on 10 Dec 2026 the link between the top panels) | 40 pt | 22 pt | 33 pt |
| Prompts | 36 pt | 20 pt | 30 pt |
| Captions, names | 32 pt | 18 pt | 27 pt |
| Smallest live text (QR label, affiliations, acknowledgements) | 30 pt | 17 pt | 25 pt |
| Smallest type in the drawings (the pictograph at 92 %) | 26 pt | 14 pt | 22 pt |
| QR code | 7.0 cm | 3.9 cm | 5.8 cm |

Until 10 Dec 2026 the prompts were 32 pt and the labels on the render 36 pt. While the footer was compact (a few
minutes that day) the names and affiliations were 29 pt (16 pt in the HIYER file) and the QR code 6.4 cm (3.5 cm).

The PowerPoint copy, rendered in LibreOffice, beside the PDF: [`previews/hiyer-pdf-vs-pptx.jpg`](previews/hiyer-pdf-vs-pptx.jpg). The QR code
decodes from both, and the cards have the same shadow in both (since 11 Dec 2026, above). The portrait at HIYER's size (20 × 26.7 in, upright) is no longer in the folder; `python fit_hiyer.py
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
| Generative prototyping, not generative CAD ([19:20]-[19:59]) | The billboard says "generatively prototyped" (since 9 Dec 2026; from 5 to 9 Dec it ended "via generative prototyping", in place of the title, which led with it); the chain heading says "We prototyped a powder dispensing solution with an AI agent" (since 11 Dec 2026; "We prototyped the doser…" before). The three outputs shown are CAD |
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
# the plum-column acknowledgements instead (as on 10-11 Dec 2026): in make_poster.py's main(), write a page from
# poster_landscape_43(ack_footer=False) (its overlays are named *_43p), build it and fit it with --src <its stem> --out <name>
# python fit_hiyer.py --portrait                   # the portrait at HIYER's size, upright (poster-portrait-hiyer.*)
```

`build.py` takes the page size from the HTML and checks the live text (smallest 30 pt in all three: the QR label,
affiliations and acknowledgements; nothing off the page). The
text inside the drawings is checked by `build_panels.py` when they are made (28 pt or more).

## Before printing

1. Ask Philip whether he is happy to be listed as an author and to have his question quoted, and Taylor Sparks
   whether the thanks is worded as he'd like ("We thank Taylor Sparks (University of Utah, Materials Science and
   Engineering) for his support and collaboration.": `THANKS` in [`make_poster.py`](make_poster.py)).
2. Acknowledgements: settled on 11 Dec 2026. Ethan picked the footer, so [`poster-hiyer.pdf`](poster-hiyer.pdf) has them
   there, and the plum-column copy is gone.
3. The billboard is Ethan's choice of 10 Dec 2026 (`BILL` in [`make_poster.py`](make_poster.py)); the chemistry
   drawing (top left) is v3, with the others in [`chemistry-options/`](chemistry-options).
4. Board size: [`poster-hiyer.pdf`](poster-hiyer.pdf) is the landscape at the size of HIYER's template slide
   (26.7 × 20 in). If HIYER prints it at that size rather than at 150 %, the smallest type is 14–16 pt (comfortable
   from about 0.7 m) and the QR code 3.5 cm (it scans from about 40 cm). The 54 × 36 in landscape and the
   36 × 48 in portrait are still here for other boards.
5. HIYER's checklist (the student's handout on PR 227) also asks for a caption on every visual, a references section
   and the source of funding. None is on the poster yet.
6. Scan the QR code from the printed size. It opens the dosing animation on YouTube, which is live now, so it no
   longer waits on a merge. The video's description links the project page's three-auger section, which goes live
   once [PR 234](https://github.com/vertical-cloud-lab/powder-doser/pull/234) (or PR 227) is merged; until then that
   link opens the top of the page, the single-auger paper's.
7. Send the poster to BYU print services by Thursday 10 December.
