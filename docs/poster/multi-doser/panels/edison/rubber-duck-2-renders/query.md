You are a critical reviewer ("rubber duck") of a research poster's figures. Six PNG files are attached:

- poster_landscape_54x36in.png: the whole poster, 54 x 36 in landscape, rendered at 44 px per inch.
- p0_pictograph_100dpi.png: the pictograph at the bottom of the dark (plum) left column, 17.76 x 15.59 in.
- p1_bottleneck_100dpi.png, p2_chemistry_100dpi.png, p3_design_100dpi.png, p4_how_we_built_it_100dpi.png:
  the four cards of the 2 x 2 grid on the right, each 14.97 x 12.59 in. The four card files are rendered at
  100 px per inch, so 1 pt of type is 1.39 px.

The poster is a #betterposter (Mike Morrison's billboard layout) for a general engineering and chemistry
audience at a university research conference. Main finding (left column): "Our generatively prototyped
multi-doser keeps adding three powders to a reaction on schedule, so chemists can go home at night". The
work is a low-cost, open-hardware, three-auger powder doser (about $860 of parts plus a $1,500 balance),
designed with AI agents (Claude) prompted from GitHub comments, for a polymer chemist who wants to make
block copolymers by dosing solid monomers on a schedule ("dose once, then wait an hour, then dose the other").
The doser is designed but not yet built. The dosing scenarios drawn are illustrations, not data.

The designers followed: Jean-luc Doumont's three laws (adapt to your audience, maximize the signal-to-noise
ratio, use effective redundancy) and his advice that headings be full-sentence messages; #betterposter v1
(one main finding in plain language, the ammo bar for details) and v2 ("challenge mode": a five-second read,
a notional key image, trigger an emotion, surprise and delight that carries the finding); type at 28 pt or
more except 24 pt source lines; one font family; three fixed powder colours (A red #ec4647, B blue #257de0,
C green #00b894 on white; #eb6263, #338ced, #00a888 on the plum #31092d); direct labels instead of legends.

Please do both of these.

1. MEASURE (write and run code on the attached images):
   a. Simulate deuteranopia, protanopia and tritanopia (e.g. Machado et al. 2009 matrices) for the three powder
      colours on white and on plum, and report the CIEDE2000 (or OKLab x 100) distance for each pair under each
      deficiency. Flag any pair under 10.
   b. WCAG contrast ratios for these text colours on their backgrounds: #191919 and #666666 on #ffffff;
      #ffffff, #c9b8c7 and #fbe2a3 on #31092d; #c9b8c7 on #1d0519; #191919 on a 20 % tint of #ec4647 over white.
   c. From the card PNGs, estimate the share of each card's area that is ink (non-white) versus empty, and say
      which card is most and least crowded.
   d. Downscale the full-poster PNG to how it looks from 3 m (about what a 600 px wide image shows) and report
      which words are still legible there.

2. CRITIQUE, citing published evidence where you can (authors, year, DOI):
   a. P0 (pictograph): does it carry "by hand, dosing stops when the chemist goes home; the doser keeps going
      overnight" in five seconds? Are glove icons (a dose weighed by hand) versus dots (a dose by the doser)
      understood without the fine print? Is anything there a seductive detail?
   b. P2 (chemistry): the staircase of grams added versus hours, whose risers feed coloured ribbons into a
      vertical bead chain on the right. Will non-chemists see "the order of the doses becomes the order along
      the chain"? Would a horizontal chain under the time axis read better?
   c. P1 (price receipts), P3 (render with A/B/C and 1-2-3 badges), P4 (a GitHub comment, the agent's result
      45 minutes later, three numbers, and a dot timeline of 29 asks): what is the one change that would
      improve each?
   d. Across the poster: is there redundancy that helps (effective redundancy) versus repetition that wastes
      space (P0, P2 and the billboard all touch the dosing schedule)? Is the reading order of the 2 x 2 grid
      (why, what for, how, what) clear?
   e. List the five most important concrete fixes, most important first, each with the panel and what to
      change.
