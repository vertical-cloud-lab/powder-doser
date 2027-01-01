# alloy-composition: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail and suggested wording: `numbers.csv` (158
rows). Scripts: `recompute_composition_error.py`, `table_cells.py`, `recompute_al4047.py`,
`build_numbers_csv.py`.

The raw Al 4047 and AlSi10Mg 8 g records are not on `main` or in the v1.0.0 release. They
are on two unmerged branches (claude/issue-164-20260922-1928 at `1eafcdf`/`77b00e0`, and
claude/issue-186-20261021-0134 at `057ad4b`), and the scripts read them with `git show`.
Three read-only GitHub reads (issue #117, PR #131, PR #166) were used for the glove-box and
request/reply facts, which no committed file holds.

## 1. Mismatches and overstatements, most serious first

1.1 **15 wt% cup depends on an unverified 76.5 mg** (main.tex:378, :427; si.tex:931-932,
:941). 42.5053 - 37.2151 + 0.0765 + 1.2009 = 6.5676 g against a target of 6.56737 g. The
0.0765 g is a reading taken before the last dose over the operator's zero (0.0760 / 0.0764 /
0.0765 g in `serial_readback_20261020d.log`). The source README says that if this was not
powder in the cup, the cup holds 6.4911 g (-76.3 mg, 14.85 wt%); the check weighing it asked
for (43.7827 g expected) is not recorded. The balance's running sum had also exceeded the
operator's weighing by 21.8 mg. Suggested: state the assumption, or record and cite the
check weighing.

1.2 **"Each container was filled by a sequence of closed-loop doses"** (main.tex:378). The
count of 10 is right, but in the 7.5 wt% cup the closed-loop doses gave 0.2140 g (7.0%); the
stepwise reverse dose gave 2.8192 g (92.6%), and 0.0103 g leaked in at fitting. Suggested:
"Three closed-loop doses filled the 8 g charge. In the cups the doses stalled, and most of
the 7.5 wt% cup (2.82 of 3.04 g) came from a stepwise reverse dose run by the agent."

1.3 **Data availability** (main.tex:456). `v1.0.0` (0c5f113) and `main` contain only
`paper/v2/data/al4047/{README,charges,trials}`. The serial logs, trial JSONs, readback logs
and `data/opt/production-alsi10mg/` exist only on the unmerged branches above. Suggested:
merge them into `main` before the next release, or say where they are.

1.4 **Reversing "is a simple, effective way to clear an outlet"** (main.tex:378). 12.75
reverse turns freed the outlet on 20 Oct at 02:36 UTC; that evening 50 reverse turns fed
6.5 mg per turn (median 3 mg per half turn; `unclog_dose_20261020c.out`) and a person then
cleared the auger. Suggested: "cleared the first blockage but not the second".

1.5 **main.tex:323, "aluminium-rich blends ... near 0.4 at% even in the worst case"**: true
for Al-5Mn-2Cr-2Zr-0.5Ti (0.398-0.413 at%); Al-24Si-0.1Mg, also in the SI table, is 1.55 at%.

1.6 **si.tex:972-974, "97% of simulated blends"**: per element 96.8-96.9%; all five together
84.4% (200k draws).

1.7 **Experimental "Atomizer doses"** (main.tex:420) describes one dose's settings as all of
them: 3e7490c2 and de4dd913 used the three-phase controller; b13e5997 and f6a3403f ran at 60
and 75 deg, 109 rpm, 3.5 and 4.2 taps/s; the taper was 100 mg only for 56a01060, b13e5997 and
f6a3403f, the other five used 0.5 g, down to 15 rpm; tau = 0.8338 s was fitted on salt.

1.8 **"60-80 mg per turn in either direction"** (main.tex:378, si.tex:896): the A/B test gave
50.4, 61.2, 61.2 and 68.0 mg per turn; 82.7 right after freeing; the stepwise dose a median of
100. Suggested "about 50-70".

1.9 **si.tex:914, de4dd913 "bulk fed 11-17 mg/s"**: 60 s windows give 8.6-16.0 mg/s, 11.4
overall.

1.10 **si.tex:914, "let nothing through"**: the fine phase added +3.5 mg and the tap phase
+13.5 mg (+17.6 mg by the readback).

1.11 **si.tex:919, "reversing at 0 deg then added 0.4302 g"**: 0.3286 g came from reverse
turns; 0.1007 g from forward turns and rocking at 0 deg and forward turns at 25-30 deg.

1.12 **Trivial.** si.tex:881 "of the cup and its plug" should be "of the filled cup"; the
"Al-24Si-0.1Mg" label is Al-24.46Si-0.135Mg by the recipe used (error columns change by
< 0.01 at%); main.tex:380 "GitHub issue" was pull request #131; si.tex:913 "100 s into the
bulk phase" is 100 s into the dose (about 94 s into bulk); si.tex:905 "Delivered" mixes the
firmware's final reading with later stable reads (d737cec5 differs by 6.7 mg).

## 2. Could not trace to raw records

- Untraceable: "the atomizer then turned [the charge] into new powder" (main.tex:378): no
  atomizer record in this repository. "23.6-24.8 wt% Si" (si.tex:985-986): no committed
  supplier ranges (Si purity 98-99.5% with AlSi10Mg at 9-11% Si reproduces 23.64-24.77).
- Summary-only (source READMEs or GitHub threads only): operator masses (32.5074 g cup,
  4.995 g computed plug, 0.0103 g leak, 37.2151 g and 42.5053 g); the Al 4047 powder's origin
  in the atomizer; all glove-box facts (24 July; 0.9012 + 0.0944 = 0.9956 g, -4.4 mg; PR #131
  agent reply; norbornene and AIBN; static; loosened nuts; issue #117, DESIGN-LOG e112-e113).

## 3. Scripts and inputs

- No script builds `paper/v2/data/al4047/*.csv` or the two Al 4047 SI tables; they were
  hand-assembled in commit 4012927.
- `composition_error.py` runs (about 1 s, seeded) and reproduces its outputs exactly from a
  clean export; independent code matches all 63 table cells and the SI text. The AlSi10Mg
  chemistry and the mass-to-measured-RMS mapping it uses are stated only in the script.

## 4. Matches

AlSi10Mg dose 7.99277 g in 314.54 s (request 22:36:30, reply completed 22:53:27 UTC); every
aim, delivered mass, status and time in both Al 4047 tables; container totals 8.0010, 3.0432
(target 3.04074) and 6.5676 (target 6.56737) g; the composition-error table.

## 5. Counts

158 rows: 126 match (63 of them table cells), 1 rounding, 8 mismatch, 10 overstatement, 9
summary-only, 2 untraceable, 2 not-checked (the two literature claims of 5-10 at% shifts in
directed energy deposition).
