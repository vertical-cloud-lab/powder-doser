#!/usr/bin/env bash
# Rebuild the stepped-tilt tables and figure (no Python needed: gawk, plus pdflatex
# for the figure; without pdflatex on PATH the tables are rebuilt and the figure skipped).
#   raw/          byte-identical copies of the 16 trials_summary.csv files (see README.md)
#   trials.csv    one row per trial, all 133          (tidy.awk)
#   summary.csv   one row per powder, final settings  (summary.awk)
#   plot_doses.csv  the 103 completed doses, with marker classes for the figure
# Optional first step, to refresh raw/ from PR #131's branch:
#   ./build.sh --fetch [ref]     (default ref 401815e, claude/issue-130-20260721-1807)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
new=""
# Files are built under temporary names and replace the committed ones only when
# everything they depend on has been built; on any failure these are removed.
trap 'rm -rf ${new:+"$new"} "$here"/trials.csv.tmp "$here"/summary.csv.tmp "$here"/plot_doses.csv.tmp' EXIT
if [[ "${1:-}" == "--fetch" ]]; then
  ref=${2:-401815e}
  root=$(git -C "$here" rev-parse --show-toplevel)
  new=$(mktemp -d)   # fetch every file first; raw/ is replaced only if all of them came
  git -C "$root" ls-tree -r --name-only "$ref" data/stepped-tilt-trials | grep 'trials_summary.csv$' |
    while read -r f; do
      git -C "$root" show "$ref:$f" > "$new/$(echo "$f" | sed 's#data/stepped-tilt-trials/##; s#/#__#g')"
    done
  rm -f "$here"/raw/*.csv
  mv "$new"/*.csv "$here"/raw/
  rmdir "$new"
fi
cd "$here"
gawk -f tidy.awk raw/*.csv > trials.csv.tmp
gawk -f summary.awk trials.csv.tmp > summary.csv.tmp
gawk -F, 'NR==1{print "x,y,t,cls"; next}
          $6=="final" && $19==1 {printf "%s,%s,%s,%s\n", $24, $23, $15, $3"-"$16"-"($21==1?"in":"out")}' \
  trials.csv.tmp > plot_doses.csv.tmp
mv trials.csv.tmp trials.csv
mv summary.csv.tmp summary.csv
mv plot_doses.csv.tmp plot_doses.csv
cd ../..   # paper/v2
if command -v pdflatex > /dev/null; then
  pdflatex -interaction=nonstopmode steppedtilt.tex > /dev/null || { tail -n 20 steppedtilt.log; exit 1; }
  mv steppedtilt.pdf figures/steppedtilt.pdf
else
  echo "figures/steppedtilt.pdf: skipped: no pdflatex"
fi
echo "trials: $(($(wc -l < data/stepped_tilt/trials.csv) - 1)), completed doses: $(($(wc -l < data/stepped_tilt/plot_doses.csv) - 1))"
