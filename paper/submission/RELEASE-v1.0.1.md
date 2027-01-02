# v1.0.1: draft release notes and the places the version must change (not published)

Sterling (issue #239, 2 Jan 2027): "The archived v1.0.0 won't contain these fixes, so the paper
will need to cite a v1.0.1. Draft its release notes and list every place the version and DOI must
change, but leave the current DOI in until Sterling publishes."

Nothing here has been published. The paper still cites v1.0.0
([10.5281/zenodo.25778515](https://doi.org/10.5281/zenodo.25778515)). Publishing a GitHub release
starts `.github/workflows/zenodo-release.yml`, which archives the tag on Zenodo under the same
concept DOI ([10.5281/zenodo.25015652](https://doi.org/10.5281/zenodo.25015652)) and mints a new
version DOI. Only Zenodo support can remove a published version.

## Before tagging

1. Merge the pull request for issue #239 (the numbers-check fixes) into `main`.
2. Set `"version": "1.0.1"` in `.zenodo.json` and `version: 1.0.1` plus `date-released` in
   `CITATION.cff`, on `main`, before creating the release (the workflow reads `.zenodo.json` from
   the tag). Keep the title: the workflow finds the existing record by its title.
3. Check that `ZENODO_RELEASE_TARGET` is `production`.

## Release title

```
v1.0.1: corrected numbers in the hardware paper, and data that rebuild from a clean copy
```

## Release notes

```
Corrections to v1.0.0, the release that accompanies "An open-source powder doser for autonomous alloy discovery, designed by engineers and modelled by AI agents" (Charles, Mulberry, Winters and Baird). A numbers check of the manuscript and its Supplementary Information (issue #239) found values that did not match the data or that the data could not support; this version corrects them and makes every figure and table rebuild from the files in this archive.

Changes since v1.0.0:
- Paper and SI: corrected values and wording from the numbers check (the pull request for issue #239 lists each change with its old text, new text and source). Among them: the pass rates without the second-round runs that went ahead without passing the balance stability check; the noise of small doses, now computed as the SI defines it; one rule for when a solenoid tap counts as resolved, applied to every powder; the Al 4047 atomizer cups, including what the 15 wt% cup's total assumes; and the cost basis (parts for the quantities used, fasteners pro rata).
- Data: the alloy production-dose records (AlSi10Mg and Al 4047, including the 8 g Al 4047 charge) and the September 2026 run reports and stability surveys, copied unchanged from their working branches, with a script that builds the Al 4047 tables from them.
- Reproducibility: every figure and table script reads committed files, and one command (python scripts/reproduce_paper_data.py) copies the tree without its git history, runs everything with no network, and compares each output with the committed one.
- The logs of 496 Claude Code sessions are not in this release and, unlike the v1.0.0 description said, are not a supplementary file of the article: they are archived on Zenodo, with their tool calls, at https://doi.org/10.5281/zenodo.25776443, and their prompts and replies are printed in Part 2 of the SI.

Contents: design files and firmware for a single-channel, 3D-printed auger powder doser (under $200 in parts for the quantities used, plus an analytical balance); test data for 13 powders; the design log; and the CAD source of the parts that AI agents modelled first. Licenses: hardware design files CERN-OHL-P-2.0, code MIT, data and documentation CC BY 4.0.
```

The Zenodo description comes from `.zenodo.json` with these notes appended. The v1.0.0 record's
description says the session logs "are supplied with the article as a supplementary file
(powder-doser-ai-session-logs.zip)", because `.zenodo.json` said so at the v1.0.0 tag (`0c5f113`).
`.zenodo.json` on `main` has since been corrected (PR #242) and says they are archived on Zenodo at
10.5281/zenodo.25776443, so v1.0.1 will carry the right wording. The v1.0.0 record itself can only
be changed by editing it on Zenodo; that is Sterling's call.

## After Zenodo mints the v1.0.1 version DOI: every place to change

Replace `10.5281/zenodo.25778515` with the new version DOI and `1.0.0` with `1.0.1` in:

| File | Where | What |
|---|---|---|
| `paper/main.tex` | Data availability (the paragraph after `\section*{Data availability}`) | version DOI in the URL; the comment above it (v1.0.0, tag, date) |
| `paper/references.bib` | `Charles2026Release` | `version 1.0.0` in `howpublished`, and the DOI in `note` (keep the concept DOI) |
| `CITATION.cff` | comment above `doi:`, `version:`, `date-released:` | v1.0.1 and its DOI in the comment; the `doi:` field stays the concept DOI |
| `.zenodo.json` | `version` | `1.0.1` (before tagging, step 2 above) |
| `README.md` | Citation section | "The paper used version 1.0.0, doi:10.5281/zenodo.25778515" |
| `paper/chemrxiv/powder-doser-chemrxiv.tex` | Data availability | regenerated from `main.tex` by `python paper/chemrxiv/make_chemrxiv.py`; do not edit by hand |
| `paper/chemrxiv/CHEMRXIV-SUBMISSION.md` | release checklist item and Data availability notes | v1.0.1, its DOI and date |
| `paper/submission/DD-SUBMISSION.md` | opening paragraphs (checked against the v1.0.0 tag) | v1.0.1, its DOI and date |
| `paper/submission/RELEASE-v1.0.0.md` | top | a line pointing to this file |

Unchanged: the concept DOI 10.5281/zenodo.25015652 (cover letter, README badge and BibTeX,
`CITATION.cff` `doi:`), and the session-log DOI 10.5281/zenodo.25776443 (`Charles2026SessionLogs`,
`paper/ai_session_logs.tex`, `paper/si_part2/`).

Then rebuild and recheck: `paper/main.pdf` and `paper/si.pdf` (SI first, then main, twice),
`paper/cover_letter/cover_letter.pdf`, the ChemRxiv manuscript and SI
(`python paper/chemrxiv/make_chemrxiv.py` and `--check`), and the *Digital Discovery* upload
package (`python paper/submission/make_dd_upload.py`). `git grep -n 25778515` should then find only
this file, `RELEASE-v1.0.0.md` and the comment that records the v1.0.0 history.
