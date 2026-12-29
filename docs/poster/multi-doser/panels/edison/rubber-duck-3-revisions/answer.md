**Print B, with one wording change: “We designed a three-powder doser to run overnight.”** Keep **“Design only · not yet built or tested”** directly beneath it. If the choice is between the two files as they stand, I’d still print B. In A, “keeps adding” and the uninterrupted row of dots reinforce a claim of demonstrated operation. In B, the headline names the design, the illustration shows why it matters, and the status is readable without approaching the poster. “Take the night shift” is inferable from the moon and sleeping chemist, but “run overnight” doesn’t ask a reader to resolve a workplace metaphor. Cieślicka (2006, [DOI](https://doi.org/10.1191/0267658306sr263oa)) found that second-language readers can give literal meanings priority even for familiar idioms; that supports the plain-language choice, not a claim that this particular phrase was tested. (`poster_second_pass/poster_A_600px.png`, `poster_second_pass/poster_B_600px.png`)

**Distance proofs:** [A, 600 × 400 px](poster_second_pass/poster_A_600px.png) · [B, 600 × 400 px](poster_second_pass/poster_B_600px.png) · [Raster audit: sample coordinates, methods, and full results](poster_second_pass/raster_audit.md). Open the proofs at native size for the comparison.

## 1. Raster measurements

**Badge contrast.** I found six letter badges in P2 (printed **02 Chemistry**) and three in P3 (**04 Hardware**). All nine have a modal dark letter of `#191919` on a `#ffffff` disc: **17.58:1** by the Web Content Accessibility Guidelines (WCAG) relative-luminance formula. Both panels use the same ring fills: A `#ec4647`, B `#257de0`, C `#00b894`. In P0, the actual red `#eb6263` and blue `#338ced` dots measure **5.94:1** and **5.62:1** against the night fill `#1d0519`, but only **1.06:1 against each other** in luminance contrast. The dots can stand out against the strip without their identities standing out from each other in grayscale. (`poster_second_pass/raster_audit.md`)

**Color separation.** Values below are Euclidean distances in OKLab × 100, after applying the full-severity Machado, Oliveira & Fernandes model (2009, [DOI](https://doi.org/10.1109/TVCG.2009.113)) in linear sRGB and clipping to the display gamut. These distances are comparisons, not accessibility pass/fail thresholds. (`poster_second_pass/raster_audit.md`)

| Simulated vision | P2/P3 rings A–B | A–C | B–C | P0 dots A–B | A–night | B–night |
|---|---:|---:|---:|---:|---:|---:|
| Deuteranopia | 28.56 | 10.20 | 22.43 | 25.67 | 52.03 | 47.22 |
| Protanopia | 23.08 | 21.04 | 22.24 | 20.67 | 43.93 | 52.94 |
| Tritanopia | 35.84 | 38.34 | 10.79 | 32.80 | 53.10 | 50.61 |

The badge **letters** do useful work: A/C get closest under deuteranopia and B/C under tritanopia. I’d keep the palette and the letters. In P0, the main point—doses stop in one row and continue in the other—survives without color. If the reader is meant to decode *which* powder was dosed, label the alternation at the start of the rows rather than relying on hue alone. (`poster_second_pass/raster_audit.md`, `p0_pictograph_b_100dpi.png`)

**Ink coverage.** I counted every pixel other than pure white over each entire card, including its margins. The sensitivity column ignores the faintest near-whites. (`poster_second_pass/raster_audit.md`)

| Panel · printed topic | Exact non-white | Any channel <250 | Prior pass, as reported | Exact minus prior |
|---|---:|---:|---|---:|
| P1 · 01 Cost | 20.26% | 17.28% | 16.3% | +3.96 pp |
| P2 · 02 Chemistry | 12.44% | 9.59% | Highest; no value supplied | — |
| P4 · 03 Design process | 22.06% | 19.45% | 11.0% | +11.06 pp |
| P3 · 04 Hardware | 28.22% | 25.24% | 26.4% | +1.82 pp |

P2 is now the **least** covered and P3 the most under both current rules. P4 is the strongest candidate for a real increase, but the old exports and counting threshold are unavailable. In particular, P3 goes from above the old number to below it when I exclude faint pixels. I wouldn’t present the arithmetic differences as like-for-like changes. Coverage is colored area, not a measure of clutter or legibility. (`poster_second_pass/raster_audit.md`)

## 2. What survives at 600 px

| | What I can read or recognize at native size | My five-second prediction—not a reader-test result |
|---|---|---|
| **A** | The entire billboard and its emphasis on **three powders**, **schedule**, and **go home at night**. In P0, **By hand**, **With the doser**, **10 doses**, **24 doses**, and the yellow bottom punchline are readable. The dots stopping versus continuing and the bed are clear. I can pick out the example note when I look for it; I can’t reliably read the bottom qualification. | “They made a machine that keeps dosing while chemists sleep.” The large 10/24 may look like measured evidence for that claim. |
| **B** | The entire billboard, including **Design only · not yet built or tested**. The same row names and totals are readable; the taller strips make the bed and overnight doser easier to recognize. The example note still takes a deliberate look; the fine print still drops out. | “They designed, but haven’t tested, a three-powder machine to keep dosing overnight.” The picture explains the benefit faster than the phrase alone. The totals can still compete with the status. |

In **both**, the main title and four card headings are readable on deliberate inspection. P1’s prices, P2’s dose plot and colored chain, P4’s comment-to-render arrow, and P3’s render read as distinct visual ideas. The P2 quote and block labels and P3’s main labels are recoverable if I stop and look; I wouldn’t count on readers getting the fine print, individual dot-strip events, or the qualifications attached to the P1 price comparison and P2 chemistry example. This is a downsampled screen proof, not a calibrated 3 m view or a timed study. (`poster_second_pass/poster_A_600px.png`, `poster_second_pass/poster_B_600px.png`)

## 3. Second-pass critique

| Earlier fix | Is it done, and does it work? | What still fails or got worse |
|---|---|---|
| **Billboard** | **Done in B, not A.** B trades jargon and a claim about what the machine does for a design claim. Removing the duplicate P0 punchline gives the stage to the two strips. | The smaller status line has to counter the confident **“With the doser”** plus **“24 doses.”** Keep the status at billboard scale and qualify the row locally. (`poster_second_pass/poster_A_600px.png`, `poster_second_pass/poster_B_600px.png`) |
| **P0 · Schedule pictograph** | **Done; the shared dot and the gap work.** I counted exactly 10 and 24 dots in both exports. The sleeping chemist is in both rows, so the contrast comes from dosing, not from whether the person sleeps. | The totals are visually louder than “Example schedule, not test data.” They turn an assumed workday cutoff and an illustrative 24-hour schedule into something that looks like a performance comparison. **24 is the number of scheduled events drawn, not a measured throughput or successful run.** “Load it, go home” also reads like an operating instruction for hardware that hasn’t been tested. (`p0_pictograph_100dpi.png`, `p0_pictograph_b_100dpi.png`, `poster_second_pass/raster_audit.md`) |
| **P2 · 02 Chemistry** | **Done; the quote → doses → chain sequence is much better.** Keep the chemist’s mixed A+B example. The lettered lollipops and named blocks give the reader two ways in. | The faint diagonal guides sit between the axis and chain, where they’re easy to lose; the mixed case is where the mapping most needs to be explicit. The chain can also invite readers to count beads as if they encoded grams, or take the mixed bead order literally. Bring the dose and block labels together, label **“Mixed A+B”**, and move the consumption assumption out of fine print. Blosch et al. (2022, [DOI](https://doi.org/10.1021/acs.macromol.2c00338)) give the chemistry context for block architectures made by ring-opening metathesis polymerization; that is not evidence for this example schedule. Ginns’s spatial-contiguity meta-analysis (2006, [DOI](https://doi.org/10.1016/j.learninstruc.2006.10.001)) supports putting the explanations near what they explain. (`p2_chemistry_100dpi.png`) |
| **P3 · 04 Hardware** | **Done; the badges, shared vessel/scale, and render status are improvements.** Dropping 1–2–3 also stops the top labels from looking like an operating sequence. | The long, dark leaders divide the render. The upper endpoint looks like it could be identifying the central tube rather than the receiving beaker. The lower copy, “weighs every dose,” sounds like a verified function. Move each label close to its part, and let the endpoint and wording distinguish the receiving vessel from the outlet and the scale from its stand. (`p3_design_100dpi.png`) |
| **P4 · 03 Design process** | **Done; the comment → first concept is the strongest evidence in the card.** The heading names the agent, the BUILD pill is gone, and I counted 29 dots, one dark. | A reader can confuse **45 min to first concept** with **24 days of design work** if the concept caption disappears. The black dot is easy to miss, and the end cluster is easy to read as progress or effort rather than comment timing. The caption should state the unit once—**one @claude comment**—and the black marker should have an adjacent label. Keep the strip subordinate to the exchange. The drawing verifies neither timestamps nor the activity log. (`p4_how_we_built_it_100dpi.png`, `poster_second_pass/raster_audit.md`) |

**What about the delight?** Harp & Mayer (1998, [DOI](https://doi.org/10.1037/0022-0663.90.3.414)) found that interesting but irrelevant details hurt recall of main ideas in their learning experiments. That’s a useful editorial test here, not evidence about this poster’s readers.

- **P0 — bed and dark strip:** Keep them. The bed is the human payoff; the continuing dots in the dark are the explanation. Don’t add more overnight scenery. (`p0_pictograph_b_100dpi.png`)
- **P1 — torn till receipts:** Keep the torn ends *if* they stay secondary to a common left edge and proportional lengths. They make the prices feel concrete, but can also make estimates look like purchases and unlike systems look equivalent. Move **“Price only; capabilities differ”** beside the numbers, not into the source line. Cleveland & McGill (1984, [DOI](https://doi.org/10.1080/01621459.1984.10478080)) support a common scale for quantitative comparison; that doesn’t make unlike systems equivalent. (`p1_bottleneck_100dpi.png`)
- **P2 — doses become a chain:** Keep the transformation. It’s the chemistry explanation, not decoration. Make the A+B connection unmistakable and say **“schematic, not to scale”** so the bead counts don’t acquire a quantitative meaning. (`p2_chemistry_100dpi.png`)
- **P4 — comment and answer:** Keep the real exchange. “Don’t make someone switch augers” answered by a visible three-auger concept is the surprise. **“First concept · 45 min later”** under the render makes the payoff and its limit one readable unit. I wouldn’t add a new delight. (`p4_how_we_built_it_100dpi.png`)

## 4. Five remaining fixes, in order

1. **Billboard + P0 — fix the evidence hierarchy.** Use B with **“We designed a three-powder doser to run overnight.”** Keep the bold status below. Rename the lower row **“Planned dosing”**, replace the big **10 doses / 24 doses** with **“Stops after work / Continues overnight”**, and put **“Illustrated schedule · not test data”** immediately above the rows. Keep the dots; drop “load it, go home.”
2. **P2 · 02 Chemistry — make the mapping explicit.** Replace the five faint diagonal guides with a row of short, aligned connectors or brackets between dose groups and their blocks. Give **A+B → Mixed A+B block** its own obvious connection. Set **“Illustration assumes each dose is consumed before the next time point; chain not to scale”** next to the graphic.
3. **P1 · 01 Cost — qualify the comparison where the prices are.** Lead with **“Our three-powder doser is estimated at $2,360, including the balance.”** Put **“Price only; capabilities differ”** directly above the robot estimates. Keep the parts/balance breakdown and the receipt lengths.
4. **P3 · 04 Hardware — shorten the leaders and check their endpoints.** Move **“One receiving beaker”** and **“One balance for weighing doses”** to the nearest open areas, with short leaders touching the vessel and scale. Keep the A/B/C discs and the design-render notice.
5. **P4 · 03 Design process — separate the two clocks.** Put **“First concept · 45 min later”** under the render and **“29 @claude comments over 24 days”** over the strip; put **“Chemist’s comment”** next to the black dot. Keep runs and compute time in the source line.

**Print preflight:** Both proofs still show a box that says **“YouTube playlist QR goes here.”** Replace it with the final code or remove the box and its call to action; scan any retained codes from a print proof before sending the poster. (`poster_second_pass/poster_A_600px.png`, `poster_second_pass/poster_B_600px.png`)

**Discretionary analytical decisions**
- I used exact non-white as the main coverage rule because that is the literal quantity requested. I added one near-white sensitivity check rather than selecting a threshold to match the previous pass.
- I sampled solid glyph/disc/ring colors rather than anti-aliased edge pixels. I included both dot-to-dot and dot-to-background distances because identifying a powder and seeing that a dose occurred are different tasks.
- I prioritized honest interpretation at a glance over preserving the headline joke and example totals. I separated what I could read on inspection from what I predict a passer-by would take away.
