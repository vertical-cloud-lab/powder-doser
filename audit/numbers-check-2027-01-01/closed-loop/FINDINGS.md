# closed-loop: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail: `numbers.csv` (376 rows; key rows carry
severity and suggested wording). Scripts: `recompute_closed_loop.py` (from the raw serial
logs), `compare_tables.py`, `noise_margin_check.py`.

All dose counts, errors, SDs, pass counts, firmware labels, exclusions and times reproduce
from the raw serial logs, except one median time (item 2): Table 2, both SI tables, Table 1's
closed-loop columns, the abstract and the conclusions.

## Mismatches and overstatements, most serious first

1. **Overstatement, main.tex:416**: every round-2 set of doses waited for the balance check,
   and failures were postponed. The sodium sulfate run (20260910T133932Z) went ahead "per
   operator directive" at 5.4-6.1 mg against the 5 mg gate; the valid CMC run
   (20260908T194201Z) notes "Proceeding per operator instruction" at -11.4 mg/min drift.
   15 valid doses come from these two runs.
2. **Mismatch, `dose_summary_table.tex`:24**: calcium lactate 200 mg median time 464 s is the
   median of the two logged doses only. The third, reconstructed dose was still running at
   551 s when the log broke, so the median is 551-707 s.
3. **Mismatch, main.tex:416**: the balance stopped reporting stability "after the move to a
   second fume hood". The records place that failure on 3 September, in the first (shared)
   hood, before the move.
4. **Mismatch, `table_powders.tex`:4 caption**: "out of the number run" and "a dash means not
   run" are wrong. The denominators are valid doses (NaCl 1 g: 6 valid of 7 run; AlSi10Mg 3
   of 6; brown rice flour 3 of 9). Barium chloride was run 9 times and all 9 were excluded.
5. **Minor overstatement, main.tex:323**: bench noise kept the research powders from their
   first-round 1 g doses. Barium chloride's first-round run was on a quiet bench and did not
   request the 1 g doses; fine silicon already had first-round 1 g doses.
6. **Minor overstatement, main.tex:336 and si.tex:762**: "a fraction of a milligram below
   zero" started the spin in 18 of the 19 cases; the other (calcium lactate, 50 mg, dose 1)
   started at -20.7 mg after a failed tare. The 19-of-60 count and the 103 mg maximum match.

## Rounding and definitions

- The 50 mg median time is 52.5 s, printed 52 s (round half to even): main.tex:338,
  `table_closed_loop.tex`:10, si.tex:380 and 788.
- "30 mg against 2 mg" per 45 deg turn is a median of per-dose medians; over every single
  turn it is 22 and 1.5 mg.

## Summary-only

The two 2 g salt demonstration doses of 1 September, counted in the 139 attempts, exist only
in `doses_all.csv` (raw files noted as "Pi-only"), and fall before the stated 3-15 September
round.

## Scripts

- `build_closed_loop_doses.py` crashes when pointed at the current commit (IndexError at line
  362); with its pinned default ref it reproduces `doses_all.csv` exactly.
- `build_dose_accounting.py`, `make_results_figures.py`, `make_data_figures.py` and
  `build_dose_traces.py` reproduce their committed outputs exactly (run in /tmp).

## Counts

376 rows: 358 match, 4 rounding, 3 mismatch, 4 overstatement, 1 summary-only, 0 untraceable,
6 not-checked (the composition-error figures at main.tex:323, the claims that the limits were
fixed before testing and that no outcome was used to retune, and three cause statements that
are interpretation).
