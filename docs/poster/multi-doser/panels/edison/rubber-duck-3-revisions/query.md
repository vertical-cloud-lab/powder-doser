You are a critical reviewer ("rubber duck") of a research poster's figures, on a second pass. Eight PNG files are attached:

- poster_A_54x36in.png and poster_B_54x36in.png: the whole poster, 54 x 36 in landscape, at 44 px per inch, in two
  versions that differ only in the dark (plum) left column. A keeps the team's billboard sentence: "Our generatively
  prototyped multi-doser keeps adding three powders to a reaction on schedule, so chemists can go home at night".
  B uses the sentence you suggested last time, "We designed a three-powder doser to take the night shift", with
  "Design only · not yet built or tested" under it at 60 pt bold.
- p0_pictograph_100dpi.png (used in A) and p0_pictograph_b_100dpi.png (used in B): the pictograph under the
  billboard, 17.76 x 15.59 in. B's has no punchline line ("We designed the doser to work the night shift."), because
  its billboard already says it, and its strips are taller.
- p1_bottleneck_100dpi.png, p2_chemistry_100dpi.png, p4_how_we_built_it_100dpi.png, p3_design_100dpi.png: the four
  cards of the 2 x 2 grid (01 Cost, 02 Chemistry, 03 Design process, 04 Hardware), each 14.97 x 12.59 in, at 100 px
  per inch (1 pt of type = 1.39 px).

Context: a #betterposter for a general engineering and chemistry audience at a university research conference. The
work is a low-cost, open-hardware, three-auger powder doser (about $860 of parts plus a $1,500 balance), designed
with an AI agent (Claude) prompted from GitHub comments over 24 days, for a polymer chemist who wants block
copolymers by dosing solid monomers on a schedule ("dose once, then wait an hour, then dose the other"). It is
designed, not built. The dosing scenarios drawn are illustrations, not data. The designers follow Doumont's three
laws (audience, signal-to-noise, effective redundancy; full-sentence headings), #betterposter v1 and v2 (five-second
read, notional key image, an emotion, surprise and delight that carries the finding), 28 pt minimum type except
24 pt source lines, one font family (Lato), powders A red, B blue, C green, direct labels instead of legends.

Your last review asked for five fixes. Here is what was done:
1. Billboard: offered as version B (the team decides; A is unchanged).
2. P0: one dose mark (a dot) in both rows instead of gloves vs. dots; "Example schedule, not test data: a dose of A or
   B every hour" across the top; the gap labelled "gone home: no doses until 8 AM", the continuing row "the night
   shift"; glow removed; "not yet built or tested" in the fine print.
3. P2: Philip's quote first, then grams per dose as lettered lollipops on an hours axis, then a left-to-right bead
   chain with a dotted guide from each dose to its block (A block, B block, C block, mixed block, A block). The mixed
   block was kept because it is the chemist's own example.
4. P3: direct labels with leader lines, "into one beaker" and "on one balance that weighs every dose"; the 1-2-3
   badges removed (the steps are now one grey line, "each tilts, turns and taps out its own dose"); A/B/C letters are
   dark on white discs ringed in the powder colour; "Design render · not yet built" in 32 pt bold.
5. P4: the GitHub comment and "First design concept" 45 minutes later are the largest element; the totals are in the
   24 pt fine print; the dot strip stays, titled "29 asks over 24 days, one dot each", with the chemist's ask in
   black; the heading now names the agent ("With an AI agent, a chemist's need became a three-auger design in 24
   days, one GitHub comment at a time"); the BUILD pill is gone.
Also: P1's heading leads with our estimate ("Powder dispensing is a bottleneck in self-driving labs: robots cost
$75k–$300k; our design: $2,360, balance included") and its fine print says the comparison is price, not capability.
Each card has a small "0n · topic" label above its heading.

Please do both of these.

1. MEASURE (write and run code on the attached images):
   a. For P2 and P3, find the letter badges and report the WCAG contrast of the dark letter on its white disc, and
      the OKLab x 100 distance between the three ring colours under simulated deuteranopia, protanopia and
      tritanopia (Machado et al. 2009). Then the same for P0's two dose colours (#eb6263, #338ced) on its night
      background #1d0519.
   b. Ink coverage (share of non-white area) of each of the four cards, compared with what you measured last time
      (P1 16.3 %, P2 the most, P3 26.4 %, P4 11.0 %).
   c. Downscale each full poster to 600 px wide (roughly the view from 3 m) and list what is still legible in A and
      in B, and what a passer-by would take away from each in five seconds.

2. CRITIQUE, citing published evidence where you can (authors, year, DOI):
   a. For each of your five earlier fixes: is it done, and does it work? What, if anything, still fails?
   b. A versus B: which would you print, and why? If B, is "take the night shift" clear to a non-native English
      speaker, and is there a better short sentence that stays honest about a design that is not built?
   c. New problems: anything the revisions made worse or introduced (for example P3's long leader lines across the
      render, P4's dot strip, P2's dotted guides, the two numbers 10 and 24 in P0).
   d. Surprise and delight: does each delight still carry the finding (P0's sleeping chemist and the dark half of
      the strip, P1's torn till receipts, P2's doses turning into the chain, P4's comment and its answer)? Suggest at
      most one new delight that would carry the finding without being a seductive detail.
   e. List the five most important remaining fixes, most important first, each with the panel and what to change.
      Keep each fix concrete enough to act on in an hour.
