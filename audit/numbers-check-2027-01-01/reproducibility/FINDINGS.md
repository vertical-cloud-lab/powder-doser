# reproducibility: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-item detail: `reproducibility.csv`; the exact commands:
`run_all.sh`; PDF comparison: `compare_pdfs.py`, `pdf_compare.csv`.

All 23 data-derived figures and tables that could be regenerated come out the same as the
published ones, and no published value has changed. But 10 of the 25 cannot be rebuilt from
the release tree alone, mainly because several scripts read raw data from git branches that
are not in the c51837e tree.

Counts: 25 data-derived includes (24 files); script found for 25; 15 run clean from a
`git archive` export; 23 regenerated and matching (the other 2 are the two pages of Fig. 8,
not rebuilt).

## Problems, most serious first

1. **Closed-loop data needs a git branch.** `paper/figures/data/build_closed_loop_doses.py`
   builds `doses_all.csv` and `runs_all.csv`, which feed Tables 1 and 3, Fig. 7 and seven SI
   items. It reads every run with
   `git show origin/claude/issue-116-20260915-1622:...`, so it fails in the export; its
   default `--repo` is hard-coded to the runner's checkout path (line 67). The same branch
   name is hard-coded in `build_dose_traces.py`, `build_post_actuation_noise.py`,
   `build_operator_tasks.py` and `paper/v2/make_photo_figures.py`. These cannot be rebuilt
   from the release: Fig. 4, Figs. 5a-d (the script crashes at Fig. 4 before writing them),
   and SI `figS_dose_traces`, `figS_noise_after_actuation`, `post_actuation_noise_table` and
   `operator_tasks_table`. The branch's run files are byte-identical to `data/battery/` on
   main, so the scripts could read the working tree instead. With the branch fetched,
   everything matches; `runs_all.csv` differs only in the `first_commit` provenance column
   (35 rows) and `post_actuation_noise.csv` in one cell (`-0.0` vs `0.0`).
2. **SI auger comparison table needs two other branches.** `build_auger_comparison.py` reads
   `origin/copilot/add-new-auger-design` and `origin/claude/issue-165-20261001-1931`, plus
   four pip packages (trimesh, shapely, networkx, cascadio). With both fetched, the output is
   byte-identical.
3. **Design-log table script fails.** `build_design_log_table.py` stops with
   `KeyError: 'powder-tests'` (line 177) against the committed `DESIGN-LOG.md` (added in
   9fc25a3, after the table was last built). With the check skipped, the table is
   byte-identical. Its input `design_log_cad.csv` is hand-coded.
4. **SI AI-usage figure data cannot be rebuilt offline.** `build_ai_usage.py` needs a
   logged-in `gh` and network access (not run). The figure rebuilds from the committed CSV.
5. **Fig. 8 PDF not rebuilt.** It needs `pdflatex` with pgfplots (not installed). The three
   CSVs that `build.sh` makes with gawk are byte-identical.
6. **Round-1 data: the documented command fails on main.** `build_dataset.py data/battery`
   crashes (`ValueError: 'block'`) because `data/battery` now also holds the September runs.
   Run on the 19 August folders only, all five CSVs are byte-identical.
7. **Lesser.** Without git, `build_dose_traces.py` overwrites `dose_phase_summary.csv` with a
   26-column version (the committed one has 43), then crashes. `make_tables.py` exits 1
   (`tbl:aifail` is looked for in `main.tex`); Table 4 is written first and matches.
   `v2/tables/table_protocols.*` is out of date, but the paper does not use it.

## Passing from a clean export

Tables 1, 3 and 4; Figs. 6a-c and 7; SI `figS_rev_variation`, `figS_dose_time`,
`figS2_bench`, `figS3_ai_usage`, and the dose_summary, dose_accounting, composition_error,
protocol_records and run_inventory tables. The non-data figures (photos, renders, diagrams)
also match pixel for pixel. Rebuilt figure PDFs differ from the committed ones only in their
creation date.

## Tests

On an untouched export: 92 passed, 2 skipped (bs4 and cmarkgfm not installed). After
figures are rebuilt, `test_chemrxiv_in_sync` fails because the PDF bytes change even when
the content is identical.

## Not done

The Fig. 8 PDF; `build_ai_usage.py`; the asset renderers that need CadQuery/VTK or
`/tmp/walkthrough.gif`; `build.sh --fetch`; rebuilding `main.pdf` and `si.pdf`. For stage 2
the four branches were fetched anonymously from the public GitHub repository (commits and
trees only) into /tmp; the real repository's tracked files are unchanged.
