# AI-modelled parts: parametric source

This folder holds the parametric source (CadQuery, OpenSCAD and KCL) of the
AI-modelled parts that the hardware paper shows (`paper/main.tex` and
`paper/si.tex`: Figs. 2 and 3, SI Fig. S3 (auger and outlets) and SI Fig. S5 ("Generative-CAD comparison"), SI
Tables "parts" and "augercompare"). The agents wrote most of these parts on
pull-request branches that were never merged, so their source was not on
`main` or in the archived release.

Every file here is a byte-identical copy of that file at the commit named in the
table (the Zoo transcript differs only in its YouTube links; see its row). That is the commit whose render the paper shows, unless the table says
otherwise. Renders, STL and STEP exports, agent logs, and the agents' render and
export scripts stay on the PR branches. The design log
([`DESIGN-LOG.md`](../../DESIGN-LOG.md)) indexes every iteration.

## Parts

PR numbers are pull requests in this repository unless marked otherwise. "Head"
means the commit is the PR's latest commit.

| Part | In the paper | Source here | PR | Branch | Commit | Date | Agent / tool | What changed |
|---|---|---|---|---|---|---|---|---|
| Powder excavator | Fig. 2a | Already on `main`: [`cad/excavator.py`](../excavator.py), with `cad/build.py`, `cad/render.py`, `cad/dfm.py` (not copied) | #2 (merged) | `copilot/initial-prototyping-mini-excavator` | `f78ec72` | 2026-04-24 | GitHub Copilot coding agent, Claude Opus 4.7 | Hackathon scoop for a CNC gantry. The files on `main` are identical to the render commit. |
| First auger (hackathon design) | Fig. 2a | [`first-auger/2026-04-24_f3e8aa4/archimedes-auger.scad`](first-auger/2026-04-24_f3e8aa4/archimedes-auger.scad) | #16 (merged) | `feature/archimedes-auger-attachment` | `f3e8aa4` | 2026-04-24 | A local Claude session: the commit, by Devora Najjar, has a `Co-Authored-By: Claude Sonnet 4.6` trailer, which names the model but not the tool | Second version of the 20 x 100 mm auger: conical funnel to a 3 mm exit, thicker top cap with wider loading slots, deeper M3 pilot. |
| First auger to be printed and tested | Fig. 3b | [`first-auger/2026-05-13_5965950/archimedes-auger.scad`](first-auger/2026-05-13_5965950/archimedes-auger.scad) | #16 (merged) | `feature/archimedes-auger-attachment` | `5965950` | 2026-05-13 | GitHub Copilot coding agent, Claude Opus 4.7 | 250 x 25 mm one-piece auger with a central support shaft under the flight, added after the previous inner screw failed to print. `main` has the later 15 May version (`cad/auger/archimedes-auger.scad`, `3c4b80f`), not this one. |
| Whole module from a single request | Fig. 2a | [`whole-module/cad_model.py`](whole-module/cad_model.py) | #35 (open) | `copilot/modular-single-channel-powder-doser-design` | `2ddc679` (head) | 2026-05-13 | GitHub Copilot coding agent, Claude Opus 4.7 | Fourth version of the single-channel module: lower pivot, one-piece bracket gusset, larger rotor pulley, balance and cup added for context. |
| Bracket modelled from the team's dimensioned drawing (issue #46) | Fig. 2a, Fig. 3c, SI workflow figure | [`auger-bracket/cad_model.py`](auger-bracket/cad_model.py) | #47 (open) | `copilot/part-by-part-powder-doser` | `ff07420` | 2026-05-14 | GitHub Copilot coding agent, Claude Opus 4.7 | Fourth version of the split shaft-collar bracket, resized for the 25 mm auger of PR #16 (25.5 mm bore). The head (`2e5060d`, 15 May) later thickened the plate. |
| First tap collar | Fig. 2a, Fig. 3a, SI comparison (d) | [`tap-collar/2026-05-15_35c5056/cad_model.py`](tap-collar/2026-05-15_35c5056/cad_model.py) | #51 (open) | `copilot/design-tap-collar` | `35c5056` | 2026-05-15 | GitHub Copilot coding agent, Claude Opus 4.7 | First version: mount plate and split collar carrying the vibration-motor and solenoid mounts. |
| Tap collar after review | Fig. 2a, Fig. 3a, SI comparison (e) | [`tap-collar/2026-06-10_d443319/cad_model.py`](tap-collar/2026-06-10_d443319/cad_model.py) | #51 (open) | `copilot/design-tap-collar` | `d443319` (head) | 2026-06-10 | GitHub Copilot coding agent (Opus 4.7 in May; the 10 Jun request named Claude Opus 4.8) | After the 18 May revisions (smaller hard stop, longer collar, reinforced pads, wider plate): solenoid boss matched to the Adafruit 412 flange, solenoid axis turned perpendicular to the auger, M3 holes at the four corners of the mount plate. |
| Tap-collar base (the AI part still on the doser) | SI Table "parts", Fig. 1b item 15 | [`tap-collar-base/cad_model.py`](tap-collar-base/cad_model.py) | #51 (open) | `copilot/design-tap-collar` | `debe299` | 2026-05-18 | GitHub Copilot coding agent, Claude Opus 4.7 | Fourth version of the tap-collar script: mount plate widened to 18 mm to match the collar. The plate this script exports (`mount_plate.step` at this commit) is byte-identical to `cad/full-assembly/components/ai-step/tap-collar-base.step` on `main`. The script also builds that version's collar. The head version changed the plate's holes, so it does not match the part on the doser. |
| First geared auger, 16:48 gear pair | Experimental section, SI Fig. S3 (a), SI Table S7 ("augercompare") | [`auger-geared/`](auger-geared/): `auger-core.scad`, `archimedes-auger-geared.scad`, `gear-teeth.scad`, `stepper-pinion.scad` | #49 (open) | `copilot/add-new-auger-design` | `926879a` (files unchanged to head `6961d92`) | 2026-05-15 | GitHub Copilot coding agent, Claude Opus 4.7 | 250 x 25 mm tube, flight on an 8 mm core along the whole bore, four loading slots in the closed top, 48-tooth gear band and 16-tooth NEMA-11 pinion (3:1). |
| Four outlet variants (Types 1-4) | SI Fig. S3 (b-e) | [`auger-geared/`](auger-geared/): `nozzle-variants.scad`, `archimedes-auger-test-nozzle1.scad` to `archimedes-auger-test-nozzle4.scad` (they include `auger-core.scad` and `gear-teeth.scad`) | #49 (open) | `copilot/add-new-auger-design` | `a136ae1` (files unchanged to head `6961d92`) | 2026-05-28 | GitHub Copilot coding agent, Claude Opus 4.7 | Four 90 mm gearless test pieces that differ only near the exit (issue #48). See the note on Types 1 and 2 below. |
| Geared auger with the outlet fix (Type 4 outlet) | None since 29 Dec 2026. SI Fig. S3 (a) showed this render until then; it now shows PR #49's own render of `926879a`, the part SI Table S7 describes | [`auger-geared/pr68-exit-fix/`](auger-geared/pr68-exit-fix/): `auger-core.scad`, `archimedes-auger-geared.scad`, `gear-teeth.scad`, `cross-section-full.scad` | #68 (open) | `copilot/fix-geared-auger-exit-hole` | `5fa1b96` (head) | 2026-05-20 | GitHub Copilot coding agent (the PR thread does not name the model) | Revision of PR #49's auger core: the core tapers from 8 mm to 1 mm through the funnel, and the flight continues, phase-matched, to the 3 mm exit. Only `auger-core.scad` differs from PR #49; the other three files are copied so the folder renders on its own. The STL it exported is byte-identical to `Auger4.stl` on `main`. |
| Storage auger with screw cap | Fig. 2a, Fig. 3b, SI Table "augercompare" footnote | [`auger-geared/`](auger-geared/): `threaded-storage-auger-core.scad`, `threaded-storage-cap.scad`, `threaded-storage-preview.scad`, `threaded_archimedes-auger-storage.scad`, `threaded_archimedes-auger-storage-test.scad` (they include `storage-auger-core.scad`, `nozzle-variants.scad`, `auger-core.scad`, `gear-teeth.scad`) | #49 (open) | `copilot/add-new-auger-design` | `361314e` (files unchanged to head `6961d92`) | 2026-06-16 | GitHub Copilot coding agent, Claude Opus 4.8 | Flight only in the outlet third (Type 4 outlet), open top with an external thread, screw-on cap with an internal thread. The paper's render is `threaded-storage-preview.scad` with `part = "assembly"`: the cap on the 90 mm bench-test tube, which has no gear band. The 250 mm version (`threaded_archimedes-auger-storage.scad`) carries the 48-tooth gear. |
| Mounting plate, four iterations | SI comparison (i-l) | [`mounting-plate/`](mounting-plate/): `2026-05-18_fe9b82c/`, `2026-05-18_0e8361b/`, `2026-05-18_a8bd0db/`, `2026-05-19_eaf528a/`, each `cad_model.py` | #57 (open) | `copilot/design-mounting-plate-for-powder-doser` | `fe9b82c`, `0e8361b`, `a8bd0db`, `eaf528a` | 2026-05-18 to 2026-05-19 | GitHub Copilot coding agent, Claude Opus 4.7 | Mounting plate, hinged baseplate and hinge pins, iterations 1-4: an unexplained hole under the gear, then raised platforms, then a gap with a floating motor plate, then a clean plate once the current bracket (PR #47) and tap-collar (PR #51) files were supplied. The assembly renders also need the upstream STLs, which stay on the branch. |
| Whole doser from one request: coding agent | SI comparison (a) | [`whole-doser-coding-agent/`](whole-doser-coding-agent/): `build.py`, `helpers.py`, `params.py` | #107 (open) | `copilot/design-powder-dispensing-system` | `5b3b53c` (head) | 2026-06-22 | GitHub Copilot coding agent, Claude Opus 4.8 | CadQuery package written from the issue #104 specification: every printed part, an assembly at 0 degrees tilt, and the specification's interference checks. The head commit re-rendered the assembly with finer tessellation. |
| Whole doser, 11 parts from 11 per-part prompts that the coding agent wrote from one request: Zoo Text-to-CAD API | Fig. 2a, SI comparison (c) | [`whole-doser-zoo-text-to-cad/`](whole-doser-zoo-text-to-cad/): `<part>/source.kcl` for 11 parts | #110 (open) | `copilot/design-powder-dispensing-system-again` | `12b1ab9` (KCL unchanged at head `cd20d62`) | 2026-06-22 | Zoo Text-to-CAD API (`kcl` model), driven by the GitHub Copilot coding agent | The KCL the API returned for each part. The coding agent split the issue #104 prompt (attached to issue #108) into 11 per-part prompts (`prompts/` on the branch). The prompts, STEP/GLB/OBJ exports and the assembly script stay on the branch. |
| Whole doser from one request, split into per-part prompts by the coding agent: CADSmith; CADSmith mounting plate and baseplate | SI comparison (b, g, h) | [`whole-doser-cadsmith/`](whole-doser-cadsmith/): `<part>/model.py` for 12 entries, including `powder_doser_assembly/`, `mounting_plate/` and `baseplate/` | CADSmith PR #6 (open) in [vertical-cloud-lab/CADSmith](https://github.com/vertical-cloud-lab/CADSmith) | `copilot/design-powder-dispensing-system` (in that repository) | `57313d5` (`model.py` files unchanged since `d013da7`) | 2026-06-22 | CADSmith multi-agent workflow, Claude Opus 4.5 for every agent, run by the GitHub Copilot coding agent | Final CadQuery source of each part; each script builds a CadQuery object named `result`. Taken from `cad/powder-doser/` in the CADSmith fork. The per-part logs (`result.json`), STEP files and renders stay in that repository. |
| Tap collar, Zoo Design Studio (third Zookeeper iteration) | SI comparison (f) | Not in git | None | None | None | 2026-06-12 | Zoo Design Studio, Zookeeper agent | No KCL source for this collar was found in any branch or attachment. The only copy is a mesh, `tap collar 3.stl`, in the zip attached to issue #104 (22 Jun 2026); the SI figure renders that mesh. |
| The team's parts, assembled through the Onshape API | Fig. 2a, Fig. 1b, SI exploded view | Already on `main`: [`cad/full-assembly/`](../full-assembly/) (not copied) | #170 (merged) | `claude/issue-165-20261001-1931` | Several | 2026-10 | Claude Code, Onshape API | Not an AI-modelled part. The agent assembled the team's Fusion 360 parts and the AI-modelled tap-collar base. |

### Zoo Design Studio session transcript

| File | In the paper | PR | Branch | Commit | Date | Made by | What it is |
|---|---|---|---|---|---|---|---|
| [`zoo-design-studio/23-zds-transcript-editing-session.md`](zoo-design-studio/23-zds-transcript-editing-session.md) | Experimental section ("Zoo Design Studio transcripts"), SI "AI usage log" | #93 (open) | `copilot/zoo-design-studio-multi-doser` | `4c3a8bc` (last change to the file; head `0cf8552`) | 2026-06-10 | GitHub Copilot coding agent, from the video's auto-generated YouTube transcript | Copy of `paper/background/23-zds-transcript-editing-session.md` on the PR branch, byte-identical except that the share-tracking `si=` parameter was removed from its 17 YouTube links. It is the edited transcript of two team members talking through a recorded Zoo Design Studio session (a gripper and an auger holder for the multi-doser; YouTube `DwFI1eQ_3bI`). |

PR #93 also has a 24 kB best-practices note
(`paper/background/15-zoo-design-studio-multi-doser.md`), which is not copied
here. The exported Zookeeper conversations (prompts and responses) are not in
git. They are attachments: one on a PR #7 comment (18 May 2026,
`d03d25e0-9005-4422-abd0-943815964560.md`), and `Zoo_Trial1.zip` on issue #92
(10 Jun 2026, with `gripper transcript.md`).

## Notes

- **Where each folder came from.** `first-auger/` is from `cad/auger/` and
  `whole-module/` from `design/cad/single-channel-module/`. `auger-bracket/` is
  from `design/cad/auger-bracket/`, and `tap-collar/` and `tap-collar-base/` from
  `design/cad/tap-collar/`. `auger-geared/` and `auger-geared/pr68-exit-fix/` are
  from `cad/auger-geared/`, and `mounting-plate/` from
  `cad/mounting-plate-assembly/`. `whole-doser-coding-agent/` is from
  `cad/powder-doser-assembly/`, and `whole-doser-zoo-text-to-cad/` from
  `cad/powder-doser-assembly/exports/`. `whole-doser-cadsmith/` is from
  `cad/powder-doser/` in vertical-cloud-lab/CADSmith. Each is at the commit in
  the table.
- **What was left out of `auger-geared/`.** It holds the OpenSCAD files of PR
  #49 that the paper's parts need. Not copied: the short alternate auger, the
  unthreaded storage augers, the NEMA-11 assembly and mesh previews, and the
  KCL conversions of the storage augers made on 19 Jun. One export is on `main`
  elsewhere: the geared auger's STL, which SI Table S7 measures, is in
  [`../auger-geared/`](../auger-geared/) at its branch path.
- **Types 1 and 2.** The team reported that the agent's files had swapped
  outlet Types 1 and 2 (issue #48, 29 May; PR #49, 28 May). In the committed
  files copied here, `archimedes-auger-test-nozzleN.scad` sets
  `nozzle_variant = N`. The geometry of variants 1 and 2 matches the issue #48
  descriptions: a large open funnel for Type 1, and a straight core with a short
  funnel for Type 2. The files are copied unchanged.
- **Checks.** Every Python file passes `python -m py_compile`. Every `.scad` file
  evaluates without errors in OpenSCAD 2021.01 (`openscad -o out.csg <file>`).
  Each KCL file has balanced brackets. Nothing was rendered.

## Running the sources

- CadQuery (`*.py`): `pip install cadquery`, then run the script from its own
  folder (`python cad_model.py`, or `python build.py` for
  `whole-doser-coding-agent/`). The scripts write STEP and STL files, and some
  write renders, into subfolders beside themselves. Run them in a copy of the
  folder so the outputs stay out of git.
- OpenSCAD (`*.scad`): `openscad -o part.stl <file>.scad`. The files include
  their neighbours by relative path, so keep each folder together. PR #49's
  `cad/auger-geared/README.md` lists the exact render commands.
- KCL (`*.kcl`): open the file in Zoo Design Studio, or export it with the Zoo
  CLI: `zoo kcl export --output-format=step source.kcl out.step`.
