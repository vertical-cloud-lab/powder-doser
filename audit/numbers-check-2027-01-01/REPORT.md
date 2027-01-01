# Numbers check of the hardware paper: verified report (issue #239)

Checked: `paper/main.tex`, `paper/si.tex` and the files they include, on `main` at `c51837e`.
Nothing under `paper/` was changed. Ten auditors, each given one section and no one else's
results, wrote their own calculation from the definition in the text before reading the
script that made the figure or table. Every mismatch below was then re-checked by the
coordinator against the rawest record available (per-run serial logs and trial CSVs under
`data/`, the run JSONs, and the side-branch records where noted). Auditor findings that the
coordinator did not re-check are left in the section folders' `FINDINGS.md`, marked
unverified, and are not in this report.

Line numbers are those of `c51837e`. "Round 1" is August 2026 (protocols A-E), "round 2"
September 2026 (protocols G and H).

## A. Findings that change a conclusion or what a reviewer can check (most serious first)

**A1. Seven figure and table items, and the `doses_all.csv` that nine more are built from, only rebuild from a git clone with unmerged branches fetched.**
`paper/figures/data/build_closed_loop_doses.py` (hard-coded `DEFAULT_REPO` and
`DEFAULT_REF = "origin/claude/issue-116-20260915-1622"`), `build_operator_tasks.py`,
`build_post_actuation_noise.py` and `build_dose_traces.py` read the run logs with `git show`
from that branch, and `build_auger_comparison.py` reads `origin/copilot/add-new-auger-design`
and `origin/claude/issue-165-20261001-1931`. From the v1.0.0 ZIP or a fresh clone they fail
(for example `KeyError ('20260812T215154Z_salt','G',0)`); `build_dose_traces.py` without git
first overwrites `dose_phase_summary.csv` with a partly empty version, then crashes. The run
files they read are byte-identical to `data/battery/` on `main` (only PNGs differ), so the fix
is to read `data/battery/` directly. Affected: Fig. 4c, Fig. 5d labels, and upstream of Tables
1 and 3, Fig. 7 and the SI dose tables (`doses_all.csv`); SI post-actuation noise figure and
table, operator-task table, dose-trace figure, auger-comparison table. With the branches
fetched, all of them reproduce the published files (byte- or pixel-identical). Details:
`reproducibility/`.

**A2. Records behind the alloy section are not in `main` or the release** (main.tex:378, :427,
:456 Data availability; abstract).
- The 7.993 g AlSi10Mg dose for an 8 g request: its record (`data/opt/production-alsi10mg/`,
  7.9928 g in 314.5 s) is only on branch `claude/issue-164-20260922-1928` (`77b00e0`). No file
  in the repository records that this dose became an atomizer charge; only the paper says so.
- Al 4047: `main` has only `paper/v2/data/al4047/{README,charges,trials}`, hand-assembled in
  commit `4012927` with no script. The serial logs, trial JSONs and readback logs are on
  `claude/issue-186-20261021-0134`.
- The 21 August AlSi10Mg run (231 mg per revolution, balance SD 29 mg, the 88 mg spread): its
  JSON says "reconstructed_from_raw_log", but no raw log was committed anywhere. The SI says
  three runs survive as run documents only, so this one is disclosed, but the 231 mg figure
  that makes AlSi10Mg the fastest powder rests on it.
- Suggested: merge `data/opt/production-alsi10mg/` and `data/opt/production-al4047-atomizer-cups/`
  into `main` before the next release, or say in Data availability where they are.

**A3. "Under $200 in single quantities" (main.tex:392; :427) holds only pro rata.**
Table S1 (si.tex:40-75) sums to $185.90 (printed "≈185"). Its servo line "2 / 24" is the
line total ($12 each; `git show 2dd6bd4` had "1 & 12"). Its "Fasteners (M3) ... 5" line does
not match Table S2, which lists 52 fasteners of 12 McMaster-Carr part numbers, including #10
wood screws, M5 and M2.5. Pro rata they cost $8.19, giving $189.09 plus PLA (under $10) in place of the $5 line: still
under $200. Bought as the smallest packs, they cost $112.98, giving $293.88 plus PLA.
Suggested: "costs under $200 in parts, pro rata (about $300 if every fastener is bought in
the smallest pack)", and fix the two table lines. The comparison with commercial systems
($30,120 and up, main.tex:392) is not affected. Source: `cost-build/`.

**A4. The round-2 gate and the "stable reading" rule are not what the logs show** (main.tex:416).
- "Runs that could not pass this check were postponed": two runs went ahead after failing it.
  Sodium sulfate, 10 September: "180 s error 5.4-6.1 mg, marginally over the 5 mg dose gate",
  run "per operator directive". CMC, 8 September 19:42: "drift -11.4 mg/min ... Proceeding per
  operator instruction". Both are among the valid doses. The runs that did stop were 3
  September in the shared hood (16:35 and 17:04, QC "doser-scale-unreadable").
- "In the first round the controller used a reading only once the balance flagged it as
  stable": in round 1 the bulk phase also used readings flagged unstable (for example
  `data/battery/20260806T145120Z_salt/raw_serial_*.log`, lines 202-206).
- Suggested: "Runs that failed this check were postponed, except two (sodium sulfate, CMC)
  that the operator let go ahead"; and "the controller waited for a stable reading before
  each tap" (or whatever the firmware did; the bulk phase did not wait).

**A5. Post-actuation noise: the published values include the first tap cycle, and the cause
is not the doser alone** (si.tex:679-691; main.tex:385; SI Fig. and table of post-actuation
noise).
- By the stated definition (change between consecutive tap-phase readings), the published
  per-run noise includes the first cycle, which holds the tilt step to horizontal and two
  taps. Excluding it (the column `tap_robust_sd_excl_tilt_step_mg` in the script's own output):
  round 1 at most 0.96 mg (paper 0.9), round 2 noisy runs 5.3-17.0 mg (paper "5-19", which is
  5.34-18.68 with the first cycle).
- "Lowering the tube to horizontal alone shifted the reading by a median of 5-16 mg": that
  first cycle also contains two taps. Medians on the noisy runs: -15.9 (salt), -11.0 (xanthan),
  +6.7 (CMC), -4.6 (AlSi10Mg), +8.9 mg (silicon).
- The 15 September tests in `data/balance-noise/` (not cited in the paper) measured the
  coupling directly: before an unrecorded "drift fix", taps scattered with SD 10.7 mg and tilt
  moves shifted the reading by up to 57 mg peak to peak; after it, actuation moved the reading
  by under 0.1 mg. So the doser's motion disturbed the balance in the bench state of early
  September, and stopped doing so after a fix whose nature is not recorded. That supports
  main.tex:385's "isolating the balance", but the SI's cause should cite these tests.
- Suggested: "0.96 mg ... 5-17 mg"; "lowering the tube and the first two taps shifted the
  reading by 5-16 mg"; add the 15 September tests.

**A6. The variance split is not "across all measured revolutions"** (main.tex:303).
70/20/4/6 % (powder/tilt/powder x tilt/scatter) reproduces on 196 of the 234 revolutions: the
script (`paper/figures/rate_eda/eda_dose_rate.py`) drops revolutions of 0.05 mg or less before
taking logs. Keeping all with a 0.1 mg floor gives 83/6/3/8; the ten powders that conveyed
give 65/26/5/4. Powder dominates in every version; the tilt share is 6-26 % depending on the
choice, and each powder is one run (salt's valid runs gave 17-175 mg per revolution at
22.5°, a larger spread than the median tilt effect of 4.2x). Suggested: "across the 196
revolutions that delivered more than 0.05 mg".

**A7. The 15 wt% cup's 6.5676 g assumes 76.5 mg of unconfirmed powder** (main.tex:378; si.tex:931-941).
42.5053 − 37.2151 + 0.0765 + 1.2009 = 6.5676 g. The 0.0765 g was on the balance before the
last dose (`serial_readback_20261020d.log`, stable 0.0760 then 0.0765 g); the agent counted it
as powder that fell in when the auger was refitted. Its own README says that if it was not,
the cup holds 6.4911 g (−76.3 mg, 14.85 wt %), and asks for a check weighing of 43.7827 g.
No check weighing is recorded on any branch. "Within 2.5 mg or 0.08 % of the target" therefore
holds for two containers and, for this one, only under that assumption. Suggested: record
the check weighing, or state the assumption. Source:
`claude/issue-186-20261021-0134:data/opt/production-al4047-atomizer-cups/README.md` lines 36-54, 100-108.

**A8. Sodium sulfate's tap is drawn as resolved although its run could not resolve it**
(main.tex:310 Fig. 6b; :314; si.tex:615-621).
9.3 ± 2.8 mg at 22.5° (eight taps: 10.6, 6.7, 15.5, 20.0, 15.3, −0.7, 10.0, −2.7) is drawn and
not italicized, but the run's protocol-A SD is 24.3 mg and its own notes say "Block E tap
quantum is not resolved above the block A no-actuation baseline". The SI rule (si.tex:621) says
italics mean "within the balance noise"; the script (`make_results_figures.py`, `tap_value()`)
actually italicizes a mean of 2 SE or less. main.tex:314 says taps "could be resolved only on
the quieter runs". Suggested: italicize it and drop it from Fig. 6b, or change the SI rule to
"mean within two standard errors of zero".

**A9. One of the three alloy containers was filled mainly by a stepwise reverse dose, not closed-loop doses**
(main.tex:378, "Each container was filled by a sequence of closed-loop doses, ten in all").
The count of ten is right. In the 7.5 wt % cup the closed-loop doses gave 0.2132 g; the
agent's stepwise reverse dose gave 2.8192 g (93 %). The 15 wt % cup was finished by a
stepwise top-up of about 0.1 g after a closed-loop bulk dose. The sentence "with hand-driven steps between closed-loop
doses where needed" discloses this, but understates it. Suggested: "Three closed-loop doses
filled the 8 g charge. In the two cups the doses stalled, and most of the 7.5 wt % cup came
from a stepwise reverse dose run by the agent."

## B. Rounding and wording (no conclusion changes)

| where | paper says | recomputed | source | suggested |
|---|---|---|---|---|
| main.tex:279; si.tex:662-665, 669-672; Fig. S2 axis | eight readings "varied by ... up to 88 mg"; "spread of eight readings" | 88.2 mg is the spread of the eight paired changes (after − before). The 16 readings spread by at most 75.9 mg; the eight "after" readings by at most 30.3. ">30 mg on four of eight runs" holds for the changes and for all 16 readings. The SDs 29 and 20 mg (Fig. 6 caption) are SDs of the changes. | `data/battery/2026082*`, protocol A rows; `make_data_figures.py` figS2_bench | "eight paired readings changed by up to 88 mg" |
| si.tex:615; main.tex:413 | one run per powder | Salt's tap (0.91 ± 0.06 mg) is from 12 Aug, its per-revolution value (146.5 mg) from 21 Aug; ratio within the 12 Aug run 0.52 % (paper 0.6 %) | `make_results_figures.py` tap_value() | name the two runs, or use 0.52 % |
| main.tex:373; si.tex:833-837 | "the state of the tube matters as much as the settings"; tube "partly emptied" | The run's README: taps, speed, and tube removal all changed, "It may also have been refilled; no refill was logged. This run can't separate these." "Partly emptied" has no record. | `data/stepped-tilt-trials/salt/*/README.md` | "the same settings gave different results after the tube was refitted; the run cannot say why" |
| main.tex:328, :347, :373; si.tex:867; dose-accounting and operator tables | barium chloride "absorbed moisture and caked" | Moisture was never measured; September QC says "column arched (caked hygroscopic BaCl2)" (inferred). "About 113 revolutions" includes 36.7 priming and 22 probe revolutions. | round-2 run JSON QC; Nov README | "appeared to have caked (it is hygroscopic)" |
| main.tex:328 (Table 1 caption) | "out of the number run; a dash means not run" | Denominators are valid doses: NaCl 1 g 6 of 7 run, AlSi10Mg 3 of 6, brown rice flour 3 of 9; barium chloride 9 run, all excluded | `doses_all.csv`, run logs | "out of the valid doses" |
| main.tex:323 | "1 g doses that bench noise had prevented for the research-relevant powders" | True for AlSi10Mg, coarse Si and sodium sulfate; barium chloride's round-1 run never asked for 1 g; fine Si had three round-1 1 g doses | run JSONs | name the three |
| main.tex:323 | 1 g doses "the most reliable" | 24/39 = 61.5 % vs 18/30 = 60.0 % at 200 mg (46.7 % at 50 mg) | `doses_all.csv` | "as reliable as 200 mg, more than 50 mg" |
| main.tex:334 | research powders "the most accurate: all nine ... within 10 mg" | True (max 9.4 mg), but salt's six valid 1 g doses are also all within 10 mg (max 8.8) | `doses_all.csv` | "as accurate as salt" |
| main.tex:427; dose_accounting_table.tex:5 | "every dose on the seven fastest-flowing powders dosed" | Barium chloride was dosed (all excluded) | same | "with valid doses" |
| main.tex:336; si.tex:762 | brief spin when the reading sat "a fraction of a milligram below zero" | 18 of 19; calcium lactate 50 mg dose 1 (9 Sep) began at −20.7 mg (tare did not take) | raw log 9 Sep | "in 18 of 19 cases" |
| main.tex:310 (Fig. 6 caption), :385, :427 | three powders "delivered nothing measurable" | Per revolution, yes; fine Si delivered 52.4 mg in continuous rotation (main.tex:318 says so) | protocol D rows | "nothing measurable per revolution" |
| main.tex:310 (Fig. 6 caption) | for three powders incl. fine silicon, "most single taps read 0.0-0.1 mg" | fine silicon: 3 of 8 in 0.0-0.1 mg (the others −0.2, −0.1, 1.0, 1.1, 2.5 mg) | protocol E rows | "most single taps read within 0.2 mg of zero" (5 of 8) |
| main.tex:310; v2/figures.tex:72 | surges "of about 200 mg every 4 s" | Median per-4 s gain at 15 rpm: AlSi10Mg 266 mg, NaCl 177 mg | protocol D traces | "about 180-270 mg" |
| main.tex:318; Table 1 | AlSi10Mg "the fastest powder tested" | Fastest per revolution at 22.5° (231 ± 13 vs 211 ± 6 and 208 ± 13 mg); sodium sulfate delivered more at 15 and 90 rpm in protocol D (1269.7 vs 1066.9; 656.6 vs 547.0 mg) and fed fastest in the stepped-tilt trials | protocol C/D rows | "the fastest per revolution" |
| main.tex:316 | 33 holds "covering all three tilts on the 11 runs" | All 33 read 0.0 mg; but on 11 Aug AlSi10Mg the servos failed, so its holds were all at 0° | run JSON notes | "on 10 of the 11 runs" |
| main.tex:316 | sodium alginate "15 times" more at 45° than level | 14.5 | protocol C | "about 14 times" |
| main.tex:432 | protocol C "takes about 2 min" | 119-124 s on 4-12 Aug runs; 215-358 s on the 20-21 Aug runs | raw log times | "2-6 min" |
| main.tex:369 (Fig. 8 caption) | axis "linear within ±1 mg" | The mapping is sign(x)·log10(1+\|x\|): at 1 mg it sits 30 % below a linear scale | `paper/v2/steppedtilt.tex` | "a signed log(1+\|x\|) axis" |
| main.tex:369, :373 | tap-ended doses "accurate"; 9 of 11 AlSi10Mg within ±1 mg | All 37 tap-ended doses within ±5 %; within ±1 mg: 9/11 AlSi10Mg, 4/26 for the others | stepped-tilt trial CSVs | "within ±5 %; for AlSi10Mg 9 of 11 within ±1 mg" |
| si.tex:829 | the tube plugged at 60° "without delivering" | 18 Nov launch 2 trial 1 delivered 0.5597 g before it stalled | trial CSV | "stalled after 0.56 g" |
| main.tex:418; si.tex:810 | "about 9-10 readings per second" | 7.7-9.2, median 8.8 (116 frozen trials) | trial CSVs | "about 9 readings per second" |
| main.tex:373 | calcium lactate overshot "by a median of 47 mg" | 46.45 (the table's 46.5) | `paper/v2/data/stepped_tilt/trials.csv` | "46 mg" |
| si dose_summary_table.tex:24 | calcium lactate 200 mg median time 464 s | median of two (220, 707 s); the third dose stalled (reconstructed 164.5 mg, trace ends at 551 s) | run log 9 Sep | footnote it, or 551-707 s |
| si run_inventory_table | calcium lactate 9 Sep 22:52: 5 doses | 6 attempted (column then sums to 137) | run log | 6 |
| si.tex:729 | "137 requests to empty the cup" | The operator table also lists 57 before protocol C tilts (194 in all) | operator_tasks_table | "137 ... plus 57 before tilts" |
| main.tex:176; si.tex:373, :440 | Powder Ranger "within 3 mg" | The SI's own source comment: "six powders within 3.2 mg" | si.tex comment | "within about 3 mg" |
| main.tex:380 vs main.tex:264, si.tex:215 | "the 10 mL auger" | "about 9.2 mL" elsewhere (PR #170: 9.18 mL) | | "the 9 mL auger" |
| main.tex:318 | fumed silica: single revolutions −15.5 to +28.3 mg "within the balance noise"; "0.25 mg per revolution" | The range is right, but that run's protocol-A SD is 3.9 mg (spread 10.5). The 350-revolution integration is only in the run JSON, with the 0.25 mg bound stored without a derivation; its rotation stages sum to +0.6 mg with a 30-tap stage (−8.4 mg) between them | run JSON | "an upper bound of 0.25 mg per revolution from a 350-revolution test" |
| main.tex:378; si.tex:896 | "60-80 mg per turn in either direction" | A/B test: 50.4, 61.2, 61.2, 68.0 mg per turn (the branch README's summary says 60-80; its table says this) | branch README lines 249-258 | "50-70 mg" |
| main.tex:378 | reversing "is a simple, effective way to clear an outlet" | About 13 reverse turns cleared the first blockage; later on 20 Oct, about 50 reverse turns did not free a second stall (2-4 mg per half turn); a team member then cleared the auger by hand | branch README lines 180-190 | "cleared the first blockage" |
| main.tex:323 | aluminium-rich blends "stay near 0.4 atomic percent" | Al-5Mn-2Cr-2Zr-0.5Ti 0.40-0.41; the Al-24Si blend in the same table is 1.55 (si.tex:977-978 says so) | `composition_error.csv` | name the blend |
| si.tex:972-974 | each element within 1 at % "in 97 % of simulated blends" | 96.9 % per element; all five at once 84.6 % | Monte Carlo, 400k draws | "each element, taken alone" |
| main.tex:420 (Atomizer doses) | one set of settings | 3e7490c2 and de4dd913 used the three-phase controller at 40°/100 rpm/2 taps s⁻¹; b13e5997 60°/109 rpm/3.5; f6a3403f 75°/109/4.2 (SI Al 4047 table) | si.tex Al 4047 table | "settings varied by dose (SI Table ...)" |

Cross-document check: the abstract, main text, SI and tables agree on every shared number
except the three above (10 vs 9.2 mL; 47 vs 46.5 mg; the 137 vs 139 operator and accounting
counts, which the caption explains).

## C. Numbers that trace only to a summary, or not at all

Full list with the rows: `ALL-NUMBERS.csv` (status `summary-only` 58, `untraceable` 30).
The main ones:
- Only in a side-branch README, GitHub thread or paper draft: the 7.993 g AlSi10Mg dose and
  its use as a charge (A2); the atomizer "turned [it] into new powder" (no atomizer record);
  operator masses for the Al 4047 cups (32.5074, 37.2151, 42.5053 g); all glove-box facts
  (24 July, 4.4 mg short, norbornene, AIBN, static, loose nuts: issue #117, PR #131,
  DESIGN-LOG only).
- Untraceable: "23.6-24.8 wt % Si" (si.tex:985, no supplier ranges committed); "partly
  emptied" tube (si.tex:833); barium chloride's moisture (B); print settings "four perimeters"
  (main.tex:398; si.tex:136-137: the design log records three walls and 25 % infill); most
  prices in Tables S1 and S2 (Pico W $6, RS-232 board $9, headers $10, PLA 260 g and under
  $10, "Sept 2026" price date); print time under 24 h; hackathon dates 22-24 April and the
  24 April print date (main.tex:216, :228); "3 and 3" iterations (main.tex:245).
- Definition-dependent: 754 requests to the agents (main.tex:403) reproduces for the four
  authors' accounts with reviews and discussions up to the CSV's build time; other readings
  of the definition give 744-781. 496 sessions and the other AI counts come from the GitHub
  API (`ai-counts/raw/`), not from a committed file.
- "The coding agent wrote 72" (main.tex:239; si.tex:592): the CSV's tool column gives 71
  Copilot (one in a malformed row) and 1 "Claude Code run by a team member".

## D. Scripts and inputs

25 data-derived figure and table items checked from a clean export of `c51837e`
(`reproducibility/reproducibility.csv`):
- 15 run from a clean checkout once the upstream CSVs exist; 23 of 25 reproduce the committed
  file (byte- or pixel-identical) once the side branches are fetched. The two not regenerated
  are the two pages of Fig. 8 (they need pdflatex and pgfplots; their CSVs rebuild
  byte-identical with gawk). The AI-usage figure rebuilds from its committed CSV, but the CSV
  itself needs `gh` and the network and changes as the repository grows.
- Need git plus unmerged branches: see A1.
- `build_design_log_table.py`: `KeyError 'powder-tests'` in its check against
  `DESIGN-LOG.md`; output matches with the check skipped. `design_log_cad.csv` row 47 has 15
  fields (an unquoted comma), so pandas cannot read it.
- `build_dataset.py` stops with `ValueError 'block'`; `make_tables.py` exits 1.
- No script builds `paper/v2/data/al4047/*.csv` or the two Al 4047 SI tables (hand-assembled).
- `composition_error.py` reproduces its output exactly; independent code matches all 63 table
  cells.
- Repository tests: 92 passed, 2 skipped.

## E. Counts

1267 numbers and claims checked across nine sections (`ALL-NUMBERS.csv`): 998 match, 24 differ
only in rounding, 42 mismatch, 60 overstatement, 58 summary-only, 30 untraceable, 55 not
checked. The coordinator re-checked against raw records every finding the auditors put in
their reports (sections A and B above). The 102 mismatch and overstatement rows in the tables
include those findings, their duplicates across sections, and per-row table wording that was
not re-checked one by one.
Plus 25 data-derived items for reproducibility (section D).

## F. Not covered

- Literature and vendor numbers (Pearce 2020 "1-10 % of commercial price"; 5-10 at % shifts in
  directed energy deposition; METTLER and Chemspeed specifications): not checked.
- Fig. 8's PDF was not rebuilt (no LaTeX on the runner); its CSVs were.
- The sodium sulfate stepped-tilt trial 3 ±1 mg caveat, the "masses lean high" remark
  (si.tex:699-701) and the Fig. 5d date were not re-checked.
- Alloy auditor items 1.9-1.12 (de4dd913's 11-17 mg s⁻¹, "let nothing through", the 0.4302 g
  split, "GitHub issue" for PR #131) are in `alloy-composition/FINDINGS.md`, not re-checked.
