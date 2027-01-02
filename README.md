# Powder doser

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25015652.svg)](https://doi.org/10.5281/zenodo.25015652)

**An open-source powder doser for autonomous alloy discovery, designed by engineers and modelled by AI agents.**

<p align="center">
  <a href="https://vertical-cloud-lab.github.io/powder-doser/"><b>Project page</b></a> ·
  <a href="paper/main.pdf">Manuscript</a> ·
  <a href="https://vertical-cloud-lab.github.io/powder-doser/#build">CAD</a> ·
  <a href="https://www.youtube.com/watch?v=YmvaeqOQAU4&amp;t=514s">Talk</a> ·
  <a href="https://vertical-cloud-lab.github.io/powder-doser/#videos">Videos</a> ·
  <a href="https://vertical-cloud-lab.github.io/powder-doser/static/powder-doser-poster.pdf">Poster</a> ·
  <a href="https://vertical-cloud-lab.github.io/powder-doser/#talks">TMS 2027</a>
</p>

We built this doser at BYU's [Vertical Cloud Lab](https://github.com/vertical-cloud-lab) from 3D-printed parts and off-the-shelf electronics, for under $200 plus an analytical balance. One printed tube is both the powder reservoir and the dosing screw: the doser turns, tilts and taps it over a cup on the balance, which closes the loop, and an AI agent runs a dose when someone asks for one in a GitHub comment. Every 1 g dose on seven of the 13 powders we tested landed within ±5% of the target. **The [project page](https://vertical-cloud-lab.github.io/powder-doser/) has the rest:** the paper's figures, the CAD and firmware, the talk and videos, the poster and the TMS 2027 abstracts. The design discussion, the AI agents' work and the run data are in this repository's issues and pull requests, and the logs of 496 Claude Code sessions are <!-- session-logs -->archived on Zenodo, with their tool calls, at <https://doi.org/10.5281/zenodo.25776443>, and their prompts and replies are printed in Part 2 of the SI, with the discussion in the repository's issue, pull-request and discussion threads<!-- /session-logs --> (SI Part 2 is [`paper/si_part2.pdf`](paper/si_part2.pdf)).

<p align="center"><a href="https://vertical-cloud-lab.github.io/powder-doser/"><img src="docs/readme/gifs/al4047_claude_dose.gif" alt="Animation: left, a phone's screen recording of a GitHub pull-request thread, where Claude's checklist ticks off, a follow-up to Claude is typed and Claude posts its plan and a report; right, the doser over a balance whose reading climbs" width="720"></a></p>

<sub><b>Claude doses 8 g of Al 4047 for an atomizer charge</b> (30 Sep 2026, [#166](https://github.com/vertical-cloud-lab/powder-doser/pull/166)). Left, a phone's screen recording of the pull-request thread: Claude's checklist while the first pass runs, the follow-up to <code>@claude</code> typed on the phone after a clog, Claude's plan for a top-up, and its report. Right, the fixed camera over the balance at the same moment. 59 minutes in 22 s, sped up as marked. The full teaser on the [project page](https://vertical-cloud-lab.github.io/powder-doser/) starts with the auger being fitted.</sub>

<p align="center"><a href="https://vertical-cloud-lab.github.io/powder-doser/#dosing"><img src="docs/readme/gifs/three_phase_dose.gif" alt="Animation: the CAD doser over a cup on a balance runs a bulk, trickle and tap phase while a plot of the powder in the cup rises to 0.5 g" width="720"></a></p>

<sub><b>A dose in three phases, replayed on the CAD</b> with the mass logged in the cup: bulk at 40° and 100 rpm with taps until 300 mg is left, trickle at 10° with no taps, then single taps at 15° until within 3 mg. The values in blue are the ones the optimizer sets, here the settings it recommended for 0.5 g of salt in the optimization campaign ([#166](https://github.com/vertical-cloud-lab/powder-doser/pull/166)), not those of the tests in the paper. Sped up as marked; from the campaign's slides ([#175](https://github.com/vertical-cloud-lab/powder-doser/pull/175)).</sub>

## Record of designs

[`DESIGN-LOG.md`](DESIGN-LOG.md) is a single, scrollable, chronological record of
every design — and every iteration of every design — created in this repository,
each entry with render views, a short note on **what** changed, the **rationale**
(*why*), and the **outcome** where a design was built, bench-tested, or superseded.
An [index by subsystem](DESIGN-LOG.md#index-by-subsystem) and a machine-readable
YAML summary at the top group the iterations and link to each one; both are
regenerated from the entries by
[`tools/design_log/build_design_log.py`](tools/design_log/build_design_log.py)
(or its GNU awk port, `build_design_log.awk`, where Python is unavailable).
Printed-part photos pulled from issue/PR comments are archived under
[`docs/assets/`](docs/assets). The log runs to November 2026;
[`tools/design_log/PROGRESS.md`](tools/design_log/PROGRESS.md) records which threads
each update covered and where the next one should start.

## Citation

Until the paper is out, cite the software archive on Zenodo, [doi:10.5281/zenodo.25015652](https://doi.org/10.5281/zenodo.25015652). It's the concept DOI, which always resolves to the latest release. GitHub's **Cite this repository** button gives the same from [`CITATION.cff`](CITATION.cff). The paper used version 1.0.0, [doi:10.5281/zenodo.25778515](https://doi.org/10.5281/zenodo.25778515).

```bibtex
@software{charles2026powderdoser,
  title     = {Powder doser: an open-source powder doser for autonomous alloy discovery},
  author    = {Charles, Sam and
               Mulberry, Will and
               Winters, Luke and
               Baird, Sterling G.},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25015652},
  url       = {https://doi.org/10.5281/zenodo.25015652}
}
```

## Where things are

| Folder | Contents |
|---|---|
| [`paper/`](paper/) | Manuscript (`main.tex`, `main.pdf`), SI (`si.tex`, `si.pdf`), bibliography, cover letter, and the submission files. Build `si.tex` before `main.tex`. |
| [`paper/v2/`](paper/v2/) | Scripts and data behind the paper's figures and tables |
| [`paper/figures/data/`](paper/figures/data/) | Tidy datasets: one row per dose in `doses_all.csv`, one per run in `runs_all.csv` |
| [`cad/`](cad/), [`design/`](design/) | CAD build and render scripts, the source of the AI-modelled parts the paper shows (`cad/ai-modeled/`, with where each came from), and the current design's full assembly as STEP files (`cad/full-assembly/`). Every iteration of the AI-modelled parts is in the pull request that made it |
| [`data/`](data/) | Raw records of the test runs, one folder per run |
| [`scripts/`](scripts/) | Analysis, plotting and data-upload scripts |
| [`hardware/`](hardware/) | Firmware (`test-module/`), KiCad schematics (`kicad/`), the PCB's Gerber files (`PCBs/`), and vendor files |
| [`docs/`](docs/) | Project page, poster, and how-to notes |

## Rebuilding the paper's data figures and tables

```bash
pip install numpy pandas matplotlib pillow scipy trimesh shapely networkx cascadio pymupdf
python scripts/reproduce_paper_data.py
```

[`scripts/reproduce_paper_data.py`](scripts/reproduce_paper_data.py) copies the repository's files to a temporary folder and runs there every script that makes a figure or table from data, with the network blocked and git disabled, so each script can only read committed files. It then compares what each script wrote with the committed file: CSV and TeX byte for byte, PDFs by their text and by their pages rendered at 100 dpi, and PNGs by their pixels. It prints one line per figure or table (same, differs, failed, or skipped and why) and exits 1 if anything differs or failed. Your own copy of the repository isn't changed. Two things are skipped: the count of AI-agent requests, which needs the GitHub API (the SI figure is rebuilt from its committed CSV), and the Fig. 8 PDF where `pdflatex` isn't installed (its CSVs are still rebuilt). The stepped-tilt data also need `gawk`. Add `--keep` to keep the copy and the logs.

## Licenses

Each kind of file has its own license:

| What | License | File |
|---|---|---|
| Hardware design files: the CAD source and exports (CadQuery, OpenSCAD and KCL scripts, STEP and STL files), the KiCad schematics, and the PCB's Gerber files | CERN Open Hardware Licence v2, permissive ([CERN-OHL-P-2.0](https://ohwr.org/cern_ohl_p_v2.txt)) | [`LICENSE-HARDWARE.txt`](LICENSE-HARDWARE.txt) |
| Code: the firmware, analysis and figure scripts, build scripts and workflows | MIT | [`LICENSE`](LICENSE) |
| Data and documentation: test records, datasets, the design log, the manuscript, figures, photographs and videos | Creative Commons Attribution 4.0 ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) | [`LICENSE-DATA.txt`](LICENSE-DATA.txt) |

Third-party files keep their own licenses: the vendor boards and libraries in
[`hardware/vendor-files/`](hardware/vendor-files/) (each folder has its `LICENSE.txt`) and the
Royal Society of Chemistry's LaTeX template files in `paper/` (see [`paper/NOTICE`](paper/NOTICE)).
Part 2 of the paper's Supplementary Information ([`paper/si_part2.pdf`](paper/si_part2.pdf)) reproduces
this repository's issues, pull requests and discussions. Posts by people other than the authors are
reproduced from the public repository. They remain their authors' own and are not covered by these
licenses.
