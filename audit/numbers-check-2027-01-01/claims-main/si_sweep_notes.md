# si.tex part-B sweep: mismatches and overstatements (fork notes)

Scripts (run from repo root): `si_keyword_scan.py` (flagged lines -> `si_keyword_hits.txt`),
`si_closedloop_parse.py` (raw serial logs -> `si_raw_doses.csv`, `si_noise_after_actuation.csv`),
`si_stepped_raw.py` (per-trial CSVs -> `si_stepped_raw.csv`), `si_misc_checks.py`, `si_write_sweep.py`.
None changes a conclusion; all are wording or definition issues.

1. **si.tex:662-663 and 669-671 (Fig. S bench caption): noise floor definition (mismatch, wording).**
   Paper: the spread (max - min) of "eight readings" with nothing moving was 0.0 mg up to 12 Aug, then
   0.0-88 mg, and over 30 mg on four of eight runs. The eight *readings* (`after_g` of protocol A) give
   0.0 mg, then 0.0-30.3 mg, over 30 mg on one run. The paper's numbers come back only as the spread of
   the eight *after-minus-before changes* (`delta_g`): 33.9, 65.5, 57.1, 88.2, 0.0, 0.0, 10.5, 9.4 mg.
   Source: `CSV,A,...` lines in `data/battery/2026082*/raw_serial_*.log` and the same rows in
   `trials_*.csv`. Suggested: "the spread (maximum minus minimum) of the changes over eight holds with
   nothing moving". main.tex:279 ("eight successive readings varied by ... up to 88 mg") uses the same
   wording. Its "standard deviation 29 and 20 mg" for AlSi10Mg and coarse Si in the Fig. 6 caption is
   likewise the SD of `delta_g` (28.9 and 20.2 mg). Passed to the parent.

2. **si.tex:972-973: "each element of the equimolar blend stays within one atomic percent in 97% of
   simulated blends" (overstatement, wording).** 97% is the chance that any *one* element stays within
   1 at% (96.9%). The chance that all five do in the same blend is 84.4% (my Monte Carlo, and
   `p_all_within_1pt_uniform` in `paper/figures/data/composition_error.csv`). Suggested: "any one element
   stays within one atomic percent in 97% of simulated blends, and all five together in 84%."

3. **si.tex:867 (Table S steppedsupp), barium chloride: "the powder had caked" (overstatement, cause).**
   The ~113 revolutions hold: 53.7 in the four trials, 36.7 in the priming spin and 22 in the flow probe.
   The cause was not established. The November run README
   (`data/stepped-tilt-trials/barium-chloride/2026-11-20_*/README.md`) lists "caked or bridged", a
   plugged outlet and an unknown fill as open questions needing a bench check. The only diagnosis is the
   10 September run's verdict `arching` with the note "caked hygroscopic BaCl2"
   (`data/battery/20260910T170858Z_barium-chloride/run_barium-chloride.json`), which is an inference.
   Suggested: "probably caked (in September it arched over the auger intake); the tube was not
   inspected". main.tex:347 and 373 ("had absorbed moisture and caked") say the same. Passed to the parent.

4. **si.tex:699-701: "so on noisy runs the recorded masses lean high" (overstatement, minor).** This is
   a plausible consequence of stopping at the first reading inside the band, but no true delivered mass
   was measured. In the AlSi10Mg 200 mg trace, 58 tap readings of 139.5-190.9 mg are followed by a stop
   at 199.4 mg. Suggested: "would tend to lean high".

Minor (rounding or definition, no change to text needed):
- si.tex:685: my robust SDs are 0.15-0.96 mg in round 1 and 5.2-17.1 mg in round 2. The published values
  are 0.89 and up to 18.7 mg, because their definition counts one more difference per dose.
- si.tex:756: the last step is 45.7 mg (7.7-101.8 mg). The 100 mg end depends on whether it is taken
  from the phase start or from the previous poll.
- si.tex:786: the medians are 52.5 and 151.5 s, reported as 52 and 152 s (round half to even).
- si.tex:174: the 27 s median for salt is the controller's `dose_s` from `trials_summary.csv`. The
  per-trial frames give 22 s from the first actuated frame to the post-roll.
