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

## Top right: the cost comparison (word for word from the first poster)

Heading and figure as on the portrait version of the first poster (`powder-doser-poster.pptx`, public at
[`docs/static/powder-doser-poster.pdf`](../../../static/powder-doser-poster.pdf)): "As scientists build autonomous labs,
**powder dispensing is a major bottleneck** even with large research budgets". The figure is
[`../figures/bottleneck_panel.png`](../figures/bottleneck_panel.png), that slide's bottleneck figure rendered at 200 dpi
(Mettler Toledo Quantos $75k, MTI $100k, CHRONECT XPR $300k, Autotrickler v4 $500 + $1500 scale; the vendor
pictures and prices are the first poster's).

## Bottom left: the prompts and what came back (issue #204)

| Prompt | Who, when | What came back | Picture |
|---|---|---|---|
| "…combine 2-3 of the existing dispensing setups on a single base…" (full: "…such that the augers can dispense into a beaker at the same time (or at least to have the 2-3 different powders capable of dispensing without someone having to switch the augers)") | Ethan, 7 Nov 2026, 22:19 UTC | Concepts including the B2 tri-star; the run took 44 min 46 s | `assets/out1_concept.jpg` (= `../panels/assets/i204_b2_concept_crop.jpg`) |
| "what clearance under the doser would be possible?" (continues: "Is this clearance set by the hinge towers shown in the image, or could it be adjusted by perching the device on a stand?") | Philip, 10 Nov 2026, 02:05 UTC | Side sections of the tri-star on a stand over a 250 mL beaker | `assets/out2_clearance.jpg`, cropped from `../animations/assets/i204_b2_clearance.jpg` (middle panel) |
| "…create one of the tripod stand adjustable units … in Onshape" (full: "Using those, create one of the tripod stand adjustable units with the actuator mount for the lever+lean option through REST API in Onshape.") | Ethan, 24 Nov 2026, 00:34 UTC | Leg units over the A&D HR-250AZ balance, built in Onshape; the run took 48 min 48 s | `assets/out3_legs.jpg`, cropped from `../animations/assets/i204_leg_unit_station.jpg` |

"45 min later" is the first run's 44 min 46 s. The agent is Claude (Claude Code GitHub Action).

## Bottom right: the hardware

Render: `../panels/assets/tristar_balance_clean.jpg`, the #204 poster render (`three-auger/figures/tristar_labeled_balance.png`,
1 Dec 2026) with its callouts painted out (`../panels/clean_render.py`). A/B/C badge positions from `../panels/p3_design.html`.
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

Billboard B ("We designed a three-powder doser to run overnight"), from `../poster-landscape-panels-b.html`. Its status
line ("Design only · not yet built or tested") was dropped on 5 Dec 2026: "no need for 'not built yet'" (Sterling, PR 227).
"via generative prototyping" under it is Sterling's wording from the same day, in place of the title (Layout, above):
80 pt in the landscape (67 pt in the portrait, scaled with its 104 pt billboard), "generative prototyping" in the
billboard's black weight.
The pictograph is `../panels/p0_pictograph_c.html`, made by `../panels/make_panels.py` (`p0_pictograph(..., roomy=True)`):
`p0_pictograph_b.html`'s strips with "For example," in place of its "Example schedule, not test data:" lead-in, without
its grey source line, and with more room between its rows ("Vertical spacing a bit cramped for the bottom left-most
sidebar figure", same comment). The one-hour wait is Philip's (#117).

## Footer

QR code: `https://vertical-cloud-lab.github.io/powder-doser/` (version 4, error correction M), black on white.

HIYER acknowledgement: the poster review of 2026-12-04 ([58:30], "it wants us to acknowledge the HIYER program") and
HIYER's checklist in the student's handout on PR 227 ("Acknowledgements (bottom right)"). Wording from the student's
HIYER draft (`../../three-auger/three-auger-poster-draft1.pptx`), with its second "within" made a comma. HIYER's checklist
also asks for the source of funding, which isn't named yet.

## Billboard options

[`billboard-options/README.md`](billboard-options/README.md): the four wordings, who said each, and where.
