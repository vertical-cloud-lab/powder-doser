# open-loop: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail: `numbers.csv` (163 rows). Scripts:
`oltools.py`, `recompute.py`, `write_numbers_csv.py`.

Method: rawest sources are the raw serial logs in `data/battery/<run>/`; for the two
representative runs with no raw log (AlSi10Mg 21 Aug, brown rice flour 5 Aug) the trials
arrays in their run JSON. Own calculation (`recompute.py`) before reading any paper script.
The paper's inputs (`paper/figures/candidates/data/*.csv`) match the raw logs row for row
(1200 trials, 1368 polls), so no input is stale. Every per-powder number in the SI open-loop
table and Table 1 reproduces.

## Mismatches and overstatements, most serious first

1. **Sodium sulfate's tap shown as a measurement although inside its run's noise**
   (si.tex:630, Fig. 6b at main.tex:310, main.tex:314): 9.3 +/- 2.8 mg, not italic, drawn as
   a bar. That run's noise with nothing moving was SD 24 mg, and its own run notes say the tap
   "is not resolved above the block A no-actuation baseline". Contradicts the SI italics rule,
   Fig. 6b's reason for leaving out AlSi10Mg and coarse silicon (noise 29 and 20 mg), and
   "resolved only on the quieter runs". Suggested: italicise it and label it in Fig. 6b "not
   resolved: balance noise 24 mg", or drop "only" from main.tex:314.
2. **SI italics rule in the caption is not the one applied** (si.tex:621): CMC, both rice
   flours and fine silicon are italic because the mean is under twice its standard error,
   not because of balance noise (their runs' noise was 0.0 mg). Suggested caption: "italics =
   not resolved (mean <= 2 SE); dagger = failed screening".
3. **The 70/20/4/6 variance split is not "across all measured revolutions"** (main.tex:303):
   it reproduces only if the 38 of 234 revolutions with zero or negative readings are dropped
   and fumed silica's positive noise readings kept. Ten conveying powders only: 65/27/4/4. All
   234 kept with a 0.1 mg floor: 83/6/3/8. "Powder dominates" holds in every variant; the
   tilt share does not. With one run per powder, run-to-run spread counts as "powder" (salt
   gave 17, 175 and 146 mg/rev on 6, 12 and 21 Aug).
4. **Salt's tap comes from a different run** (si.tex:615, main.tex:413): revolutions from
   21 Aug, tap (0.9 mg) from 12 Aug, so "one run per powder" is wrong for salt, and
   main.tex:314's 0.6% mixes two runs (0.52% within one run). Suggested: "for the NaCl tap,
   the 12 August run, the newest in which the tap was resolved".
5. **"Three delivered nothing measurable" needs "per revolution"** (main.tex:310, 385, 427):
   fine silicon delivered 52 mg under continuous rotation on a quiet run.
6. **"Eight readings varied by up to 88 mg"** (main.tex:279, si.tex:662): 88 mg is the spread
   of the changes between readings; the readings themselves spread at most 30 mg. Suggested:
   "successive readings changed by ...". The counts hold either way: 0.0 mg on all 11 runs to
   12 Aug, over 30 mg on 4 of the 8 later runs (changes).
7. **"Most single taps read 0.0-0.1 mg" is false for fine silicon** (main.tex:310): only 3 of
   8 did; its taps ranged from -0.2 to 2.5 mg.
8. **"Surges of about 200 mg"** (main.tex:310): AlSi10Mg's are about 250 mg and NaCl's about
   170 mg; the 4 s period is correct.
9. **Minor overstatements.** "AlSi10Mg ... fastest" (main.tex:318, table_powders.tex:10): 231
   +/- 13 is not separable from coarse silicon (211 +/- 6) or sodium sulfate (208 +/- 13), and
   sodium sulfate delivered more in protocol D at 15 and 90 rpm. "About 2 min" for protocol C
   (main.tex:432): 132-133 s on 4-6 Aug, 235-377 s on 20-21 Aug. "33 holds covering all three
   tilts" (main.tex:316): on the 11 Aug servo-fault run, its 3 holds were all at 0 deg.
10. **Rounding:** sodium alginate "15 times" is 14.49, i.e. 14 (main.tex:316).

## Not traceable to raw records

- Fumed silica long spin ("350 revolutions, net 0.6 mg, at most 0.25 mg per revolution",
  main.tex:318 and 413): only stage totals in a preflight JSON; the sums reproduce by this
  auditor's reading, but the 0.25 bound has no recorded derivation, and one stage alone gave
  0.259 mg per revolution.
- "CMC charges electrostatically": QC verdict only.
- Bench or fume-hood location by date: run notes only.

## Scripts

- `eda_dose_rate.py` (run from a clean export) reproduces 3.94 s and alpha = 0.78. The period
  3.939 s is the average of two lags (3.860 and 4.018 s) on the 0.29-0.39 s poll grid; other
  reasonable variants give 3.83-3.98 s, so "3.94 against 4.00 s" is more precise than the
  data support. The alpha median is over 11 powders (0.784), not the "ten" in the text (ten
  give 0.782); both print as 0.78.
- `make_results_figures.py` read (not run) to explain its rules (italics, which run is used,
  the noise label).
- The SI table rows are an exact hand copy of `paper/v2/tables/table_open_loop.tex`.

## Counts

163 rows: 134 match, 2 rounding, 13 mismatch, 9 overstatement, 3 summary-only, 0
untraceable, 2 not-checked (Table 1's closed-loop columns, out of scope; some auger-table
items: volumes, the tested auger's flight pitch and thickness, the tested pinion, the AI
flight extent). The auger table's tube length, diameters, gear position and tip diameter,
core length, cap size and thread match the STL and SCAD files.
