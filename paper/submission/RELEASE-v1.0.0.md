# The corrected v1.0.0 release (prepared 29 Dec 2026, not published)

Sterling (issue #239): "a corrected v1.0.0 with the four authors comes after #97 merges. Prepare
the release notes and metadata, but don't publish." Nothing here has been tagged, released or
uploaded.

## What is already in place

- **Zenodo record.** v0.1.0 (9 Dec 2026) is archived as
  [10.5281/zenodo.25015653](https://doi.org/10.5281/zenodo.25015653), under the concept DOI
  [10.5281/zenodo.25015652](https://doi.org/10.5281/zenodo.25015652), with **six** creators and the
  MIT licence. v1.0.0 corrects the creators to the paper's four authors.
- **Workflow.** `.github/workflows/zenodo-release.yml` runs when a release is published. It calls
  the org's reusable workflow, which uploads `git archive` of the tag, takes the metadata from
  `.zenodo.json`, publishes, and adds the record to the `vcl` community. It finds the existing
  record **by title**, so `.zenodo.json` keeps v0.1.0's title, "Powder doser: an open-source powder
  doser for autonomous alloy discovery". A different title would start a second record with a new
  concept DOI. The repo variable `ZENODO_RELEASE_TARGET` decides sandbox or production.
- **Metadata** (`.zenodo.json`, `CITATION.cff`): the four authors, with the Acceleration Consortium
  first for Sterling, with Sterling's ORCID; the description names the three licences; `cern-ohl-p-2.0` is
  the record's licence, because Zenodo takes one per record.

## Steps, after #97 merges

1. Merge what the paper says is in the repository (see "Before tagging" below).
2. Check that `ZENODO_RELEASE_TARGET` is `production` (v0.1.0 went to zenodo.org, so it should be).
3. Create the release: tag `v1.0.0` on `main`, title and notes below. Publishing it starts the
   Zenodo workflow; the notes are appended to the Zenodo description.
4. Check the new Zenodo version: four creators, the licence, the files. Then put its version DOI in
   the Data availability statement of `paper/main.tex` and in `Charles2026Release`
   (`paper/references.bib`), and rebuild.
5. Optional: add Carl Robison and Gage Erickson as Zenodo *contributors* (not creators), to match
   the Acknowledgements. `.zenodo.json` takes `"contributors": [{"name": ..., "type": "Researcher"}]`.

## Before tagging

The workflow archives only the git tree of the tag. Checked 29 Dec: PRs #74 (design log), #131
(test records and scripts), #170 (Fusion 360 STEP files, assembly) and #224 (four authors) are
merged. PR #241 has been merged since (`c60b4a1`):

- PR #241: the raw test-protocol records from 11 August on (27 runs, 231 files under
  `data/battery/`), the controller and drivers in the versions that ran (`main_three_phase.py`,
  `balance_filter.py`, `config.py`, `tic.py`, `scale.py`, `drv2605.py`, with `PROVENANCE.md`), the
  command interface the rig ran (`main.py` and `dosing.py` from PR #100), all three versions of the
  test-battery script (`powder_battery.py` is version 3; `powder_battery_v1.py` and
  `powder_battery_v2.py` sit beside it) with their preflight and capture scripts, the
  AI-modelled parts' CAD source and the Zoo Design Studio transcript (`cad/ai-modeled/`), and the
  fix that makes #131's compare script reproduce `flow_then_vs_now.csv`.
  `scripts/zenodo_dataset.py` bundles all the runs with the tidy data as a separate Zenodo
  **dataset** (tested on the sandbox, records 627392 and 627395).
  `python scripts/zenodo_dataset.py upload --production --license cc-by-4.0` leaves a production
  draft with a reserved DOI for a person to publish; cite that DOI too;
- not the AI session logs. Sterling (30 Dec): they go with the paper as SI. They are collected,
  redacted, reviewed and packed in `powder-doser-ai-session-logs.zip` (43 MB, 496 Claude Code
  sessions), which Sterling approved releasing: it is published on Zenodo as its own record
  under CC BY 4.0 (version DOI 10.5281/zenodo.25776443, concept DOI 10.5281/zenodo.25776442,
  30 Dec 2026), and the logs are not part of v1.0.0. The paper, the cover letter, `.zenodo.json` and `README.md` all say the
  logs are <!-- session-logs -->supplied with the article as a supplementary file (`powder-doser-ai-session-logs.zip`) and archived on Zenodo at <https://doi.org/10.5281/zenodo.25776443><!-- /session-logs -->. That phrase is defined once, as `\sessionlogs` in
  `paper/ai_session_logs.tex`. To change it, edit it there, run
  `python3 paper/submission/sync_session_logs.py`, which copies the phrase into the Markdown files
  and `.zenodo.json`, and rebuild the PDFs. The draft release "AI session logs archive" (760 MB)
  predates the review and is not the supplementary file.

## Release title

```
v1.0.0: the hardware paper's release (four authors)
```

## Release notes

```
The release that accompanies "An open-source powder doser for autonomous alloy discovery, designed by engineers and modelled by AI agents" (Charles, Mulberry, Winters and Baird; preprint to be posted on ChemRxiv). The files and data that the paper describes are in this version.

Changes since v0.1.0:
- Authors: the four authors of the paper (Sam Charles, Will Mulberry, Luke Winters, Sterling G. Baird). v0.1.0 listed six; Carl Robison and Gage Erickson are thanked in the paper's Acknowledgements.
- Licences: hardware design files CERN-OHL-P-2.0 (LICENSE-HARDWARE.txt), code MIT (LICENSE), data and documentation CC BY 4.0 (LICENSE-DATA.txt). README.md says which files each covers.
- The manuscript, Supplementary Information and cover letter (paper/), with the scripts and tidy data that rebuild every figure and table (paper/v2/, paper/figures/data/).

Contents: design files and firmware for a single-channel, 3D-printed auger powder doser (under $200 plus an analytical balance); test data for 13 powders; the design log; and the CAD source of the parts that AI agents modelled first.
```
