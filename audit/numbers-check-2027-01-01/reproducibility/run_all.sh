#!/usr/bin/env bash
# Reproducibility check of the paper's figures and tables at commit c51837e.
#
# Stage 1 runs every figure/table script in a clean export (git archive, no .git,
# no network, no LaTeX), as a reviewer with the release tree would.  Each script
# gets 300 s.  After each regeneration of an upstream CSV the committed copy is
# put back, so every link is tested against the committed inputs.
# Stage 2 (git-dependent scripts only) turns the export into a git repo and
# fetches, read-only from a full clone of the GitHub repository, the branches the
# scripts name (as a reviewer who cloned the whole GitHub repository could), then
# re-runs those scripts.
# Stage 3 compares outputs with the committed files (compare.py).
#
# Usage: REAL=/path/to/full/clone bash run_all.sh
set -u
REAL=${REAL:-/home/runner/work/powder-doser/powder-doser}
COMMIT=${COMMIT:-c51837e}
EXP=${EXP:-/tmp/repro-c51837e}
LOG=${LOG:-/tmp/repro-logs}
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-python}

rm -rf "$EXP" "$LOG"; mkdir -p "$EXP" "$LOG"
git -C "$REAL" archive "$COMMIT" | tar -x -C "$EXP"

# run NAME DIR CMD...: run with a 300 s limit; log stdout/stderr, exit code and
# the files the command wrote (newer than a marker).
run() {
  local name=$1 dir=$2; shift 2
  touch "$LOG/$name.marker"
  ( cd "$dir" && timeout 300 "$@" ) > "$LOG/$name.log" 2>&1
  echo "exit=$?" >> "$LOG/$name.log"
  find "$EXP" -type f -newer "$LOG/$name.marker" -not -path '*/.git/*' | sort > "$LOG/$name.outputs"
  echo "$name: $(tail -1 "$LOG/$name.log"), $(wc -l < "$LOG/$name.outputs") files written"
}
# restore PATH...: put the committed copy back into the export
restore() { git -C "$REAL" archive "$COMMIT" "$@" | tar -x -C "$EXP"; }
# keep NAME PATH...: save regenerated files for comparison before restoring
keep() { local name=$1; shift; mkdir -p "$LOG/regen/$name"; for p in "$@"; do
  mkdir -p "$LOG/regen/$name/$(dirname "$p")"; cp -r "$EXP/$p" "$LOG/regen/$name/$p"; done; }

F=$EXP/paper/figures; D=$F/data; V=$EXP/paper/v2
echo "== stage 1: clean export, no git"

# Round-1 tidy CSVs (paper/figures/candidates/data/*.csv) from the raw run JSONs.
# (a) as documented, on the whole data/battery tree of main
run s1_build_dataset_all "$EXP" $PY paper/figures/candidates/build_dataset.py data/battery
keep s1_build_dataset_all paper/figures/candidates/data
# (b) on the 19 round-1 (August) run directories only
mkdir -p "$LOG/battery_round1"
for d in "$EXP"/data/battery/202608*; do ln -s "$d" "$LOG/battery_round1/"; done
run s1_build_dataset_r1 "$EXP" $PY paper/figures/candidates/build_dataset.py "$LOG/battery_round1"
keep s1_build_dataset_r1 paper/figures/candidates/data
restore paper/figures/candidates/data

# Closed-loop dose tables, dose traces, post-actuation noise, operator tasks,
# auger comparison: these read git objects (git show REF:path).
run s1_build_closed_loop_doses "$D" $PY build_closed_loop_doses.py --repo "$EXP" --out "$LOG/s1_cld_out"
run s1_build_dose_traces "$D" $PY build_dose_traces.py
run s1_build_post_actuation_noise "$D" $PY build_post_actuation_noise.py
run s1_build_operator_tasks "$D" $PY build_operator_tasks.py
run s1_build_auger_comparison "$D" $PY build_auger_comparison.py
restore paper/figures/data paper/figures/preview 2>/dev/null || restore paper/figures/data
# build_ai_usage.py is not run: it calls the GitHub API through an authenticated gh
# and needs every remote branch (network).

# Scripts that read only committed files.
run s1_build_dose_accounting "$D" $PY build_dose_accounting.py
run s1_composition_error "$D" $PY composition_error.py
run s1_make_protocol_records_table "$D" $PY make_protocol_records_table.py
run s1_make_run_inventory "$D" $PY make_run_inventory.py
run s1_build_design_log_table "$D" $PY build_design_log_table.py
run s1_build_workflow_figure "$D" $PY build_workflow_figure.py
run s1_make_data_figures "$F" $PY make_data_figures.py
run s1_make_figures "$F" $PY make_figures.py
run s1_make_results_figures "$V" $PY make_results_figures.py
run s1_make_fig2_timeline "$V" $PY make_fig2_timeline.py
run s1_make_exploded_view "$V" $PY make_exploded_view.py
run s1_make_photo_figures "$V" $PY make_photo_figures.py
run s1_make_si_cad_comparison "$V" $PY make_si_cad_comparison.py
run s1_make_tables "$V" $PY make_tables.py
# Stepped tilt: gawk for the CSVs, then pdflatex for the figure.
run s1_stepped_tilt "$V/data/stepped_tilt" bash build.sh

# ---------------------------------------------------------------------------
echo "== stage 2: git-dependent scripts, with the branches they name fetched"
# Save the stage-1 outputs before stage 2 overwrites any of them.
mkdir -p "$LOG/stage1"; cp -r "$EXP/paper" "$LOG/stage1/paper"
# A clean export has no .git; these scripts need one.  git init, commit the export
# (so blobs shared with main are local), then fetch the four branches the scripts
# name from the public GitHub repository, anonymously, commits and trees only
# (--filter=blob:none); other blobs are fetched lazily when a script reads them.
# (A local fetch from a partial clone of the repository fails: missing objects.)
( cd "$EXP" && git init -q && git -c user.name=repro -c user.email=repro@example.invalid add -A \
  && git -c user.name=repro -c user.email=repro@example.invalid commit -qm "export $COMMIT" )
git -C "$EXP" remote add gh https://github.com/vertical-cloud-lab/powder-doser.git
GIT_TERMINAL_PROMPT=0 git -C "$EXP" -c credential.helper= fetch -q --filter=blob:none --no-tags gh \
  refs/heads/claude/issue-116-20260915-1622:refs/remotes/origin/claude/issue-116-20260915-1622 \
  refs/heads/claude/issue-165-20261001-1931:refs/remotes/origin/claude/issue-165-20261001-1931 \
  refs/heads/copilot/add-new-auger-design:refs/remotes/origin/copilot/add-new-auger-design \
  refs/heads/copilot/record-of-designs:refs/remotes/origin/copilot/record-of-designs
# pip packages named by build_auger_comparison.py: trimesh shapely networkx cascadio
run s2_build_closed_loop_doses "$D" $PY build_closed_loop_doses.py --repo "$EXP" --out "$LOG/s2_cld_out"
run s2_build_dose_traces "$D" $PY build_dose_traces.py
run s2_build_post_actuation_noise "$D" $PY build_post_actuation_noise.py
run s2_build_operator_tasks "$D" $PY build_operator_tasks.py
run s2_build_auger_comparison "$D" $PY build_auger_comparison.py
run s2_make_photo_figures "$V" $PY make_photo_figures.py
# design-log table: the committed DESIGN-LOG.md (added to main in 9fc25a3, after the
# table was last written) fails the script's check (KeyError 'powder-tests').  The
# table was written when the script fell back to the PR #74 branch's log; use that.
git -C "$EXP" show origin/copilot/record-of-designs:DESIGN-LOG.md > "$LOG/DESIGN-LOG.pr74.md"
run s2_build_design_log_table_pr74 "$D" $PY build_design_log_table.py --log "$LOG/DESIGN-LOG.pr74.md"
# Table output of build_design_log_table.py with the log check skipped: a copy of
# the script and its CSV with no DESIGN-LOG.md and no git, so read_log() returns None.
mkdir -p /tmp/scratch_dlog/paper/figures/data
cp "$D/build_design_log_table.py" "$D/design_log_cad.csv" /tmp/scratch_dlog/paper/figures/data/
( cd /tmp/scratch_dlog/paper/figures/data && timeout 300 $PY build_design_log_table.py )
cmp /tmp/scratch_dlog/paper/figures/data/design_log_cad_table.tex "$REAL/paper/figures/data/design_log_cad_table.tex" \
  && echo "design_log_cad_table.tex: same"
# What build_dose_traces.py leaves behind when git is missing (it writes a
# degraded dose_phase_summary.csv, then crashes).
rm -rf /tmp/scratch_dt; mkdir -p /tmp/scratch_dt
git -C "$REAL" archive "$COMMIT" paper/figures | tar -x -C /tmp/scratch_dt
( cd /tmp/scratch_dt/paper/figures/data && timeout 300 $PY build_dose_traces.py > "$LOG/s1b_dose_traces_nogit.log" 2>&1 )
$PY -c "import pandas as p; a=p.read_csv('/tmp/scratch_dt/paper/figures/data/dose_phase_summary.csv'); b=p.read_csv('$REAL/paper/figures/data/dose_phase_summary.csv'); print('no-git dose_phase_summary.csv', a.shape, 'committed', b.shape)"

# ---------------------------------------------------------------------------
echo "== stage 3: compare with the committed files"
# CSV and .tex outputs: byte comparison (PDFs differ only in /CreationDate).
for f in $(cat "$LOG"/*.outputs | grep -v __pycache__ | grep -E '\.(csv|tex|md)$' | sort -u); do
  rel=${f#$EXP/}
  if [ ! -e "$REAL/$rel" ]; then echo "NEW  $rel"; elif cmp -s "$f" "$REAL/$rel"; then echo "same $rel"; else echo "DIFF $rel"; fi
done
for f in runs_all.csv doses_all.csv dose_summary_by_powder_target.csv dose_summary_by_powder_target_round.csv round2_inventory.csv; do
  cmp -s "$LOG/s2_cld_out/$f" "$REAL/paper/figures/data/$f" && echo "same $f" || echo "DIFF $f"
done
for f in doses feed runs trials polls; do
  cmp -s "$LOG/regen/s1_build_dataset_r1/paper/figures/candidates/data/$f.csv" "$REAL/paper/figures/candidates/data/$f.csv" \
    && echo "same candidates/data/$f.csv (round-1 dirs only)" || echo "DIFF candidates/data/$f.csv"
done
# Figures: text and 100-dpi pixel comparison (needs pymupdf).
$PY "$HERE/compare_pdfs.py" "$REAL" "$LOG/stage1/paper" "$EXP" > "$HERE/pdf_compare.csv"

# ---------------------------------------------------------------------------
echo "== tests, on a pristine export (regenerated PDFs change bytes and trip test_chemrxiv_in_sync)"
rm -rf /tmp/repro-tests-c51837e; mkdir -p /tmp/repro-tests-c51837e
git -C "$REAL" archive "$COMMIT" | tar -x -C /tmp/repro-tests-c51837e
( cd /tmp/repro-tests-c51837e && $PY -m pytest -q -rs scripts/tests )
