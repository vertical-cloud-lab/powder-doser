**Keep the night-shift idea, but change the billboard before printing.** The poster’s strongest image is the upper row going quiet while the lower row keeps dosing. Its biggest problem is that “keeps adding” reads as a demonstrated result, and “go home at night” can read as an assurance that unattended operation is safe. The work is a design, not a tested device. I’d use **“We designed a three-powder doser to take the night shift.”** Put **“Design only · not yet built or tested”** directly below it, at billboard scale. Move “generatively prototyped” to the card that shows what the agent did. (`poster_landscape_54x36in.png`, `p0_pictograph_100dpi.png`)

## 1. Measurements

I ran the [Python code](poster_review/measure.py) on the supplied PNGs. The [machine-readable measurements](poster_review/measurements.json) include unrounded values and simulated hex colors. The [600 × 400 px preview](poster_review/poster_600px.png) is the unsharpened distance proxy.

### Color-vision simulation

Pairwise distances are Euclidean distances in Oklab × 100. I applied the full-severity Machado–Oliveira–Fernandes matrices to linear sRGB, clipped to the display gamut, and compared the three solid powder colors in each palette. “White” and “plum” identify the two palettes; the distances are between powder colors, not against the background, and do not model the effect of the surround. Machado, Oliveira & Fernandes (2009), DOI [10.1109/TVCG.2009.113](https://doi.org/10.1109/TVCG.2009.113); Ottosson (2020), [Oklab specification](https://bottosson.github.io/posts/oklab/). (`poster_review/measurements.json`)

| Palette | Simulated deficiency | A–B | A–C | B–C |
|---|---|---:|---:|---:|
| White | Deuteranopia | 28.56 | 10.20 | 22.43 |
| White | Protanopia | 23.08 | 21.04 | 22.24 |
| White | Tritanopia | 35.84 | 38.34 | 10.79 |
| Plum | Deuteranopia | 25.68 | **7.82** | 18.28 |
| Plum | Protanopia | 20.67 | 10.49 | 18.28 |
| Plum | Tritanopia | 32.80 | 33.14 | **3.88** |

**Two pairs fall below 10:** A–C on plum under deuteranopia and B–C on plum under tritanopia. Several others sit just above 10. Keep the fixed colors, but put A/B/C letters or corresponding shapes on the marks wherever powder identity matters. In P0 the count strip only shows A and B, so the two flagged pairs are more relevant to the three-feed icon than to reading that strip. P2’s small beads and pale or hatched fills are not covered by the solid-swatch test. (`poster_review/measurements.json`, `p0_pictograph_100dpi.png`, `p2_chemistry_100dpi.png`)

### Text contrast

| Text | Background | WCAG ratio |
|---|---|---:|
| `#191919` | `#ffffff` | 17.58:1 |
| `#666666` | `#ffffff` | 5.74:1 |
| `#ffffff` | `#31092d` | 17.39:1 |
| `#c9b8c7` | `#31092d` | 9.25:1 |
| `#fbe2a3` | `#31092d` | 13.67:1 |
| `#c9b8c7` | `#1d0519` | 10.26:1 |
| `#191919` | 20% `#ec4647` over white (≈ `#fbdada`) | 13.52:1 |

All seven exceed the [WCAG 2.2](https://www.w3.org/TR/WCAG22/#contrast-minimum) AA benchmark of 4.5:1 for normal text. That is a screen contrast benchmark, not a print-legibility verdict. One extra check matters for P3: white on the specified green C fill is **2.54:1**, below even the 3:1 large-text benchmark. Use dark letters at least on green, or dark letters on white with colored outlines for all three badges. (`poster_review/measurements.json`, `p3_design_100dpi.png`; `w3c2024wcag`)

### Card coverage

I counted pixels over the full 1,497 × 1,258 px of each white card. My working definition of ink is **at least one RGB channel ≤239** (16 levels away from white); everything else is counted as empty. The literal non-white column includes even one-level differences from white. (`poster_review/measurements.json`)

| Card | Ink | Empty | Literal non-white |
|---|---:|---:|---:|
| P1 · Price | 16.32% | 83.68% | 19.14% |
| P2 · Chemistry | **29.15%** | 70.85% | **31.62%** |
| P3 · Design | 26.37% | 73.63% | 30.38% |
| P4 · Workflow | **11.01%** | 88.99% | **16.09%** |

**P2 has the most coverage; P4 has the least.** Those extremes hold at thresholds of 1, 8 and 16 levels from white. At 32 levels P1 becomes the lightest, and at 64 levels P3 is heaviest and P2 lightest: the ribbons drive much of P2’s footprint, whereas the render drives P3’s darker coverage. P4 still asks the reader to switch among a comment, a render, three metrics and a timeline; white area is not a measure of reading effort. (`poster_review/measurements.json`, `p4_how_we_built_it_100dpi.png`)

### What I could read at 600 px

- **Immediate:** the entire billboard, from “Our generatively” to “go home at night”; the final phrase lands first. The BYU wordmark is also unmistakable.
- **Readable when I stopped and looked:** “By hand,” “With the doser,” “10 doses,” “24 doses,” and “The doser works the night shift”; the formal title and most of the four card headings; the large prices and P4’s “29,” “27,” and “12.5 h.” These are recoverable, not all part of the five-second takeaway.
- **Not reliably readable at a glance:** P0’s hour labels and qualification, P2’s axis and chain annotations, P3’s actuator labels, P4’s comment and timeline labels, and the source lines. The pictures and chart shapes survive better than their explanations. (`poster_review/poster_600px.png`)

I inspected the preview at native pixel size without zoom. The real poster at 3 m spans ~26° horizontally; a 600 px preview at 96 pixels per inch would match that angle at ~35 cm. Screen scaling, print, lighting and eyesight can all change the result. Legge & Bigelow (2011) relate fluent reading to angular letter size, not nominal point size alone, DOI [10.1167/11.5.8](https://doi.org/10.1167/11.5.8). This is one reviewer’s inspection, not a timed reader test.

## 2. Figure critique

**P0 · The overnight contrast works; the icon vocabulary doesn’t.** I expect a passerby to get “hand stops; machine continues” from the aligned rows, the top gap and the uninterrupted bottom row. I would not expect them to infer “one dose weighed by hand” from a mitten-like icon, or “one machine dose” from a colored dot, without the note. Use the **same dose mark** in both rows and let the row labels identify the method. Label the gap **“No doses”** and the continuing row **“Scheduled doses continue.”** Mark the panel **“Example schedule · not test data”** above the counts so 10 vs. 24 doesn’t look like a measured comparison; “Example: powders A and B” also resolves the apparent conflict with a three-powder device. Keep a simplified sleeper and moon: they communicate why overnight matters. The glow, repeated Zs and lab-prop detail are better candidates to cut; the illustration’s humor is not itself the problem. Harp & Mayer (1998) found that interesting but irrelevant details hurt recall and transfer in instructional passages; that’s a reason to trim distractions, not evidence that the sleeper fails on this poster. DOI [10.1037/0022-0663.90.3.414](https://doi.org/10.1037/0022-0663.90.3.414). (`p0_pictograph_100dpi.png`)

**P2 · Yes, use a horizontal chain, but explicitly link dose to block.** The existing figure asks a novice to read time left to right, interpret the height as cumulative mass, and then read the bead chain bottom to top even though “the chain” sits above it. The ribbons also make it easy to mistake the width of a filled region for something about dose duration. Put a two- or three-event time strip over a **left-to-right** chain labeled **“First block → next block.”** Link each dosing event to its lettered block with a short guide, bracket or numbered callout. Don’t align block widths to elapsed time: the hour is a wait, not a length of polymer. Teach sequential addition first; move “mixed block” and “bigger dose, longer block” to optional detail or cut them. For the heading, try **“With the right reaction, adding A then B can grow an A block followed by a B block.”** Indicate that this is an illustration and that a clean sequence assumes the earlier monomer is largely consumed before the next feed. Proto et al. (2010) give a chemistry example of block formation by sequential addition, not validation of this doser, DOI [10.1021/ma101246x](https://doi.org/10.1021/ma101246x). Keeping the links beside what they explain follows the spatial-contiguity principle reviewed by Ginns (2006), DOI [10.1016/j.learninstruc.2006.10.001](https://doi.org/10.1016/j.learninstruc.2006.10.001). (`p2_chemistry_100dpi.png`)

| Panel | One change I’d make |
|---|---|
| **P1 · Price receipts** | **Lead with the estimated $2,360 hardware cost against $75k–$300k for three selected commercial systems.** Keep “$860 parts + $1,500 balance” adjacent and say these are not equivalent-capability comparisons. Make the estimated total the headline, not the almost invisible fourth receipt. If the receipts stay, keep their baseline and scale common; don’t enlarge the short bar to make it visible. See Cleveland & McGill (1984) on graphical comparison, DOI [10.1080/01621459.1984.10478080](https://doi.org/10.1080/01621459.1984.10478080). (`p1_bottleneck_100dpi.png`) |
| **P3 · Design render** | **Put a direct “three feeds → one beaker → one balance” annotation on the render.** Keep A/B/C on the augers and put arrows and labels at the shared destination. Move the 1–2–3 actuator sequence out of the primary view. In the current image the two badge systems compete, and numbers on different assemblies can look like instructions to use three different feeds in sequence. Label it “Design render · not yet built.” (`p3_design_100dpi.png`) |
| **P4 · Agent workflow** | **Make the GitHub comment → first concept the hero.** Label the right-hand image “First design concept · 45 min,” so it cannot be confused with the 24-day design outcome or a built device. Drop the 29-dot strip unless its timing supports a specific takeaway, and subordinate the totals. If both 29 asks and 27 runs stay, explain what each counts; don’t let “12.5 h of agent time” imply human time saved. Change the “BUILD” pill to “DESIGN.” (`p4_how_we_built_it_100dpi.png`) |

**Across the grid:** The useful redundancy is **claim → human consequence → chemical reason**. The billboard says what the device is for; P0 shows what changes after the chemist leaves; P2 shows why order matters to the product. The waste is explaining “dose once, wait an hour” in multiple places and repeating the night-shift prose below a diagram that should already communicate it. Give each element one job. The grid physically reads **why → what for → how designed → what it is** in row-major order, but that order is not strongly signaled: the large hardware render can pull the eye to the bottom right before the workflow card. If the order matters, add small, consistently placed navigation labels above the full-sentence headings: **01 Cost · 02 Chemistry · 03 Design process · 04 Hardware**. The card headings already mostly make sentence-level claims, and the type looks visually consistent; I can’t verify a single family or exact point sizes from raster alone. Check the editable file, especially axis labels, timeline annotations and status lines. **“Not built or tested” is main copy, not a 24 pt source note.** (`poster_landscape_54x36in.png`, `p0_pictograph_100dpi.png`, `p1_bottleneck_100dpi.png`, `p2_chemistry_100dpi.png`, `p3_design_100dpi.png`, `p4_how_we_built_it_100dpi.png`)

### Five fixes, in priority order

1. **Billboard:** Replace the performance claim with “We designed a three-powder doser to take the night shift.” Put the unbuilt, untested status where the main claim is read, not in fine print.
2. **P0:** Use one dose mark in both rows, directly label the overnight gap and continuation, and make “Example schedule · not test data” prominent. Keep the sleeper as the payoff.
3. **P2:** Replace the staircase-to-vertical-chain mapping with a simple left-to-right dose strip and a directly linked, lettered chain. Teach A then B before explaining any exceptions.
4. **P3:** Directly label the three feeds, one beaker and one balance on the render; demote the actuator badges and fix the low-contrast C badge.
5. **P4:** Enlarge the comment-to-first-concept comparison, distinguish 45 minutes from the 24-day design process, and remove the dot strip unless it earns its space.

### Discretionary decisions

- I used solid-swatch Oklab × 100 and the requested <10 flag as a design diagnostic, not a color-accessibility pass/fail rule. For the tint I composited in encoded sRGB before computing relative luminance.
- I reported both literal non-white area and a near-white tolerance, because faint antialiasing and pale fills affect the ranking without necessarily affecting perceived crowding.
- I separated what drew my eye immediately from text I could recover by pausing. The downscale cannot establish what a first-time reader learns in five seconds; I’d test the revision by showing the printed poster briefly at 3 m and asking, without prompting, what the device is meant to do and whether it has been tested.
