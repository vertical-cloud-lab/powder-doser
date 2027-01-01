# campaign-records: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail: `numbers.csv` (80 rows). Scripts:
`recount_runs.py`, `check_inventory_table.py`, `recount_powder_table.py`,
`recount_mg_per_rev.py`.

None of these changes a conclusion.

## Mismatches and overstatements

1. **Run inventory gives 5 doses where 6 were attempted**
   (`paper/figures/data/run_inventory_table.tex:39`, calcium lactate, 9 Sep 22:52). The
   caption defines the column as doses attempted. The run JSON amendment says six doses ran;
   the sixth DOSE row was lost to USB serial corruption and rebuilt (about 164.5 mg,
   stalled). `doses_all.csv`, the protocol-records table (H: 84 records, 60 screened), the
   operator-table caption (137 doses) and the 14/30 and 18/30 totals all count six; the
   inventory column sums to 136. The 5 comes from `runs_all.csv` (`n_doses`).
2. **"A dash means not run"** (`paper/v2/tables/table_powders.tex:4`, barium chloride row at
   :14): barium chloride's 9 closed-loop doses were run on 10 Sep and excluded because the
   powder had caked.
3. **"The firmware's 137 requests to empty the cup"** (si.tex:729-730): 137 counts only the
   requests before doses; the table beside it also counts 57 protocol C requests (194 in
   all).
4. **Paths** (`protocol_records_table.tex:6`): the caption says the CSVs are in
   `paper/figures/`; they are in `paper/figures/data/` and
   `paper/figures/candidates/data/trials.csv`.
5. **Rounding.** "-110/+200 mesh ... about 75 and 150 um": 110 mesh is about 125-140 um.
   Barium chloride "caked after 3 weeks": the two runs are 20 days apart.

## Scripts

`paper/figures/data/build_operator_tasks.py` does not run from a clean export: by default it
reads the raw logs from branch `origin/claude/issue-116-20260915-1622`; with `--ref c51837e`
it exits because main's `data/battery/` also holds `afterflow-analysis/` and
`speed-analysis/`. Its committed outputs match the recounts.
`make_protocol_records_table.py` and `make_run_inventory.py` run from a clean export and
reproduce the committed tables byte for byte.

## Also noted (recorded as match)

- "poll 250 ms" in the protocol-records settings column is the firmware constant
  `SPEED_POLL_MS`, not a field of the raw records.
- The G row "3 doses; target 1000 mg" also covers two one-dose demonstration runs; the one on
  15 Sep targeted 0.5 g.
- Feed check "at least 30 of 37" holds as a lower bound; the run documents record a check for
  33 runs (`runs_all.csv` misses the nested verdicts of the three 21 Aug runs).

## Only in summary files (`operator_tasks.csv`, citing issue comments)

16 printed augers, 3 top-ups, 37 reported loads, 3 levellings, 4 skipped hand-turnings;
leftover powder at least 3 times, the broken beaker and 3 more vessels, the 50 and 70 min
drying delays; the blocked test auger (15 Sep), the hinge screw, the tap collar (19 Aug);
the balance off or in standby 3 times, Error 1 (19-20 Aug), powder under the dust plate; the
Pi power-cycle (7 Aug), 2 network drops, 9 status queries; 4 moves and 5 postponements (the
run records show only 2 location changes and 1 postponement); the two 1 Sep demonstration
doses (only in `doses_all.csv`); the open-bench location for 4-6 Aug (only in
`runs_all.csv`).

## Confirmed in detail

- Protocol records: A 19/0/19/152/112; B 19/0/19/57/42; C 19/0/19/342/252; D 19/0/19/57/42;
  E 19/0/19/592/448; F 11/0/0/0/0; G 12/7/19/53/39. H has 83 raw DOSE rows, 59 screened; the
  rebuilt calcium lactate dose makes 84 and 60.
- Operator table from the logs: 137 before-dose prompts (33 at block start, 104 between
  doses) and 57 protocol C tilts; 21 of 89 tares had not taken; two refused tares gave
  phantom doses of 7.5393 and 1.5410 g; 15 "tube empty?" prompts (8 logged, 7 rebuilt from
  the low-flow flags); 29 loads needed by the run order; tape on the outlet found on 5 Aug.
- Settings: the protocols table and the closed-loop settings match the META lines and phase
  headers (55 rpm, 0.12 g, 0.5 g, 50 mg, 45 deg steps, 1.5 s, 2 taps, +/-5 mg, up to ten
  5 deg nudges, the H hand-over caps, 200 cycles, the 5 x 0.25 s bracket). Protocol D poll
  0.29-0.39 s in practice.
- 3 runs survive only as run JSON; all runs had `attended=0`; all 37 inventory rows match the
  folders apart from item 1; every data-availability path exists; the v1.0.0 tag is present.

## Counts

80 rows: 58 match, 2 rounding, 2 mismatch, 2 overstatement, 10 summary-only, 0 untraceable,
6 not-checked. Not checked: the 900 s limit and "three tap cycles in a row" rule; the Safety
statements and PLA; the 496 sessions and the rest of the Acknowledgements; protocol D's
15-54% over-rotation; powder suppliers (the paper names none).
