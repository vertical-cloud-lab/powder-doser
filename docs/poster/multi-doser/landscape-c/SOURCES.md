# Where everything on poster C comes from

Kept here so the poster itself carries no issue numbers, dates or source lines.

## Layout and look

- **Geometry**: the lab's first powder-doser poster, landscape (`powder-doser-betterposter.pptx`, slide 1,
  54 × 36 in; digital copy in [`../original/`](../original)). Plum column 0–20.37 in; white card across the top row at
  (22.75, 4.66) in, 28.72 × 10.88 in, with a heading in each half; bottom-left card (22.75, 19.14), 13.29 × 10.53 in;
  bottom-right card at x = 38.51 in; headings 48 pt in its three-line style (plain / bold / grey `#808080`); card shadow
  `0.088in 0.088in 0.79in rgba(0,0,0,0.10)`; footer with a QR code at the left, headshots with names, logos at the right.
  Poster C has no title row above the cards (since 5 Dec 2026, below), so they start higher and are taller: the top card
  at (22.75, 2.0) in, 11.6 in tall; the lower headings at 14.95 in and the lower cards at 17.79 in, 11.46 in tall; the
  footer where it was (30.6 in). Same widths and x positions as the first poster.
- **Card shadow**: the first poster's own, in its size and direction (in its PowerPoint file, `original/poster.pptx`,
  each white card has an outer shadow of blur 723,900 EMU = 0.79 in, 114,300 EMU = 0.125 in away at 45°, black at
  10 %), but at **25 % black** since 11 Dec 2026 (Ethan on PR 227: "make the panels pop with the shading like the
  current doser-poster"): `CARD_SHADOW` in `make_poster.py`, `0.0884in 0.0884in 0.7917in rgba(0,0,0,0.25)`. Until then
  poster C had the first poster's 10 %, which in the HIYER file (drawn at 5/9 with everything else) barely showed
  (about 5 % grey at a card's edge; now about 14 %), and its PowerPoint copies had a thin light grey outline in place of
  the shadow. `../html_to_pptx.py` now writes the shadow into them as a PowerPoint outer shadow (in the HIYER copy,
  blur 0.44 in and 0.07 in away, 5/9 of the full-size posters'). Before and after:
  [`previews/card-shadow-before-after.png`](previews/card-shadow-before-after.png).
- **Portrait geometry**: the first poster's portrait version (`powder-doser-poster.pptx`, 36 × 46 in, public at
  [`docs/static/powder-doser-poster.pdf`](../../../static/powder-doser-poster.pdf)): a band across the top with the
  billboard, a title row, one wide card from 1.84 in with a heading in each half, two cards below, the footer with QR code,
  headshots and logo. Poster C's portrait is 36 × 48 in: its band also carries the pictograph (17.76 × 15.42 in, full
  size), as the landscape carries it in the plum column. The first poster's title row (in both versions) held "Spatial
  reasoning: the final AI frontier" and a starship. Poster C put its formal title there ("Generative prototyping of a
  three-feed powder doser for self-driving chemistry labs") until 5 Dec 2026, when Sterling asked on PR 227: "what's
  with the title at the top right? Can't that just be removed, and then you add something like 'via generative
  prototyping' into the left sidebar?" Both versions now have no title row; the billboard is the title.
- **Logos**: Vertical Cloud Laboratory and BYU, from the closing slide ("Everything from the talk") of Sterling's
  MRS 2026 deck (`mrs-2026.pptx`, slide 179), as `assets/vcl_logo.png` and `assets/byu_logo.png`.
- **Headshots**: each author's GitHub profile photo (ethanw-24, swcharles, williamulbz, brandonmunk, plampkin,
  sgbaird), 460 px, cropped square. Sam's, Will's and Sterling's are the ones on the first poster.
- **Font**: PosterSans (Lato) throughout, as in the other multi-doser drafts.

## Authors

Ethan Webster, Sam Charles, William Mulberry, Brandon Munk, Sterling Baird: Ethan's HIYER draft
(`../../three-auger/three-auger-poster-draft1.pptx`). Philip Lampkin added second to last, as Sterling asked on
PR 227 (4 Dec 2026). His affiliation: postdoctoral research associate in the Lessard group, Department of Chemistry,
University of Utah ([group page](https://www.chemistry.utah.edu/lessard-research-group/the-people/); his GitHub
profile also says University of Utah). **Ask Philip before printing** whether he is happy to be an author and to be quoted.
Affiliations are numbered, as in a paper's byline: ¹ after the five BYU authors, ² after Philip, and
"¹Mechanical Engineering, Brigham Young University · ²Chemistry, University of Utah" under the names (`AUTHORS` and
`AFFILS` in `make_poster.py`), since 10 Dec 2026. Before that only Philip had a mark, an asterisk, which on an author's
name usually means the corresponding author (Ethan asked on PR 227, 10 Dec 2026, whether it was the standard way). The
short "Chemistry, University of Utah" matches the BYU entry; with "Department of" in both, the line is 21 in long at
30 pt and runs into the BYU logo on the 4:3 layout.

## Top left: the chemistry

- What Philip asked for (powder-doser #117, 20 Oct 2026): "Monomers could be dosed sequentially (i.e., dose once,
  then wait an hour, then dose the other) to get discrete blocks of monomer A and then B. Alternatively, monomers could
  be dosed simultaneously to get a "mixed" block where both A and B are present." and "The goals is to allow the doser
  to dose repeatedly over several hours, yielding long block copolymers with specific sequences." His glovebox trial
  (#117, 24 Jul 2026) used a solid norbornene monomer.
- The heading's first line, "When polymer chains grow dose by dose," is the plain-words form of the earlier
  "In a living polymerization," (the poster review of 2026-12-04: an audience of mostly mechanical engineers, little
  jargon). It keeps the condition the drawing needs, and matches Philip's "there should be a waiting period between doses
  to allow the monomers in the reaction to polymerize prior to adding a new monomer" (#117, 20 Oct 2026).
- The drawing (`../panels/chem_v3.html`, made by `make_chem_variants.py`) is an illustration, not data: same powders
  (A, B, C), three schedules, three chains. Bead counts are schematic. It assumes a living polymerization, where the
  chain ends stay active between doses, which is the case Philip describes.
- The other options for this panel, and published figures for inspiration, are in [`chemistry-options/`](chemistry-options).

## Top right: the cost comparison (from the first poster)

Heading and figure as on the portrait version of the first poster (`powder-doser-poster.pptx`, public at
[`docs/static/powder-doser-poster.pdf`](../../../static/powder-doser-poster.pdf)): "As scientists build autonomous labs,
**powder dispensing is a major bottleneck** even with large research budgets". The figure is
[`../figures/bottleneck_panel.png`](../figures/bottleneck_panel.png), that slide's bottleneck figure rendered at 200 dpi
(Mettler Toledo Quantos $75k, MTI $100k, CHRONECT XPR $300k, Autotrickler v4 $500 + $1500 scale; the vendor
pictures and prices are the first poster's).

Since 10 Dec 2026 the figure is cut down to one market comparison (Ethan on PR 227: "This will be printed very small,
so also adjust the cost comparison figure to focus on only a few of the most relevant pictures in it so that they can be
bigger (maybe only one market comparison)"). Since the second round that day it is layout a of
[`make_cost_focus.py`](make_cost_focus.py) (Ethan on PR 227: "For the cost comparison, go with option a and add the
note about rotation only for the autotrickler"): three pictures cut unchanged from `../figures/bottleneck_panel.png`
([`assets/cost/`](assets/cost)): the Quantos with the figure's own "$75k" and the Mettler Toledo logo, the Autotrickler
v4 photo with its own "Autotrickler v4" band, and its jammed tube with its own "Jamming (fine powders)". Set again: the
figure's "$500 + $1500 (scale)" under the two photos, and the figure's "Rotation-only" (its label on the auger picture
next to the Autotrickler, left out to keep the photos big) on a dark band across the foot of the Autotrickler photo,
white, 31 pt, after a turning arrow, like the photo's own top band. For a day before that the poster had layout b (the
Quantos and the jammed tube alone). The heading is unchanged. The other layouts, and the whole figure, are in
[`options/`](options/README.md#the-cost-figure-costpng).

**The link from the chemistry** (10 Dec 2026 only; removed on 11 Dec 2026, Ethan on PR 227: "Remove the sentence below
the first panel and the arrow to the second one. Better without it."). It had been added that day ("try something to
connect the two top panels that demonstrates how we arrived at powder dosers as a solution for the chemistry
problem"): under the chemistry drawing, in
plum, 40 pt, "These doses are powders, so to automate them, / a lab needs a **powder doser**", and a plum arrow from it,
along under the drawings and up to the Quantos, the commercial powder doser the cost figure starts with. The reasoning is
the project's: Philip's monomers are solids dosed by mass (0.25 to 5 g a dose, #117; his glovebox trial used a solid
norbornene monomer), so doing his schedule without a person means dispensing powder on a timer. `BRIDGE` in
`make_poster.py` (None since 11 Dec 2026; the old tuple, in the comment beside it, puts it back).

## Bottom left: the prompts and what came back (issue #204)

Heading: "We prototyped a powder dispensing solution / **with an AI agent: each prompt became CAD** / and each result
set up the next prompt", since 11 Dec 2026 (Ethan on PR 227: "Change the sentence above the third panel to say
'prototyped a dispensing solution' rather than 'prototyped the doser'", then "change the third panel sentence to
'powder dispensing solution' instead of just 'dispensing solution'"). "We prototyped a dispensing solution with an AI
agent:" is 15.8 in long at 48 pt, wider than the chain's column (14.0 in on the HIYER layout), so "with an AI agent:"
starts the bold line and "in plain words" went; "We prototyped a powder dispensing solution" is 13.1 in. Before: "We
prototyped the doser with an AI agent: / **each prompt in plain words became CAD** / and each result set up the next
prompt".

| Prompt | Who, when | What came back | Picture |
|---|---|---|---|
| "…combine 2-3 of the existing dispensing setups on a single base…" (full: "…such that the augers can dispense into a beaker at the same time (or at least to have the 2-3 different powders capable of dispensing without someone having to switch the augers)") | Ethan, 7 Nov 2026, 22:19 UTC | Concepts including the B2 tri-star; the run took 44 min 46 s | `assets/out1_concept.jpg` (= `../panels/assets/i204_b2_concept_crop.jpg`) |
| "what clearance under the doser would be possible?" (continues: "Is this clearance set by the hinge towers shown in the image, or could it be adjusted by perching the device on a stand?") | Philip, 10 Nov 2026, 02:05 UTC | Side sections of the tri-star on a stand over a 250 mL beaker | `assets/out2_clearance.jpg`, cropped from `../animations/assets/i204_b2_clearance.jpg` (middle panel) |
| "…create one of the tripod stand adjustable units … in Onshape" (full: "Using those, create one of the tripod stand adjustable units with the actuator mount for the lever+lean option through REST API in Onshape.") | Ethan, 24 Nov 2026, 00:34 UTC | Leg units over the A&D HR-250AZ balance, built in Onshape; the run took 48 min 48 s | `assets/out3_legs.jpg`, cropped from `../animations/assets/i204_leg_unit_station.jpg` |

"45 min later" is the first run's 44 min 46 s. The agent is Claude (Claude Code GitHub Action).

Arrows: black from each prompt to what came back, orange (Claude's colour, like the pictures' frames) from each result
to the next prompt. Since 11 Dec 2026 (Ethan on PR 227: "Fix the arrows between prompts in panel three such that the
little arrow v doesn't intersect the horizontal arrow line (do something to make it cleaner looking without changing
spacing a lot)") each orange arrow leaves its picture's left side level with the caption, runs left under the prompt it
answers, turns down at one rounded corner and ends on the next prompt with a v the size of the black arrows' v
(`chain_link()` in `make_poster.py`). Before, it ran down from the picture's foot, left along the 0.35 in gap between
the rows and down again; that last leg was 0.12 in, shorter than its 0.18 in v, so the v's arms crossed the line.
Nothing else on the card moved. Before and after at HIYER's size:
[`previews/chain-arrows-before-after.png`](previews/chain-arrows-before-after.png).

## Bottom right: the hardware

Render: `../panels/assets/tristar_balance_clean.jpg`, the #204 poster render (`three-auger/figures/tristar_labeled_balance.png`,
1 Dec 2026) with its callouts painted out (`../panels/clean_render.py`). A/B/C badge positions from `../panels/p3_design.html`.
On the posters since 10 Dec 2026 it is [`assets/tristar_balance_crop.jpg`](assets/tristar_balance_crop.jpg): that render
with 77 px cut from its left and 83 px from its right, white beyond the floor and the legs (`write_render_crop()` in
`make_poster.py`), so it prints bigger in the same card (Ethan on PR 227: "just make the other things bigger").
Price: $860 of parts (`../../three-auger/figures/cost.json`, priced 1 Dec 2026) and the same $1,500 balance as the first
poster, set the way the first poster set "$200 + $1500 (scale)".

Dosing steps (added after the poster review of 2026-12-04, [03:00]: readers of the printed poster won't see the
animation, so show its steps): the step names and order are the ones the #204 dosing animation shows
(`docs/static/videos/tristar_dosing.mp4`, "1 Tilt", "2 Rotate", "3 Tap"; its caption: "1 Tilt: the P16's rod runs out and
the module tilts to 40°. 2 Rotate: the stepper turns the auger and the powder runs out of the tube. 3 Tap: the solenoid
strikes the tube to shake the last grains loose."). They are drawn on the render the way the first poster labelled its
doser (Rotation, Tapping, Tilt). Tilt is drawn on C, whose tube end and actuator are in view; Rotate and Tap on A, whose
gear and red solenoid are in view. Positions are in `dosing_steps()` in `make_poster.py`.

## Plum column

Billboard, since 10 Dec 2026: "Our generatively prototyped **three-auger powder dispenser** could allow **chemists to
go home at night**". Ethan on PR 227 (10 Dec 2026): "Change the title again from 'could be an answer to chemists'
prayers' to 'could allow chemists to go home at night'". The ending is Sterling's line, written on PR 227 during the
2026-12-04 poster review (21:54 UTC): "Our generatively prototyped multi-doser for powders allows chemists to go home at
night" (option 4 of [`billboard-options/`](billboard-options/README.md) has it as "could let chemists go home at night");
the start is option 2's. 125 pt on five lines in the landscape, 110 pt on five in the 4:3 layout behind the HIYER file,
104 pt on six in the portrait's band. No-break spaces keep "could allow chemists" and "to go home at night" whole, so
every layout breaks between them; without them the landscape broke "could / allow" and "go / home". "three-auger" is
kept whole too.
From 9 to 10 Dec 2026: "…could be **an answer to chemists' prayers**", option 2, the student's words in the poster
review ([32:01]), with Sterling's "I like that kind of thing" ([32:30]) and "the answer to a chemist's prayer"
([46:32]); Ethan on PR 227 (9 Dec 2026): "change the title to the 'answer to chemist's prayers' option from earlier on
the big panel (the one presented with the 4 choices)", then (10 Dec 2026) "'an answer to chemists' prayers' rather than
'the answer the chemists' prayers'".
Before 9 Dec 2026: billboard B ("We designed a three-powder doser to run overnight"), from `../poster-landscape-panels-b.html`,
with "via generative prototyping" under it (Sterling, PR 227, 5 Dec 2026, in place of the title). Options 2 and 4
say "generatively prototyped" themselves, so the via line went with billboard B (`VIA = None` in `make_poster.py` puts it back
as a string). Billboard B's status line ("Design only · not yet built or tested") was dropped on 5 Dec 2026: "no need
for 'not built yet'" (Sterling, PR 227).
The pictograph is `../panels/p0_pictograph_c.html`, made by `../panels/make_panels.py` (`p0_pictograph(..., roomy=True)`):
`p0_pictograph_b.html`'s strips with "For example," in place of its "Example schedule, not test data:" lead-in, without
its grey source line, and with more room between its rows ("Vertical spacing a bit cramped for the bottom left-most
sidebar figure", same comment). The one-hour wait is Philip's (#117).
Its two day scenes were redrawn on 10 Dec 2026 (Ethan on PR 227: "Keep the original graphic for the left panel but do
some work on the two images of the chemist working (dosing by hand and loading the augers)"): `scenes="c"` in
`p0_pictograph`, with the figures `chemist_dosing` and `chemist_pouring` and the props `jar` and `wall_clock` in
`../panels/cartoon.py`, all drawn for the poster. The doser icon has a hopper on each auger there (`icon_tristar(...,
hoppers=True)`). Posters A and B keep the first drawings.

## Footer

QR code, since 10 Dec 2026: `https://youtu.be/1LzWxOoK2m8` (version 3, error correction Q, 29 modules), black on
white, made by `write_qr()` in `make_poster.py` (`assets/qr_dosing_video.svg`, with a PNG twin for PowerPoint). It opens
#204's dosing animation on the lab's YouTube channel, "Three-auger powder dispenser: how it doses (CAD animation, BYU
Vertical Cloud Lab)", 35 s, uploaded public (subscribers not notified) on 10 Dec 2026 from
`docs/static/videos/tristar_dosing.mp4`, byte for byte. Ethan on PR 227 (10 Dec 2026): "push the dosing animation from
#204 to the lab YouTube page and make the QR code on the poster link to it." The video's description explains the three
steps and links the project page's three-auger section (`#three-auger`) and the repository; the upload token can't edit
it afterwards, so keep that section's id. The label beside the code says what the scan gives, then the project page's
address for the rest: "Scan to watch it dose. More: vertical-cloud-lab.github.io/powder-doser".
From 9 to 10 Dec the code opened the project page's three-auger section
(`https://vertical-cloud-lab.github.io/powder-doser/#three-auger`, version 4, 33 modules), labelled "Watch it dose, get
the CAD:" (Ethan on PR 227, 9 Dec 2026: "the QR links to the current doser paper. Need to link to things for the
three-auger model."); that section is live only once it is on `main`
([PR 234](https://github.com/vertical-cloud-lab/powder-doser/pull/234) or PR 227). Before 9 Dec it opened the top of the
page, the single-auger paper's.

Full size: headshots 2.0 in on the HIYER layout (2.15 in on the full-size posters), names 32 pt, affiliations 30 pt, a
2.75 in QR code and the logos as before. Ethan on PR 227 (10 Dec 2026, 23:40 UTC): "Don't make the footer smaller, just
make the other things bigger." For a few minutes before that it was compact (smaller headshots, names and affiliations at
29 pt, a 2.5 in QR code), after "see what can be done to maximize the size of things on the 4 panel area so that it is
more readable (more concerned about the 4 panels than the authors and such below)". From 10 to 11 Dec 2026 the
acknowledgements stayed out of the footer, in white at 30 pt: at the foot of the plum column on the landscapes, and at
the foot of the plum band, under the billboard, on the portrait. HIYER's checklist asks for them at the bottom right.

On 11 Dec 2026 the HIYER file came in two versions, the second with the acknowledgements in the footer (Ethan on PR
227: "Try a version with the acknowledgements in the footer as well (you can make other things just a little smaller
again if needed). Let me compare them both."): the footer's last two lines, 30 pt, centred under the affiliations as
the HIYER line was until 10 Dec 2026, with the plum column holding the billboard and pictograph alone. The footer keeps
its full size and is 1.06 in taller; with the bridge gone (above) nothing else had to get smaller. Side by side:
[`previews/ack-plum-vs-footer.png`](previews/ack-plum-vs-footer.png). Ethan chose it the same day: "Leave
acknowledgements at the the bottom on the right. I like that better." So every layout has them in the footer since
then (`ack_footer` in `make_poster.py`; False puts them back in the plum column or band), and `poster-hiyer.*` is that
version; the plum-column copy is gone.

Taylor Sparks, in the acknowledgements since 10 Dec 2026: Ethan on PR 227, "Add Taylor Sparks to the acknowledgements
(not authors)". With his department since 11 Dec 2026 ("Taylor Sparks works in materials science and engineering at the
University of Utah. Include his department."), first set like the authors' affiliations: "We thank Taylor Sparks
(Materials Science and Engineering, University of Utah)." Since later that day, in Ethan's words ('Change the one for
Taylor Sparks to say something like, " We thank Taylor Sparks (University of Utah, Materials Science and Engineering)
for his support and collaboration."'): "We thank Taylor Sparks (University of Utah, Materials Science and Engineering)
for his support and collaboration." The university comes first here, the department first in the authors'
affiliations; `THANKS` in `make_poster.py` holds the wording.

HIYER acknowledgement: the poster review of 2026-12-04 ([58:30], "it wants us to acknowledge the HIYER program") and
HIYER's checklist in the student's handout on PR 227 ("Acknowledgements (bottom right)"). Wording from the student's
HIYER draft (`../../three-auger/three-auger-poster-draft1.pptx`), with its second "within" made a comma. HIYER's checklist
also asks for the source of funding, which isn't named yet.

## HIYER's size

`poster-hiyer.pdf` (and `.png`, `.pptx`), made by [`fit_hiyer.py`](fit_hiyer.py) from `poster-4x3.html`: Ethan on PR
227 (9 Dec 2026), "Take the most recent portrait edition and scale it down to the dimensions specified by HIYER", then,
after the portrait was made, "Meant landscape. Fix that." HIYER's only size is its template's slide, 26.7 x 20 in
(24,414,163 x 18,288,000 EMU in `../../three-auger/three-auger-poster-draft1.pptx`), which "is sized for how it will be
printed" (the student, [04:35]). The landscape poster is 3:2, the slide 4:3, so `poster-4x3.html` is the landscape laid
out again at 48.06 x 36 in (9/5 of the slide), which shrinks by 5/9 with nothing moved. The template's notes say its
"Columns are 13.33" wide", and HIYER's handout asks for about 32 pt text and a 72 pt title "at the intended printing
scale" where the template asks for 21 pt and 48 pt: both put the print at 150 % of the slide (40 x 30 in).
`build/check-poster-hiyer.txt` lists what each type size becomes at both. The portrait at HIYER's size
(`poster-portrait-hiyer.*`, 20 x 26.7 in, made first that day) was removed for this; `fit_hiyer.py --portrait` makes it.

The pictograph's doser row: "can continue overnight", Ethan on PR 227 (9 Dec 2026): "Fix the animated figure in the
panel to say 'can continue overnight' rather than 'would continue overnight'". Set in `../panels/make_panels.py`
(`doser_tally`, poster C's pictograph only; posters A and B keep "would").

## Billboard options

[`billboard-options/README.md`](billboard-options/README.md): the four wordings, who said each, and where.
