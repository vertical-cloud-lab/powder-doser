# stepped-tilt: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail (with suggested wording in `notes`):
`numbers.csv` (134 rows). Scripts: `recompute_stepped_tilt.py` (from the raw session logs),
`make_numbers_csv.py`; output `trials_recomputed.csv`.

Recomputed from the raw session logs before opening the paper's scripts; the numbers match
the Pico's own per-trial records and the per-trial trace CSVs exactly. The paper's gawk
steps, re-run in a clean export, reproduce its CSVs byte for byte. All of these hold: 116
trials and 103 doses, 87 within +/-5% and 19 within +/-1 mg, every row of both tables, the
AlSi10Mg claims (20/20, 11, +0.7 mg, 47 s), 43 fine-ended doses (41 above target), 28-40 mg
afterflow, 0.36 vs 0.09-0.17 g/s, 1.7 mg per tap cycle, 17 development trials, 24 doses in a
row, and about 113 revolutions for barium chloride.

## Overstatements and untraced claims

1. **main.tex:373, si.tex:845**: "doses that ended in the tap phase were accurate" holds for
   +/-1 mg only on AlSi10Mg (9 of 11); the other powders' tap-ended doses managed 4 of 26
   (salt 0 of 10). All 37 were within +/-5%.
2. **main.tex:373, si.tex:833-837**: "the state of the tube matters as much as the settings"
   is not supported: taps, speed and tube handling changed together, and the run's README
   says it cannot separate them and the tube may have been refilled. "Partly emptied" cannot
   be traced.
3. **main.tex:347 and 373, si.tex:867**: barium chloride "absorbed moisture and caked" was not
   observed in November; the only caking record is from September, and the November README
   lists the cause as still to be checked. The 113 revolutions include 59 from a priming spin
   and a flow probe, not the trials.
4. **si.tex:829**: "plugged at 60-40 deg ... without delivering" is wrong for one of the four
   trials, which delivered 0.568 g, mostly at 50 and 45 deg.
5. **Wording.** The "8 s without 2 mg" stall rule is the bulk phase's only (main.tex:418,
   si.tex:821). "Only the target ... changed" leaves out the time budget and priming rule
   (si.tex:824). The axis is not linear within +/-1 mg (main.tex:369). `build.sh` does not
   build the table (si.tex:851).

## Mismatches and rounding

- Readings per second (main.tex:418, si.tex:810): "about 9-10" is high; measured 7.7-9.2,
  median 8.8.
- Calcium lactate median (main.tex:373): "47 mg" is double-rounded; the median is exactly
  46.45 mg, so 46 (the table's +46.5 is right).
- Salt median (main.tex:358): exactly 7.35 mg; the paper prints +7.3, the data README +7.4.

## Caveat (correct by the paper's own definition)

The single sodium sulfate dose "within +/-1 mg" (trial 3) was read with the tube still at
40 deg, which reads 0.9-2.3 mg high. The controller itself read +1.5 mg, and the 0 deg
reading gives -2.0 mg, so by the controller's band the total would be 18. The caption's
"every dose above -1 mg" also rests on this reading.

## Counts

134 rows: 115 match, 2 rounding, 2 mismatch, 9 overstatement, 0 summary-only, 5 untraceable,
1 not-checked (the figure's row order, whose protocol C values are outside this scope).
pdflatex is not installed, so the figure PDF was not rebuilt or inspected.
