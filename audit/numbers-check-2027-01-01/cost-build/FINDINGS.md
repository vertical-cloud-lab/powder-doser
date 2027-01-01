# cost-build: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail: `numbers.csv` (117 rows). Scripts:
`check_cost_build.py`, `measure_auger_stl.py` (both run from the repo root).

Firmware checked: `hardware/test-module/firmware/` at c51837e; its `config.py` is the
Pico-flash copy of 29 Sep 2026 (commit a10a647). Public pages read on 2027-01-01, read-only:
the USAspending API for the five purchase records; the Axel Semrau, Chemspeed and Waveshare
product pages; the-matter-lab/powder_ranger at commit 5b5e9b8.

## Mismatches and overstatements

1. **"Under $200"** (main.tex:145, 178, 191, 392, 427; si.tex:448), convention-dependent.
   Table S1 sums to $185.90, plus printed parts under $10. Its only fastener line
   (si.tex:66, "$5") covers 52 McMaster fasteners of 12 part numbers listed in Table S2. The
   repo's McMaster prices (`cad/full-assembly/components/mcmaster/catalog_rows.json`) give
   $8.19 pro rata (total $189.09 plus PLA, still under $200) or $112.98 for the smallest pack
   of each (about $294 plus PLA). "In single quantities" (main.tex:392) means pack prices for
   these parts. The breadboard that replaces the excluded circuit board is not priced (dropped
   in commit 2dd6bd4). The abstract and conclusions do not say the circuit board is
   excluded. "More than two orders of magnitude" holds against every METTLER system; against
   the $30,120 Chemspeed unit it falls to about 99x with pack prices. Suggested: "about $190
   in parts, excluding the balance and circuit board, with fasteners costed pro rata (about
   $105 more if every fastener pack is bought new)".
2. **si.tex:66, "Fasteners (M3), bulk capacitors, 5"**: Table S2 also needs #10 wood screws,
   M5 screws and locknuts, and M2.5 screws; their pro-rata cost is $8.19.
3. **si.tex:41-42, "vendor links ... in hardware/"**: no links there for the Pico W, the
   Waveshare board or the MG996R servos; the MG996R link is in `cad/full-assembly/BOM.md`.
4. **si.tex:75, "~185"** (rounding): the rows sum to 185.90 (185.85 with unrounded vendor
   prices); either rounds to 186.
5. **si.tex:65, servo "24" for quantity 2**: it is the line total ($12 each, per
   `git show 2dd6bd4`); read as a unit price it gives $209.90. Suggest "2 x 12".
6. **main.tex:176 and si.tex:373, 440, Powder Ranger "within 3 mg"** (rounding): the largest
   error is 3.2 mg (`dosing_organized.csv`). Coumarin 23.9, 4.3 and 11.4 mg, 13.0 s and
   62.2 s all match.
7. **si.tex:136 and main.tex:398, "four perimeters"** (untraceable): the only slices recorded
   (DESIGN-LOG e150 and e156) used 3 walls.

Stale comments, not paper errors: `config.py` still says HD-1810MG servos and a 5 V
solenoid; the `hardware/` doc calls Adafruit #412 a 5 V solenoid; the StepperOnline link in
`BOM.md` now says 9.5 N cm.

## Matched against raw sources

All 12 pin-table rows and the flashing steps (against `config.py` and `main.py`); all 25 rows
of Table S2 and its counts, the 19 build steps, and the 13 numbered parts in Fig. 1b; the
five USAspending amounts and years (USAspending API); the auger measured from its STL (250 x
25 x 21 mm, 8 mm core, 10.42 mm pitch, 44 teeth of module 1 at 78-88 mm, 3 mm exit hole); the
gear ratios (2.2:1 drive, 2:1 tilt); the CHRONECT and Chemspeed specifications on the makers'
pages.

## Untraceable

Table S1 prices (the "as of September 2026" date; the `hardware/` doc says 2026-Q2), Pico W
$6, Waveshare $9 (web price now $6.99), servos $24, headers $10; PLA 260 g and under $10 (an
earlier draft said 350 g); 50 g of salt; the 12 mm hinge offset; printing in under 24 h;
Powder Ranger costs and its 21-vial / 25 min figure (preprint only); the auger module's $300
and 10 h. Summary-only: 146 +/- 11 mg; 75 deg; H2D and A1 mini; the 16:48 gear pair; 3.94 s;
the Waveshare default channels.

## Missing or non-running inputs

Table S1 has no generating script or CSV (derivation only in commit 2dd6bd4 and issues #115
and #128). `hardware/vibration-motor-and-solenoid.md` is for a different build.
`build_auger_comparison.py` needs `origin/` branches; not run, the STL measured instead and
agrees with its CSV.

## Counts

117 rows: 74 match, 9 rounding, 1 mismatch, 7 overstatement, 6 summary-only, 16
untraceable, 4 not-checked. Not reached: si.tex:173-174; "1-10%" at main.tex:176; METTLER
specs (page bot-blocked); the ERM June test; the smaller-auger volumes; the Al 4047 dose
targets; whether CHRONECT really has no purchase record.
