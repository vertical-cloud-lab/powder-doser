# Five static panels for the multi-doser poster

Asked for on [PR 227](https://github.com/vertical-cloud-lab/powder-doser/pull/227) (4 Dec 2026): four static panels
for the poster's 2 × 2 grid, and for the bottom of the plum finding column "more of an easily digestible
pictograph showing the traditional vs. automated", as a 2D cartoon. They are drawn from the earlier session's
animations ([`../animations/`](../animations)), Philip Lampkin's own words (checked against
[`../README.md`](../README.md#what-philip-said)), and Edison literature searches ([`edison/`](edison)). No star
or space imagery, as asked.

The panels are put together into four posters, each with its PDF, PNG and PPTX next to it, a copy without the
YouTube box, and PDFs of both fitted to HIYER's 40 × 30 in board, or 30 × 40 in for the portrait (see
[Check the board size](#what-is-illustrative-and-what-to-check-before-printing)). The
GitHub Pages address, `vertical-cloud-lab.github.io/powder-doser`, is printed under the QR code on all four.

**To print now:** the B posters without the YouTube box, landscape
([54 × 36 in](../poster-landscape-panels-b-no-video.pdf), or [fitted to 40 × 30 in](../poster-landscape-panels-b-no-video-40x30.pdf))
or portrait ([36 × 48 in](../poster-portrait-panels-b-no-video.pdf), or [fitted to 30 × 40 in](../poster-portrait-panels-b-no-video-30x40.pdf)).
Edison's seventh and eighth reviews were go with no fixes; its ninth, a cold read, changed 04 Hardware's
heading, and the tenth, a second cold read, took the card as a design. Before ordering, a person checks the board size, Philip's OK to be quoted, the
Quantos price, and a printed proof ([what to check](#what-is-illustrative-and-what-to-check-before-printing)). With the team's billboard
(A) instead: landscape [54 × 36 in](../poster-landscape-panels-no-video.pdf) or [40 × 30 in](../poster-landscape-panels-no-video-40x30.pdf),
portrait [36 × 48 in](../poster-portrait-panels-no-video.pdf) or [30 × 40 in](../poster-portrait-panels-no-video-30x40.pdf).

| Poster | Billboard | Layout |
|---|---|---|
| [`../poster-landscape-panels.html`](../poster-landscape-panels.html) ([PNG](../poster-landscape-panels.png)) | the team's: "Our generatively prototyped multi-doser keeps adding three powders …" + "Design only · not yet built or tested" | 54 × 36 in, the earlier session's landscape poster with its key figure and cards swapped for the panels |
| [`../poster-landscape-panels-b.html`](../poster-landscape-panels-b.html) ([PNG](../poster-landscape-panels-b.png)) | Edison's: "We designed a three-powder doser to run overnight" + "Design only · not yet built or tested" | the same |
| [`../poster-portrait-panels.html`](../poster-portrait-panels.html) ([PNG](../poster-portrait-panels.png)) | the team's | 36 × 48 in: a plum band with the billboard and P0 side by side, the title row with the QR code, then the 2 × 2 grid |
| [`../poster-portrait-panels-b.html`](../poster-portrait-panels-b.html) ([PNG](../poster-portrait-panels-b.png)) | Edison's | the same |

In the portrait posters every panel is at the same size as in the landscape ones, so no type drops under 28 pt; the
cards leave a 2.5 in margin at each side of the 36 in page, and P0 sits beside the billboard instead of under it.
The B posters use `p0_pictograph_b`, which drops P0's punchline (the billboard already says it) and gives the strips
the room.

| Panel | Size (in) | Message (the panel's heading) | What's drawn |
|---|---|---|---|
| [P0](out/p0_pictograph.png) pictograph, plum column | 17.76 × 15.59 | **We designed the doser to work the night shift.** | "Example schedule, not test data: a dose of Ⓐ or Ⓑ every hour" across the top (the letters as badges, so the two dot colours have names), then two 24-hour strips from 8 AM to 8 AM with one dose mark (a dot) in both. **By hand … stops after work:** a chemist weighs a dose every hour, then "gone home: no doses until 8 AM". **With the doser … would continue overnight:** the chemist loads the powders; "the night shift" would keep going while the chemist sleeps. Fine print: the one-hour wait is Philip's (#117). The dots show 10 and 24 doses; the labels say it in words, so the counts don't read as measured throughput. |
| [P1](out/p1_bottleneck.png) grid, top left · **01 Cost** | 14.97 × 12.59 | Powder dispensing is a bottleneck in self-driving labs: robots cost an estimated **$75k–$300k; our design, $2,360** with a balance | Bars drawn as torn till receipts, length = price, against a stub for our design (an estimate: $860 of parts and a $1,500 balance), striped with the three powders. "Bar length = price only; capabilities differ" sits just above the bars. |
| [P2](out/p2_chemistry.png) grid, top right · **02 Chemistry** | 14.97 × 12.59 | In a living polymerization, **the order of the doses can become the order along the chain** | Philip's words first ("dose once, then wait an hour, then dose the other"), then an example run as lollipops (grams at the hour they go in, each with its letter) and, under it, a left-to-right bead chain, each dose linked to its block by an arrow in its colour (two for the mixed dose): A block, B block, C block, mixed A+B, A block. Under the chain: "Example, not data: assumes each dose is used up before the next; not to scale". |
| [P4](out/p4_how_we_built_it.png) grid, bottom left · **03 Design process** | 14.97 × 12.59 | With an AI agent, a chemist's need became **a three-auger design in 24 days,** one GitHub comment at a time | Ethan's first ask as a GitHub comment ("combine 2-3 of the existing dispensing setups on a single base … without someone having to switch the augers"), an arrow, and the agent's first concept, captioned "First concept, 45 min after the first comment". Under them, "29 comments to @claude over 24 days" as dots, the chemist's comment in black, and a 28 pt note: "One dot per comment. 27 finished agent runs took 12 h 33 min in all." |
| [P3](out/p3_design.png) grid, bottom right · **04 Hardware** | 14.97 × 12.59 | In this design, three augers share **one beaker and one balance,** so nobody swaps augers by hand | The #204 render with its callout leaders painted out (`clean_render.py`), A/B/C on the augers, and a column that reads the way the powder goes: three augers, one per powder → into one beaker → on one balance to weigh each dose, with thin grey leaders. "Design render · not yet built" in bold. |

The grid reads why → what for → how → what, row by row, and each card now says so with a small number and topic
above its heading (01 Cost · 02 Chemistry · 03 Design process · 04 Hardware). [`out/grid_2x2.png`](out/grid_2x2.png)
shows the four at their poster size and spacing.

## How they follow the principles

**Doumont's three laws.** *Adapt to the audience:* engineers and chemists walking past, so the chemistry is in
Philip's words and the jargon is one word ("living polymerization") in a heading's first line. *Maximize the
signal-to-noise ratio:* no gridlines, no legends (every label is on its mark), grey for whatever qualifies, colour
only for the three powders and for Claude's orange in P4. *Effective redundancy:* each heading is a full sentence
that states the panel's point, and the picture says it again; the same A/B/C colours and letters run through all
five panels; P4's "without someone having to switch the augers" comes back as P3's "so nobody swaps augers by hand".

**#betterposter v1 and v2.** The billboard sentence is the earlier session's; the panels are its evidence (but see
[the billboard](#the-billboard) below). P0 is the "challenge mode" key image: readable in five seconds from two strips
and their two labels (stops after work, would continue overnight), with an emotion (the sleeping chemist) and a delight
that *is* the finding. Detail that only some readers need (prices being estimates, references) is 24 pt fine print;
what changes how the whole poster should be read (an example schedule, not test data; a design render, not yet
built) is main copy.

**The lab's poster rules ([byu-vcl#495](https://github.com/vertical-cloud-lab/byu-vcl/pull/495)).** Text 28 pt or
more, source lines 24 pt, headings 46 pt, one font family (Lato, as PosterSans), all checked on every build by
`build_panels.py` (smallest size, overlaps, text off or near the edge; see [`out/check.txt`](out/check.txt)).

**Colour.** Powders A red, B blue, C green, as in the dosing animation; orange stays Claude's colour (P4). Edison
simulated colour-blind vision on the rendered panels ([`edison/rubber-duck-2-renders/`](edison/rubber-duck-2-renders),
Machado et al. 2009 matrices, OKLab × 100): on white every pair is at least 10.2 apart, on plum two pairs are not
(A–C 7.8 for deuteranopia, B–C 3.9 for tritanopia). So wherever powder identity matters the mark also carries its
letter (P2, P3), and P0 only needs A and B, which stay 20 or more apart. The letters are dark on a white disc ringed
in the powder's colour (17.6:1; white on the green was 2.5:1). The third rubber duck found P0's red and blue dots
equally light (1.06:1 against each other), so in greyscale they differ only by place; P0's header now names them with
the same badges. Every text colour on its background is at least 5.6:1 (grey on white 5.7, the @claude chip 5.6,
lavender on P0's day strip 6.9, everything else 8.4 to 17.6), which passes WCAG's AAA level for large text; all of
the poster's type is large text (24 pt and up).

## Surprise and delight, and what was cut

Kept, because each one carries the finding (Edison's first rubber duck,
[`edison/rubber-duck-1-plan/`](edison/rubber-duck-1-plan), ranked these against the seductive-details literature):

1. **The night shift** (P0): the doser still dosing in the dark half of the strip, while the chemist sleeps under a
   nightcap. Message-relevant humour draws attention without the cost of a seductive detail (Yeo & McKasy 2021).
2. **Receipts** (P1): the bars are till receipts, torn at the price. Embellished charts are remembered better
   (Bateman et al. 2010) and understood about as well as plain ones (Burns et al. 2022), provided each bar carries
   its number, as these do.
3. **The doses become the chain** (P2): each dose's guide lands on its own block, so the reader sees the schedule
   turn into the polymer.
4. **The comment as evidence** (P4): the first ask, highlighted as on GitHub, then the agent's first concept 45
   minutes later.
5. **The plum column is the night:** P0's night half is a shade of the column itself, and its punchline is in the
   billboard's yellow.

Cut: film-poster credits and a Morse-code chain (seductive details, per the first rubber duck); clock dials for P0
(people read 24-hour linear charts faster and more accurately than radial ones: Waldner et al. 2020); a four-frame
comic (better suited to the video than to a five-second read); star and space analogies (Sterling). After the second
rubber duck: P0's gloves (a glove for a dose by hand and a dot for a dose by the doser asked the reader to learn two
marks for one thing), its lamp glow, and P3's ①②③ badges for tilt, rotate and tap (two badge systems on one render
competed, and numbers could read as an order to use the feeds in).

**At the poster session** (ideas; only the receipts are made. Each carries a panel's finding, so it isn't a seductive detail):

- **Receipts to take away** (01 Cost): the four prices as a till receipt with the QR code at the bottom, the panel's
  delight in the reader's pocket. Ready to print: [`out/receipt_cards.pdf`](out/receipt_cards.pdf), six to a letter
  page of card, cut along the dashes ([preview](out/receipt_cards.png); `receipt_cards.py`).
- **A layered vial** (02 Chemistry): coloured sand or salt poured in the example's order (A, B, C, A and B together,
  A), so the order of the pours is the order of the layers, like the chain. Label it "sand, not a polymer".
- **One printed auger** (04 Hardware): an auger from the #204 CAD to pick up and turn. It shows the scale; the card
  still says the doser isn't built.
- **The dosing animation on a tablet** next to P0, looping, until the YouTube playlist exists.

## Eleven rubber ducks from Edison

1. **The plan** ([`edison/rubber-duck-1-plan/`](edison/rubber-duck-1-plan), literature search): which delights carry
   the finding, strips rather than dials, cut the decorative ideas.
2. **The rendered panels** ([`edison/rubber-duck-2-renders/`](edison/rubber-duck-2-renders), analysis of the six PNGs,
   with its code, measurements and notebook): colour-blind distances and contrast (above), what a passer-by gets from
   a 600 px preview of the poster, and one change per panel. All five panels were revised to follow it:
   P0 one dose mark, "Example schedule, not test data" at the top, the status in main copy; P1 our estimate in the
   heading and "price, not capability"; P2 a horizontal chain with each dose linked to its block; P3 direct labels
   for one beaker and one balance and no step badges; P4 the comment → first concept as the hero, "45 min" on the
   arrow, the totals in the fine print, and no BUILD pill. One suggestion not taken: it advised teaching A then B
   first and cutting the mixed block; P2 keeps it, because it is Philip's own example (#117), and it is one block
   in five.
3. **The revised panels and both billboards** ([`edison/rubber-duck-3-revisions/`](edison/rubber-duck-3-revisions),
   analysis of eight PNGs, with its raster audit and 600 px proofs): all five earlier fixes done and working; print
   B. Then five more, all made: B's billboard says "run overnight" instead of "take the night shift" (a reader in
   their second language may read an idiom literally: Cieślicka 2006); P0's "10 doses / 24 doses" became "stops
   after work / continues overnight" and "load it, go home" became "loads the powders" (24 is the number of doses
   drawn, not a measured throughput); P2's guides are solid and coloured, the mixed block says "mixed A+B", and the
   example's assumption sits under the chain; P1 says "price only; capabilities differ" above the bars; P3's leaders
   are thin and grey and end on the beaker's wall, and the balance is "to weigh each dose"; P4 keeps its two clocks
   apart ("First concept, 45 min later" under the render, "29 @claude comments over 24 days" over the strip, and
   "chemist's comment" at the black dot). Not taken: renaming P0's lower row "Planned dosing" ("With the doser" keeps
   the by-hand contrast, and the header and the billboard already say it's an example of a design), putting the
   price comparison second in P1's heading (it would lose the bottleneck), and moving P3's labels into the render
   (the render has no open areas big enough at 32 pt; the leaders are lighter instead). It suggested no new delight,
   and advised keeping all four.
4. **Print readiness, and the portrait posters** ([`edison/rubber-duck-4-print/`](edison/rubber-duck-4-print),
   analysis of the four posters and of every printed string, [`poster_text.md`](edison/rubber-duck-4-print/poster_text.md),
   with its saliency maps and 3 m mock-ups): print **B**, landscape on a wide board and portrait on a tall one, and
   keep the portrait's title row where it is, as the step from the aisle message to the cards. A centre–surround
   contrast model (after Itti, Koch & Niebur 1998) put the billboard first on both landscapes but the BYU logo first
   on both portraits (13.04 against 12.95 and 12.35); with the logo at 1.2 in instead of 1.5 in it scores 12.08, and
   the billboard comes first on all four (measured again here with the same method). Made: the team's billboard now
   has B's "Design only · not yet built or tested" under it; P0's doser row "would continue overnight", and its fine
   print credits Philip with the one-hour wait only; P1 "robots cost an estimated $75k–$300k; our design, $2,360 with
   a balance"; P2 "the order of the doses can become the order along the chain", "assumes each dose is used up before
   the next", and Foster et al. 2023 (the time a dose enters a living ROMP fixes where it sits on the chain) next to
   Blosch et al., instead of an unexplained "ROMP"; P4 "29 comments to @claude" (to it, not by it) and "45 min after
   the comment"; the animations' caption "how the team designed the doser with an AI agent", one agent as in P4.
   Not taken: hedging P3's heading and callouts ("The design uses three augers …", "designed to tilt …"), since they
   describe the design's parts rather than a result and "Design render · not yet built" sits under them; marking
   P2's mixed block "schematic" (the whole panel already says it is an example); and splitting P4's fine print into
   student and chemist comments (the black dot does that). It also decoded the QR code to the Pages site.
5. **A last check** ([`edison/rubber-duck-5-verify/`](edison/rubber-duck-5-verify), the four posters, every printed
   string and the proof tiles): all seven changes there and reading well, no regressions or typos, and **go for a
   printed proof** of all four; the final print waits only on the YouTube placeholder. Made: P4's note is 28 pt (a
   note, not a source, so the 24 pt exception doesn't cover it), and P0's fine print is a source line only (the
   design's status is at billboard size right beside it); "45 min after the *first* comment", so it can't be read as
   the chemist's; and the proof tiles now take in both of P0's badges and both of P3's leader ends.
6. **The board** ([`edison/rubber-duck-6-board/`](edison/rubber-duck-6-board), the copies fitted to 40 × 30 and
   30 × 40 in, and their smallest type at print size, with [its measurements](edison/rubber-duck-6-board/artifact-08-print_fit_measurements.md)):
   **go for a fitted proof** in either orientation, once the board is known. Keep the 74 % fit (a native 4:3 layout
   would reach about 78 %, type only 5 % larger) and the 24 pt source lines ("roughly 21 pt" is a target for labels,
   not a reason to reflow four panels for citations). Against Legge & Bigelow's critical print size (0.2° of
   x-height), the fitted landscape's labels read comfortably to about 1.2 m, its source lines to about 0.9 m and the
   billboard to 4.4 m. Made: the faint seams where the plum column met its extension are gone (`fit_board.py` now
   covers each join), and the status line under the billboard is near-white, 14.2:1 on plum instead of 9.2:1, so the
   limitation is caught from the aisle on every poster. It measured the QR code's dark modules at 5.8 cm on the fitted
   landscape and 5.1 cm on the fitted portrait: keep them if a printed proof scans from where people stand, and grow
   the portrait's first if not.
7. **Ready to print** ([`edison/rubber-duck-7-ready/`](edison/rubber-duck-7-ready), the B copies without the
   animations block fitted to their boards, and 04 Hardware at print size): **go** on the artwork, with no fixes.
   Leave both layouts as they are: the 7 in of plum above and below the landscape's billboard reads as framing, and
   the 9.8 in between the QR caption and the BYU logo as two footer anchors, not a hole. Nothing printed refers to
   the animations. Both leader dots land on the beaker and the balance. It saw a faint pale trace above auger B and
   would have left it; a close look at every place a #204 leader had crossed the model found more (dark blotches
   where one ran over the base's holes, smears on the pinion, the clevis and a wing nut), so `clean_render.py` now
   fills each leader's band by interpolating across it along the direction in which its two sides match, and the
   render prints clean ([before and after](out/render_fill_before_after.png); the pinion stays a little soft where a
   leader's dot covered its teeth). Its two checks for a person: the board's size and orientation, and a full-size proof (the
   PNGs it saw were 50 ppi previews; the printer gets the vector PDF, where the render is 370 ppi on the fitted
   landscape).
8. **The render's new fill** ([`edison/rubber-duck-8-render/`](edison/rubber-duck-8-render), 04 Hardware at print
   size, the render's top at 300 ppi, and the before-and-after crops): **go**, no fixes. At print size no trace of
   a leader is left; at 300 ppi it found a tiny kink in the highlight on auger B's cap, soft shading where B's tube
   meets its blue support and one slightly flattened hole on the base, none of which reads as a leader, and no new
   speckle, jagged edge or wrong colour. The soft pinion spans about 3 mm on paper, but the teeth it lost are 0.34 to
   0.42 mm apart (about 1.3 arcminutes at 1 m), so it wouldn't stand out: not worth more work.
9. **A cold read** ([`edison/rubber-duck-9-cold-read/`](edison/rubber-duck-9-cold-read), landscape B as a
   first-time reader sees it, with nothing else to go on: a 600 px glance, then the poster at 100 ppi). From the
   glance it took away the billboard's message with its status ("a three-powder doser that would keep chemistry
   experiments running overnight, but it has not been built or tested"), its eye going from the billboard to P0,
   and it found no hedge too heavy. Made: 04 Hardware's heading now starts "In this design,". The fourth rubber duck
   had suggested a hedge there too; this reader took the present tense for a tested device, because "Design render
   · not yet built" comes after the heading. Not taken: rewording 01 Cost's heading (the card already says
   "(estimate)" and "capabilities differ"; what $2,360 leaves out is a question for the presenter) and 02
   Chemistry's caption (it read A, B and C as monomers and the chain as an illustration, as meant). Its questions
   for the presenter are in [Presenting it](#presenting-it-a-suggestion).
10. **The cold read again** ([`edison/rubber-duck-10-cold-read-2/`](edison/rubber-duck-10-cold-read-2), the same
    question, on the poster with the new heading): this reader took 04 Hardware as a design ("three augers … would
    each tilt, turn and tap out a dose … render shows the layout, not dosing or weighing performance"), again got
    the billboard's message and status from the glance, and wouldn't cut any of the repeated caveats. Not taken:
    "planned: hourly doses through the night" for P0's "would continue overnight" (as with the third rubber duck's
    "Planned dosing": "would" already marks it as hypothetical, under "Design only · not yet built or tested" and
    "Example schedule, not test data"), a cost heading without the bottleneck, and a longer chemistry caption. Both
    cold reads found the mixed A+B block neater than the chemistry can promise. Its four beads are drawn A B B A, not
    alternating, and how two monomers dosed together mix depends on the pair, so that is left to the presenter.
11. **A cold read of poster C** ([`edison/rubber-duck-11-cold-read-c/`](edison/rubber-duck-11-cold-read-c), the same
    question, on [`../landscape-c/`](../landscape-c) as it stood at commit c02c3d0, which a separate run is making
    from Sterling's "try again"): it got the message and the design-only status from the glance too. Without B's
    "Example schedule, not test data", the timeline "isn't labeled as an example", and "stops after work" sounded
    universal; it took "so nobody swaps augers by hand" as an achieved result even with "a design, not yet built"
    under the heading, "Polymer chain it makes" as guaranteed, and "$860 + $1,500 (scale)" as not labelled an
    estimate. Its suggested rewordings are in its answer, for that run and Sterling; this run changed nothing in C.

## The billboard

Edison's top finding in its second rubber duck was about the billboard, not the panels: "keeps adding" reads as a
demonstrated result, and "go home at night" as a promise that unattended dosing is safe, for a doser that is designed
but not built. It suggested "We designed a three-powder doser to take the night shift", with **"Design only · not
yet built or tested"** under it at billboard scale, and its third rubber duck made that plainer: **"We designed a
three-powder doser to run overnight."** That is the B posters' billboard, with "generatively prototyped" left to the
title and to P4, whose heading names the AI agent; "the night shift" stays as a label in P0, where the moon and the
sleeping chemist explain it. The billboard is the team's sentence, so the A posters keep it word for word; since the
fourth rubber duck it has the same status line under it, so A and B differ only in the sentence. Edison's third to
seventh reviews would print B.

## Presenting it (a suggestion)

A #betterposter is read in seconds from the aisle and then talked through. One way to talk this one through, in the
poster's own words, so the spoken claims stay as careful as the printed ones:

- **5 s, the billboard:** we designed a three-powder doser to run overnight; it is a design, not yet built or tested.
- **30 s, P0 then 04 Hardware:** by hand, dosing on a schedule stops when the chemist goes home; with the doser it
  would continue overnight. In this design, three augers, one per powder (each tilts, turns and taps out its own
  dose), share one beaker on one balance, so nobody swaps augers by hand.
- **2 min, the other three cards:** why a schedule matters (02: in a living polymerization the order of the doses can
  become the order along the chain, from Philip's "dose once, then wait an hour, then dose the other"), what it costs
  (01: robots an estimated $75k–$300k, this design an estimated $2,360 with its balance, and their capabilities
  differ), and how it was designed (03: with an AI agent, a chemist's need became a three-auger design in 24 days,
  one GitHub comment at a time).
- **To close:** a receipt to take away, and the QR code for the CAD and the code.

Edison's two cold reads (the ninth and tenth rubber ducks) asked much the same questions, most wanted first: what
would count as a successful overnight run, and what happens after a clog, a missed dose or a wrong mass; which
powders, what dose range and tolerance (Philip's numbers are 0.25 to 5 g a dose); how one balance checks two
powders dosed together, as in 02's mixed A+B, whether they go in together or one after the other, and how they
would mix on the chain; whether a real recipe drives these requirements, and how you'd know a dose was used up;
what $2,360 leaves out, what a complete working setup would cost, and which commercial system is the fairest
comparison; and what the agent produced on its own and what people changed. The first has a plain answer for now:
the doser hasn't been built or tested yet.

## Sources

From Edison (each task's question, answer, every artifact and the full trajectory are in [`edison/`](edison)):

| Used for | Reference |
|---|---|
| P1, solid dispensing as a bottleneck | Tom et al., *Chem. Rev.* 2024, [10.1021/acs.chemrev.4c00055](https://doi.org/10.1021/acs.chemrev.4c00055); Seifrid et al., *Acc. Chem. Res.* 2022, [10.1021/acs.accounts.2c00220](https://doi.org/10.1021/acs.accounts.2c00220); Lisowski et al., *Commun. Chem.* 2026, [10.1038/s42004-026-02153-w](https://doi.org/10.1038/s42004-026-02153-w) |
| P1, how commercial dispensers do | Jiang et al., *Digital Discovery* 2023, [10.1039/D3DD00075C](https://doi.org/10.1039/D3DD00075C): Quantos and Chemspeed GDU-Pfd failed on about 27 % of dispenses across 13 diverse solids |
| P2, sequential addition makes blocks | Blosch et al., *Macromolecules* 2022, [10.1021/acs.macromol.2c00338](https://doi.org/10.1021/acs.macromol.2c00338); Foster, Damron & Zhang, *Macromolecules* 2023, [10.1021/acs.macromol.3c01068](https://doi.org/10.1021/acs.macromol.3c01068) (when a dose enters a living ROMP fixes where it sits on the chain) |
| P2, when you add sets what you get | Gentekos, Sifri & Fors, *Nat. Rev. Mater.* 2019, [10.1038/s41578-019-0138-8](https://doi.org/10.1038/s41578-019-0138-8); Sun et al., *AIChE J.* 2008, [10.1002/aic.11446](https://doi.org/10.1002/aic.11446) (programmed feeding gives gradient copolymers) |
| P0, strips not dials | Waldner et al., *IEEE TVCG* 2020, [10.1109/TVCG.2019.2934784](https://doi.org/10.1109/TVCG.2019.2934784) (preprint [arXiv:1907.13534](https://arxiv.org/abs/1907.13534)) |
| Delight vs. seductive detail | Yeo & McKasy, *PNAS* 2021, [10.1073/pnas.2002484118](https://doi.org/10.1073/pnas.2002484118); Wang & Adesope 2014, [10.5296/jse.v4i3.6024](https://doi.org/10.5296/jse.v4i3.6024) |
| Pictographs and embellished charts | Burns et al., *IEEE TVCG* 2022, [10.1109/TVCG.2021.3092680](https://doi.org/10.1109/TVCG.2021.3092680); Bateman et al., CHI 2010, [10.1145/1753326.1753716](https://doi.org/10.1145/1753326.1753716) |
| #betterposter works | Lewis et al., *PRiMER* 2025, [10.22454/PRiMER.2025.182427](https://doi.org/10.22454/PRiMER.2025.182427) (readers got the key conclusion more often) |
| Second rubber duck: colour-blind simulation | Machado, Oliveira & Fernandes, *IEEE TVCG* 2009, [10.1109/TVCG.2009.113](https://doi.org/10.1109/TVCG.2009.113) |
| Second rubber duck: P1 common baseline and scale | Cleveland & McGill, *JASA* 1984, [10.1080/01621459.1984.10478080](https://doi.org/10.1080/01621459.1984.10478080) |
| Fourth rubber duck: where the eye lands first | Itti, Koch & Niebur, *IEEE TPAMI* 1998, [10.1109/34.730558](https://doi.org/10.1109/34.730558) |
| Fourth rubber duck: what can be read from 3 m | Legge & Bigelow, *J. Vis.* 2011, [10.1167/11.5.8](https://doi.org/10.1167/11.5.8) |
| Doumont's three laws | Doumont, *IEEE Trans. Prof. Commun.* 2002, [10.1109/TPC.2002.805164](https://doi.org/10.1109/TPC.2002.805164) |
| Third rubber duck: plain words over idioms on the billboard | Cieślicka, *Second Language Research* 2006, [10.1191/0267658306sr263oa](https://doi.org/10.1191/0267658306sr263oa) |
| Second rubber duck: P0 trim distractions, P2 link each dose to its block | Harp & Mayer, *J. Educ. Psychol.* 1998, [10.1037/0022-0663.90.3.414](https://doi.org/10.1037/0022-0663.90.3.414); Ginns, *Learn. Instr.* 2006, [10.1016/j.learninstruc.2006.10.001](https://doi.org/10.1016/j.learninstruc.2006.10.001) |

Edison couldn't find published prices for the commercial dispensers; the receipts use the lab's first poster's
figures, as the earlier session's poster does, and say they're vendor estimates.

## What is illustrative, and what to check before printing

- **P0 and P2 are illustrations, not data.** P0 says so in its first line ("Example schedule, not test data") and
  uses the dosing animation's scenario (a dose an hour, A then B, chemist in from 8 AM to 6 PM); P2 says so under
  its chain, and its run stays within Philip's numbers (0.25 to 5 g a dose, 5 to 25 g of polymer). Philip
  described separate doses with waits, not overnight dosing: the overnight part is what the doser is designed for,
  so P0's doser row says it "would continue overnight", and the billboard says "Design only · not yet built or
  tested". P3 says "Design render · not yet built" under the render.
- **Prices** (P1): vendor estimates. `paper/background/01` puts a standalone Quantos at $30k–50k (vendor quote
  required), under the $75k that P1 and the receipts carry over from the lab's first poster; if that's the better
  figure, change the price in `DATA` and the range in P1's heading ("$75k–$300k"), both in `make_panels.py`, and
  rebuild. Our $2,360 is the parts list priced on Dec 1, 2026 plus the balance, for a design not yet built.
- **Philip** is named and quoted in P2 and P0, as on the earlier poster: ask him first ([`../README.md`](../README.md#before-printing)).
- **Credits.** Ethan's HIYER draft acknowledges the program: "This work was performed within the High Impact BYU
  Experiential Research (HIYER) program within the BYU Department of Mechanical Engineering". These posters don't
  yet. If HIYER expects it, "HIYER program, " fits at the start of the affiliation line in
  [`../poster-landscape.html`](../poster-landscape.html), which every poster's byline comes from (then
  `make_poster.py` and rebuild). The same line has "William Mulberry", as Ethan's draft does; the repository's
  citation has "Mulberry, Will".
- **Print the proof tiles** at Actual size on US letter: [`../proof-tiles-landscape-panels-b.pdf`](../proof-tiles-landscape-panels-b.pdf)
  or [`../proof-tiles-portrait-panels-b.pdf`](../proof-tiles-portrait-panels-b.pdf). Each is eight parts of the poster at
  100 % (the billboard's status line, both ends of P0, a part of each card, and the QR code), cut from the vector
  PDF. Read them from 2 m, and scan the QR code with a phone. `proof_tiles.py` makes them for the A posters too.
- **The YouTube box is still a placeholder** ("YouTube playlist QR goes here", from the earlier session). Once the
  playlist exists, `python make_poster.py --playlist <URL>` prints its QR code in the box's place; without one,
  `python make_poster.py --no-playlist` leaves the block and its "Watch the animations" line out (the footer and the
  plum band close up). Then rebuild the posters as below, and scan every QR code from a printed proof. All four
  posters are ready to print without the block, as `../poster-*-panels*-no-video.pdf`, for instance B: landscape [54 × 36 in](../poster-landscape-panels-b-no-video.pdf)
  ([PNG](../poster-landscape-panels-b-no-video.png), [PPTX](../poster-landscape-panels-b-no-video.pptx)) or
  [fitted to 40 × 30 in](../poster-landscape-panels-b-no-video-40x30.pdf), portrait
  [36 × 48 in](../poster-portrait-panels-b-no-video.pdf) ([PNG](../poster-portrait-panels-b-no-video.png),
  [PPTX](../poster-portrait-panels-b-no-video.pptx)) or [fitted to 30 × 40 in](../poster-portrait-panels-b-no-video-30x40.pdf);
  A: [landscape](../poster-landscape-panels-no-video.pdf) ([PNG](../poster-landscape-panels-no-video.png),
  [PPTX](../poster-landscape-panels-no-video.pptx), [40 × 30 in](../poster-landscape-panels-no-video-40x30.pdf)) and
  [portrait](../poster-portrait-panels-no-video.pdf) ([PNG](../poster-portrait-panels-no-video.png),
  [PPTX](../poster-portrait-panels-no-video.pptx), [30 × 40 in](../poster-portrait-panels-no-video-30x40.pdf)). The
  project page the QR code opens still has the lab's powder-doser playlist, though not these two animations.
- **Pick A or B** for the billboard (see [The billboard](#the-billboard)) and print one; the other is for comparison.
- **Check the board size.** These posters are 54 × 36 in (landscape, the size of the lab's first powder-doser poster)
  and 36 × 48 in (portrait). HIYER's template, which Ethan's own poster uses, is laid out for 40 × 30 in: its notes say
  "Columns are 13.33” wide" and "Text should be roughly 21 pt font or larger"
  ([`../../three-auger/README.md`](../../three-auger/README.md#check-before-printing), item 6). If that is the board,
  print a copy made to fit it by `fit_board.py` (one scale for everything):

  | Board | Copy | Scale | 28 pt labels | 24 pt source lines | QR code |
  |---|---|---|---|---|---|
  | 40 × 30 in | landscape [B](../poster-landscape-panels-b-40x30.pdf) or [A](../poster-landscape-panels-40x30.pdf), the plum column run to the top and bottom edges | 74 % | 21 pt | 18 pt | 6.8 cm |
  | 30 × 40 in | portrait [B](../poster-portrait-panels-b-30x40.pdf) or [A](../poster-portrait-panels-30x40.pdf) | 83 %, an exact fit | 23 pt | 20 pt | 5.9 cm |

  Only the source lines fall under HIYER's 21 pt; draft 2 of Ethan's HIYER poster, at 40 × 30 in, has Figure 4's
  callout text at 18 pt and Figure 1's small text at 15 pt. Edison's sixth rubber duck would keep it so, and puts
  comfortable reading of the fitted landscape's labels at about 1.2 m and of its source lines at about 0.9 m. The
  table's QR column is the code's box with its white margin; the code itself is 5.8 cm (landscape) and 5.1 cm
  (portrait), smaller than the 8 cm that #204's scan test read from about 1 m, so scan the proof from about 70 cm. For a fitted copy, print the proof tiles at the same scale (74 % or 83 %)
  instead of 100 %. Edison's fourth rubber duck would print landscape B on a wide board and portrait B on a tall one.
  To put the cards into Ethan's HIYER template instead, insert their PNGs from [`out/`](out/): a card the full width
  of one of its 13.33 in columns is at 89 % (13.33 × 11.2 in, 225 ppi), so labels print at 25 pt and source lines at
  21 pt, the template's own size; with a half-inch gutter each side it is 82 % (23 pt and 20 pt). The pictograph,
  [`p0_pictograph.png`](out/p0_pictograph.png) (the version with the punchline, as there's no billboard to say it),
  fills a column at 75 % (13.33 × 11.7 in; 21 pt and 18 pt). Use the PNGs there, not the SVGs: the SVGs carry
  PosterSans inside them, which a browser uses but PowerPoint may not. For a poster built here, send the printer the
  PDF, not the PNG, and ask for matte or satin paper: over a third of each poster is dark plum, and on
  gloss a dark field shows the room's lights.
- **Checked on Dec 5, 2026:** every poster's QR code decodes to `https://vertical-cloud-lab.github.io/powder-doser/`,
  fitted copies included, and the site loads. Its menu has Code, CAD and Multi-doser, and its "Tri-star: three augers
  on one fixed base" section (under Multi-doser) describes this design, with #204's render, README and stills. Each
  PDF is one page at its stated size, with PosterSans (Lato) as its only, embedded, font. All 22 DOIs on this page resolve in Crossref to the papers named. A printed proof still needs a phone scan.

## Rebuilding

```bash
pip install playwright pillow fonttools brotli segno python-pptx pymupdf scipy opencv-python-headless   # system Chrome at /usr/bin/google-chrome
python clean_render.py         # assets/tristar_balance_clean.jpg: #204's render without its callout leaders, for P3
python make_panels.py          # p0_*.html ... p4_*.html and panels_data.json, from the code and DATA in make_panels.py
python build_panels.py --dpi 200   # out/<panel>.pdf, .png at 200 dpi (the PPTX copies use these) and .svg, and out/check.txt
python make_poster.py          # ../poster-{landscape,portrait}-panels{,-b}.html and grid_2x2.html (--playlist URL | --no-playlist)
python build_panels.py grid_2x2.html --dpi 100
cd .. && for f in poster-{landscape,portrait}-panels{,-b}; do
  python build.py $f.html && python html_to_pptx.py $f.html && cp build/$f.{pdf,png,pptx} .
done
cd panels
python proof_tiles.py ../poster-landscape-panels-b.html   # ../proof-tiles-landscape-panels-b.pdf (needs pymupdf)
python proof_tiles.py ../poster-portrait-panels-b.html
for f in landscape-panels{,-b}; do python fit_board.py ../poster-$f.html 40x30; done   # HIYER's board
for f in portrait-panels{,-b}; do python fit_board.py ../poster-$f.html 30x40; done
# the four posters without the animations block, ready to print before the playlist exists
python make_poster.py --no-playlist --suffix=-no-video
cd .. && for f in poster-{landscape,portrait}-panels{,-b}-no-video; do
  python build.py $f.html && python html_to_pptx.py $f.html && cp build/$f.{pdf,png,pptx} .
done && cd panels
for f in landscape-panels{,-b}-no-video; do python fit_board.py ../poster-$f.html 40x30; done
for f in portrait-panels{,-b}-no-video; do python fit_board.py ../poster-$f.html 30x40; done
python first_look.py ../poster-*-panels*.png              # where the eye lands first (needs scipy)
python poster_text.py . /tmp/poster_text.md                # every printed string, for proofreading
```

`out/*.svg` are standalone (fonts subset and embedded, pictures inlined), so they look the same in any browser and
work as `<img>` in the poster. An editor may not use an embedded font, but every text style falls back to Lato, which
PosterSans is, so install Lato before editing one in Inkscape or Illustrator. PowerPoint gets each one's PNG twin
(`html_to_pptx.py` now looks for it).

| File | What it does |
|---|---|
| `make_panels.py` | Every panel, drawn as SVG in points (1 unit = 1 pt at print size). Numbers live in `DATA` with their sources and go to `panels_data.json`. |
| `cartoon.py` | The flat cartoon pieces for P0: chemist, balance, flask, sleeper, house, sun, moon (and a glove, no longer used). |
| `svgkit.py` | Text helpers: bold/grey runs, measured highlights, wrapping by measured width (Lato metrics via fontTools). |
| `build_panels.py` | Renders with Chrome, checks the type, writes `out/`. |
| `make_poster.py` | Swaps the panels into a copy of `../poster-landscape.html` (A and B billboards), lays out the portrait posters from the same pieces, and `grid_2x2.html`. |
| `clean_render.py` | Paints the callout leaders out of `../../three-auger/figures/tristar_labeled_balance.png` for P3: each leader's band is filled by interpolating across it along the direction in which its two sides match, so an edge it crossed carries on through (about 10 s, plain OpenCV). Telea inpainting left a pale smudge on every crossed edge, and OpenCV's frequency-selective reconstruction dark blotches and smears. |
| `first_look.py` | Where the eye lands first on each poster at its 3 m size (centre–surround contrast, as in Edison's fourth rubber duck). |
| `poster_text.py` | Every printed string of the panels and posters in one Markdown file, for proofreading. |
| `receipt_cards.py` | The take-away receipts (`out/receipt_cards.pdf`), from the same prices as 01 Cost. |
| `proof_tiles.py` | Eight US-letter pages of a poster at 100 %, cut from its PDF, to print and check before ordering the poster. |
| `fit_board.py` | A poster's PDF at one scale on a smaller board (HIYER's 40 × 30 in), with the plum billboard run to the board's edges, and what its type and QR code become. |
| `edison_tasks.py` | Submits, waits for and fetches the Edison tasks under `edison/`. Big paper indexes are kept gzipped. |
