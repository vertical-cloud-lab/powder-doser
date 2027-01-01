# balance-noise: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail and suggested wording: `numbers.csv`.

## Mismatches and overstatements, most serious first

1. **Bench-noise floor computed from the wrong quantity.** si.tex:662-663, the bench-noise
   figure caption (si.tex:669-672), main.tex:279 and main.tex:413. The paper says the eight
   protocol-A readings spread by up to 88 mg from 20 Aug, over 30 mg on four of eight runs.
   `paper/figures/make_data_figures.py:447-452` plots the range of the eight drift-corrected
   *changes* between readings. The readings themselves spread 0.0-30.3 mg and exceed 30 mg
   on one run. For 21 Aug AlSi10Mg the readings span 20.3 mg, the changes 88.2 mg. "Much
   noisier from 20 August" still holds.
2. **Cause of the post-actuation noise not isolated** (si.tex:689-691, main.tex:385). The
   firmware taps twice before the first tap-phase reading, so "lowering the tube ... alone"
   is not what was measured. Signed medians: -15.9, -11.0, -4.6, +6.7, +8.9 mg; the two
   positive ones fit powder from the taps. The 15 Sep tests in `data/balance-noise/` (taps
   and tilts swung the reading by 57 mg before the balance fix, within 0.2 mg after) are not
   mentioned, so "isolating the balance from the doser's motion" is not supported as stated.
3. **main.tex:314**, taps "could be resolved only on the quieter runs": sodium sulfate's
   9.3 +/- 2.8 mg tap is shown as resolved on a run whose noise SD was 24 mg.
4. **si.tex:621-622**: italics do not mean "within the balance noise". They mark taps not
   resolved or whose run failed screening. Sodium sulfate is not italic; the CMC and
   rice-flour taps are italic on runs with a 0.0 mg floor.
5. **Post-actuation noise definition** (si.tex:679-686, main.tex:385) says consecutive
   tap-phase readings; the published values also include the step from the last fine
   reading. By the stated definition: at most 0.96 mg (not 0.9) and 5-17 mg (not 5-19).
   The pass/fail table is unaffected either way.
6. **Minor wording.** "Most single taps read 0.0-0.1 mg" is not true for fine silicon (3 of
   8). The 11 Aug run's tilt servos had failed, so the holds covered three tilts on 10 runs,
   not 11. Fumed silica's single revolutions (-15.5 to +28.3 mg) fall outside its own run's
   protocol-A floor. In the first round, bulk-phase polls used readings the balance flagged
   unstable (contrary to main.tex:416). One of the 19 bulk spins started 20.7 mg below zero.

## Matched

All four rows of the post-actuation pass/fail table and the SI counts drawn from it; the
0.0 mg floor up to 12 Aug; 33/33 holds at 0.0 mg; SDs 29 and 20 mg; the tap means; at-rest
scatter <= 0.4 mg; 19 of 60 spins; the settle and bracket settings; 0.1 mg readability.

## Summary-only

- Fumed silica "350 revolutions, net 0.6 mg": only in a preflight JSON, whose stages sum to
  -7.8 mg by this auditor's reading.
- Stepped-tilt +/-1 mg counts match `trials.csv`; not re-derived here from per-trial logs.

## Missing inputs

The 21 Aug AlSi10Mg raw log (source of "88 mg" and "SD 29 mg") is not committed, nor are
the logs for two brown-rice-flour runs (run JSONs only).

## Counts

46 rows: 23 match, 0 rounding, 10 mismatch, 7 overstatement, 2 summary-only, 0 untraceable,
4 not-checked. Not checked: the "lean high" bias; whether the stability gate could detect
the noise; the open-loop "measurable" calls; the stepped-tilt logging rate; whether +/-1 mg
is resolvable against November's noise.
