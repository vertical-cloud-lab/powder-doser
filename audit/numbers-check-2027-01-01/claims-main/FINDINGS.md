# claims-main: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail: `numbers.csv` (M = main.tex, S = si.tex);
the si.tex sweep's notes are in `si_sweep_notes.md`. Scripts: `closed_loop_raw.py`,
`stepped_raw.py`, `protocolA_raw.py`, `fig4_dose_check.py`, `write_numbers.py`; the GitHub
comments used are saved as `gh_comment_*.json`.

No number in the abstract or conclusions is wrong. The problems are one definition mismatch,
one gap in the released data, and sentences worded more strongly than the data allow.

## Mismatch

1. **main.tex:279, si.tex:662-671, bench-noise figure**: eight idle readings varied by "up to
   88 mg", over 30 mg on 4 of 8 runs. 88.2 mg is the range of the eight before-to-after
   changes; the readings themselves spanned at most 75.9 mg (all 16) or 30.3 mg (the eight
   "after" readings). Cause: `paper/figures/make_data_figures.py:441-452`, whose docstring
   says "eight readings" but whose code takes `delta_g.max() - delta_g.min()`. Conclusion
   unchanged.

## Overstatements

2. **main.tex:328, 347, 373; si.tex:867**: barium chloride "absorbed moisture and caked" is
   stated as fact. September's record is an inferred QC verdict ("arched ... caked
   hygroscopic"); in November the tube had just been refilled, and its README lists the cause
   as open. Moisture was never measured.
3. **main.tex:323, 427**: "the 1 g doses were the most reliable" and "only ... 18 of 30".
   Pooled, 200 mg passed 60% against 62% at 1 g. The ordering holds only on the same seven
   powders (24/24, 15/21, 11/21). The abstract's wording is fine.
4. **Fig. 4a / main.tex:252, 257, 378, 427**: times and numbers match (request 22:36:30Z,
   reply updated 22:53:27Z, 314.5 s, 7.99277 g). But the dose record is only on branch
   `claude/issue-164-20260922-1928` (77b00e0), not in main or the v1.0.0 release; nothing in
   PR #166 says the dose went into an atomizer charge, and the agent warned the cup may
   already hold about 21 g of salt; the dose's tap phase ran at 15 deg, not "level"; its
   settings are not in the Experimental section.
5. **main.tex:334**: the research powders "were the most accurate" because all nine 1 g doses
   were within 10 mg; salt's six were too (max 8.8 mg).
6. **main.tex:427**: "the seven fastest-flowing powders dosed" should say "with valid doses":
   barium chloride (185 mg/rev) was dosed nine times.
7. **main.tex:385**: "three of 13 conveyed no measurable amount" needs "in single
   revolutions". Fine silicon gained 44 mg under continuous rotation by this auditor's count;
   main.tex:318 says 52 mg (not reconciled here).
8. **si.tex:972**: 97% is the rate for any one element; all five stay within 1 at% together
   in only 84.4% of blends.
9. **si.tex:699-701**: "masses lean high" was never measured.

## Untraceable

The atomizer-charge purpose of the AlSi10Mg dose. The Fig. 5d date (17 Nov) is only the
posting date.

## Summary-only

- "Under $200": the BOM items sum to $185.90; if the servo row's $24 is per servo, $209.90.
- The commercial prices come from the bib entries only.
- Al 4047 "within 2.5 mg" from `charges.csv`; the 8 g charge re-sums to 8.0010 g, but the
  trial JSONs are only on branches.
- The 231 mg/rev top of the range comes from a run JSON whose raw log is not in the repo.

## Confirmed from raw logs

24/39, 18/30, 14/30, the 7 powders, 87/103, 20/20, 11, 103 (116), 5-19 mg noise on 5 of 10
runs, 1 of 14 passes, rest scatter 0.37 mg, 33 holds at 0.0 mg, 183 design-log entries, the
Fig. 5d labels and the auger volumes.

## Counts

133 rows (106 checked): 74 match, 4 rounding, 3 mismatch, 12 overstatement, 9 summary-only,
4 untraceable, 27 not-checked. Not done: literature numbers, the glove-box trial, the AI-tool
dates, and the between-powder ratios that belong to the other auditors.
