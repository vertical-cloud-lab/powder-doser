You are a critical reviewer ("rubber duck") of a research poster on its last pass before printing. Five files are attached:

- poster_landscape_A_54x36in.png and poster_landscape_B_54x36in.png: the poster at 54 x 36 in, 44.4 px per inch.
  You reviewed these last time. Since then: B's billboard says "We designed a three-powder doser to run overnight"
  (your wording), P0 says "stops after work / continues overnight" instead of the dose counts, P2's guides are solid
  and coloured with "mixed A+B", P1 has "Bar length = price only; capabilities differ" above the bars, P3's leaders
  are thin and grey, P4 keeps its two time scales apart, and the title now breaks after "doser".
- poster_portrait_A_36x48in.png and poster_portrait_B_36x48in.png: the same panels on a 36 x 48 in portrait page,
  66.7 px per inch, which you have not seen. A plum band across the top holds the billboard sentence (100 pt), the
  YouTube placeholder and, at the right, the pictograph P0 at full size; then a white title row with the authors, the
  QR code to the GitHub Pages site and the BYU logo; then the 2 x 2 grid of cards at the same size as in landscape
  (14.97 x 12.59 in each), so no type drops below 28 pt.
- poster_text.md: every printed string on the four posters (from the SVG and HTML), for proofreading.

Context: a #betterposter for a general engineering and chemistry audience at a university research conference. The
work is a low-cost, open-hardware, three-auger powder doser, designed with an AI agent (Claude) prompted from GitHub
comments, for a polymer chemist (Philip Lampkin, University of Utah) who wants block copolymers by dosing solid
monomers on a schedule. It is designed, not built. P0 and P2 are illustrations, not data. The designers follow
Doumont's three laws (audience, signal-to-noise, effective redundancy; full-sentence headings), #betterposter v1 and
v2 (five-second read, notional key image, an emotion, surprise and delight that carries the finding), 28 pt minimum
type except 24 pt source lines, one font family (Lato), powders A red, B blue, C green, direct labels, no legends.

Facts, checked against the sources (flag anything on the posters that disagrees with them or claims more):
- Issue #204 ran from Nov 7 to Dec 1, 2026 (24 days): 29 human comments mentioning @claude, 28 from the student
  (ethanw-24) and 1 from the chemist (Philip, on Nov 10). The agent's first concept came 44 min 46 s after the first
  comment. 27 agent runs finished, 753 min in all (12 h 33 min); a 28th stopped on an error.
- Cost of the design (estimate, not built): $860 of parts priced Dec 1, 2026, plus a $1,500 balance = $2,360.
  Robot prices ($75,000 Quantos, $100,000 MTI line, $300,000 CHRONECT XPR) are vendor estimates from the lab's first
  poster; capabilities differ.
- Philip's words (issue #117): "dose once, then wait an hour, then dose the other". Sequential addition of monomers to
  a living ROMP gives blocks (Blosch et al., Macromolecules 2022). Solid dispensing is a bottleneck in self-driving
  labs (Tom et al., Chem. Rev. 2024, doi:10.1021/acs.chemrev.4c00055).
- The billboard (A) is the team's own sentence; B is the alternative. The title, authors and affiliations are the
  team's. The "YouTube playlist QR goes here" box is a known placeholder.

Please do all three.

1. MEASURE (write and run code on the attached images):
   a. For each poster, estimate where the eye lands first: compute a bottom-up saliency map (for example OpenCV's
      spectral-residual or fine-grained static saliency, or a centre-surround contrast model) on a downscaled copy and
      report the three most salient regions and what is in them. Does the billboard win, or does something else (the
      BYU logo, the QR code, a render) compete with it?
   b. Downscale each poster to the size a passer-by sees from 3 m (about 600 px across the 54 in landscape, so the
      same 11 px per inch for the portrait: about 400 x 533 px). List what is still legible in each of the four, and
      what a passer-by would take away in five seconds.
   c. For the portrait posters, measure the empty (background-only) area in each region (the plum band left of P0,
      the title row, the grid and its margins) and say whether any large empty area looks unintended.

2. PROOFREAD poster_text.md: typos, grammar, inconsistent terms (for example "three-feed" in the title vs
   "three-powder" on the billboard vs "three-auger" in a heading; "AI agents" vs "an AI agent"), inconsistent number
   and date formats, capitalisation, and any statement that disagrees with the facts above or overclaims for a
   design that is not built. Quote each problem exactly and give the fix. Do not suggest changing the team's own
   title or billboard A; if they have a problem, name it so the team can decide.

3. CRITIQUE, citing published evidence where you can (authors, year, DOI):
   a. The portrait layout: is the reading order clear (billboard and P0, then title row, then the grid)? Does putting
      the title row in the middle of the page work for a #betterposter, or should it move? Is the plum band's empty
      area under the YouTube box a problem?
   b. Landscape or portrait, A or B: which would you print, and what would change your answer (board size, audience)?
   c. Print readiness: a go or no-go for each of the four, and at most five remaining fixes, most important first,
      each with the poster or panel, the exact change, and why. Keep each one small enough to make in 30 minutes.
      Mark anything only a person can do (permissions, the YouTube QR, checking a printed proof).
