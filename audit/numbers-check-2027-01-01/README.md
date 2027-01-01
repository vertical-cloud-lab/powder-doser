# Numbers check of the hardware paper, 1 Jan 2027

A check of every measured or calculated number in `paper/main.tex` and `paper/si.tex`
(and the tables they `\input`) at `main` = `c51837e`, recomputed from the rawest record in
`data/` (per-run logs and balance traces) where one exists. Requested in
[issue #239](https://github.com/vertical-cloud-lab/powder-doser/issues/239). Nothing under
`paper/` or `data/` was changed: this folder only reports.

Each subfolder was done by a separate auditor, blind to the others' results. Each wrote its
own calculation from the definition in the text or caption before reading the script that
made the published figure or table, then compared the two.

| Folder | Scope |
|---|---|
| `closed-loop/` | Closed-loop doses at three targets (protocols G, H): counts, errors, times, exclusions |
| `open-loop/` | Open-loop delivery per revolution and per tap (protocols A-F), auger geometry |
| `balance-noise/` | Bench and post-actuation balance noise, and the calls that depend on it |
| `stepped-tilt/` | Stepped-tilt trials, 18-20 Nov 2026 |
| `alloy-composition/` | AlSi10Mg and Al 4047 atomizer charges; composition error from dosing error |
| `cost-build/` | Bill of materials, cost claims, build guide, pin table, comparison with other dosers |
| `ai-counts/` | AI sessions, commits, issues, defects, dates and models |
| `campaign-records/` | Protocol records, run inventory, operator tasks, data-availability paths |
| `claims-main/` | Abstract, introduction, Fig. 4, limits, conclusions; sweep of absolute and causal claims |
| `reproducibility/` | Every data figure and table rebuilt from a clean export of `c51837e` |

Each folder has `numbers.csv` (one row per number or claim: file, line, what the paper says,
what the raw data give, status, source, method) and `FINDINGS.md`. The combined table is
`ALL-NUMBERS.csv`, and `REPORT.md` is the verified summary.

Run any script from the repository root, e.g.
`python audit/numbers-check-2027-01-01/stepped-tilt/<script>.py`.
