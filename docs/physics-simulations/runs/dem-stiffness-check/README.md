# Run 35: does the softened stiffness change what the DEM predicts? (Dec 4 follow-up 2)

Sterling asked on #196 (Dec 4 meeting follow-ups) for the stiffness check from the KONA comment's "not done" list,
"before anything else leans on the DEM".

**Why it matters.**

- Every LIGGGHTS run in this survey, and #180's auger twin, uses E = 2e5 Pa for salt grains. That is about 10⁵
  times softer than NaCl, and 130 times softer than KONA's grains.
- Softening shortens the run, because the time step grows as E^-1/2.
- Edison q15 (secondary sources on Lommen et al. 2014 and Katterfeld et al. 2019) puts the range where bulk flow
  stops depending on stiffness at E or G of 10⁷–10⁸ Pa and above, with overlaps under about 0.3 %.

This run varies E by 100× in two decks and leaves everything else alone.

## Set-up

**The twin** ([`stiffness.py`](stiffness.py), [`run_case.py`](run_case.py) and [`geometry.py`](geometry.py), from
[`../heldout-powders`](../heldout-powders)):

- **Case.** #180's rig case `rig_t27p5_r60`: 27.5° tilt, 60 rpm, about 29,000 salt-sized grains (0.36, 0.43 and
  0.49 mm), and the CAD cone exit with the core tip inside the 3 mm hole.
- **Run.** Settle 0.12 s with the exit plugged, then 0.75 revolution, with dry contacts (μpp 0.5, μpw 0.4, EPSD2
  μr 0.3, e 0.5, ν 0.3). The walls take the grains' E.
- **Stiffness.** E = 2e5, 2e6 and 2e7 Pa, at a time step of 0.3 of the smallest grain's Rayleigh time (31, 9.8 and
  3.1 µs).
- **Repeat.** A second random initial packing (seed 2) was run at 2e5 and 2e6 Pa, to measure how much one run
  scatters.
- **New in the deck.** `fix mesh/surface/stress` on the auger, for its axial force and its torque about the axis.

**The angle of repose** ([`aor_stiffness.py`](aor_stiffness.py)):

- **Deck.** The [`../dem-liggghts-aor`](../dem-liggghts-aor) deck: 4000 grains poured onto a 12 mm base.
- **Stiffness.** The same three E, with Δt at 0.2 of the Rayleigh time (the deck's own rule).
- **Three cohesion settings at each E:**
  - dry;
  - SJKR with the cohesion energy density fixed at k = 6000 J/m³;
  - k scaled to keep the pull-off Bond number at about 5.
- **Why k has to be scaled.** For two equal spheres the SJKR pull-off force is (4/27)A³/B², with A = kπR and
  B = (4/3)E*√R*, so Bo ∝ k³/E*². Keeping Bo needs **k ∝ E^(2/3)**: 6000, 27,850 and 129,266 J/m³.
- **Repeat.** Each Bo ≈ 5 case was also poured with a second seed.

[`analyse.py`](analyse.py) reads the outflow logs and particle dumps. It writes [`result.json`](result.json) and
[`stiffness_check.png`](stiffness_check.png), and folds in [`aor_stiffness.json`](aor_stiffness.json).

![stiffness check](stiffness_check.png)

## In short

- **Overlaps follow Hertz (∝ E^-2/3), and E = 2e5 Pa fails the usual rule.**
  - In the settled bed the mean overlap is 0.44 % of the pair diameter at 2e5 Pa (maximum 4.6–4.9 %). It is
    0.098 % at 2e6 Pa (maximum 1.0–1.3 %) and 0.022 % at 2e7 Pa (maximum 0.27 %).
  - q15's rule of thumb is under about 0.3 %: 2e6 Pa meets it on the mean, and 2e7 Pa everywhere.
- **The soft bed packs about 3 % denser.** The solid fraction of the settled bed is 0.570 at 2e5 Pa, 0.554 at 2e6 Pa
  and 0.550 at 2e7 Pa, and the same to ±0.001 for the second packing. Mass per revolution goes with bulk density, so
  the soft twin should over-deliver by about 3 %. That is a real bias, but small next to everything else below.
- **The loads on the auger don't depend on stiffness.** At every E and both seeds:
  - torque about the axis is 85.2–86.4 µN·m;
  - axial force is 12.20–12.30 mN.
- **Delivery over half a revolution is dominated by run-to-run scatter, not by E.**
  - Two random initial packings at the same stiffness gave 150 and 132 mg/rev at 2e5 Pa, and 82 and 157 mg/rev at
    2e6 Pa. The means by E are 141, 119 and 116 mg/rev, all inside that spread.
  - The first quarter revolution is the same at every E (11–12 mg). After that the slug-per-revolution flow #180
    describes takes over, and single eighths of a revolution range from 2 to 23 mg.
  - The check cannot resolve a stiffness effect on delivery smaller than about ±30 %. #180's longer windows
    (1.25 revolution) scattered ±17 %.
- **Cohesion has to be carried as a Bond number, not as k.**
  - With k fixed at 6000 J/m³, raising E removes the cohesion (Bo ∝ E^-2). The heap goes from 36.0° (2e5 Pa, mean
    of two pours) to 28.6° at 10× and 22.9° at 100×, which is the dry value.
  - With k ∝ E^(2/3), so Bo ≈ 5 at every E, the heap is 36.0°, 30.7° and 36.2° (means of two pours). Two pours at
    the same E differ by 3–6°.
  - At 100× the match is within 0.2°. The 10× pair is 5° lower on both the cone fit and the iso-height angle. That
    is not monotonic in E, so most likely pour-to-pour scatter, but two pours can't rule out a residual.
  - The dry heap rises 1.8° over 100× (21.1, 22.4, 22.9°; one pour each, sector spread 1.3–2.1°).
- **Nothing leaked through the mesh:** no grain reached the solid core at any E.

**What it means for the DEM work so far and next:**

1. **The survey's DEM answers stand at E = 2e5 Pa** for the questions they addressed: factor-of-two comparisons,
   flow versus no flow, and trends with tilt. Torque, axial force, delivery within its scatter and the dry heap
   don't move measurably.
2. **For a calibration that aims at 5–10 %, use E = 2e6 Pa.** It puts the mean overlap at 0.1 % and the packing
   within 0.7 % of the 2e7 Pa bed. It costs 3.2× the steps (2.1× the wall time measured here on one core).
3. **Every cohesion value in this survey is tied to E = 2e5 Pa** (k = 6000 J/m³, run 32's Bo ≈ 0.08, and so on).
   Carry it as a Bond number and rescale k ∝ E^(2/3) whenever E changes.
4. **The larger problem for calibration is the run-to-run scatter of delivery.** Simulate at least 2 revolutions
   per run, or several initial packings, and give the emulator a noise term that matches. This raises the cost in
   [`../../dec4-followups/BO_CALIBRATION.md`](../../dec4-followups/BO_CALIBRATION.md).

## Results

**The twin** (27.5°, 60 rpm, dry; the delivery window runs from ¼ to ¾ revolution after the exit opens, ¼ to 0.70 for 2e6 seed 2, which the runner's 30-minute limit on background jobs stopped at 0.70 revolution):

| E (Pa) | Δt (µs) | Wall (min) | mg/rev, ¼–¾ rev | mg in ¾ rev | Torque (µN·m) | Axial force (mN) | Settled overlap, mean / 99th pct / max (% of d) | Overlap while turning, mean / max | Solid fraction, settled bed | Grains in the core |
|---|---|---|---|---|---|---|---|---|---|---|
| 2e5 | 30.9 | 19 | 150.0 | 87.0 | 85.2 | 12.20 | 0.443 / 1.92 / 4.61 | 0.570 / 5.21 | 0.570 | 0 |
| 2e5 (seed 2) | 30.9 | 19 | 131.5 | 76.9 | 85.3 | 12.24 | 0.442 / 1.91 / 4.93 | 0.574 / 5.13 | 0.569 | 0 |
| 2e6 | 9.8 | 41 | 82.2 | 51.6 | 85.3 | 12.30 | 0.098 / 0.47 / 1.02 | 0.135 / 1.48 | 0.554 | 0 |
| 2e6 (seed 2) | 9.8 | – | 156.6 | 81.3 | 86.4 | 12.22 | 0.098 / 0.47 / 1.27 | 0.135 / 1.41 | 0.554 | 0 |
| 2e7 | 3.1 | 61 | 115.8 | 69.0 | 85.4 | 12.29 | 0.022 / 0.11 / 0.27 | 0.032 / 0.50 | 0.550 | 0 |

Mass in each eighth of a revolution after the exit opens (mg):

| E (Pa) | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 2e5 | 4.9 | 7.1 | 21.4 | 18.9 | 13.2 |
| 2e5 (seed 2) | 4.8 | 6.3 | 15.7 | 17.1 | 22.4 |
| 2e6 | 4.4 | 6.2 | 12.9 | 15.7 | 2.4 |
| 2e6 (seed 2) | 4.9 | 6.4 | 19.9 | 14.6 | 23.4 |
| 2e7 | 4.6 | 6.6 | 10.6 | 17.4 | 19.6 |

**The angle of repose** (4000 grains; cone fit of the heap, ± its spread between sectors; the iso-height angle is a second measure):

| E (Pa) | Dry | k = 6000 J/m³ (Bo falls as E⁻²) | k ∝ E^(2/3), Bo ≈ 5: pour 1 | pour 2 | Iso-height angle, Bo ≈ 5 (pours 1, 2) |
|---|---|---|---|---|---|
| 2e5 | 21.1° ± 1.3 | 34.5° ± 4.4 (Bo 4.9) | 34.5° ± 4.4 | 37.5° ± 4.6 | 45.4°, 47.9° |
| 2e6 | 22.4° ± 2.1 | 28.6° ± 3.5 (Bo 0.049) | 27.5° ± 4.9 | 33.8° ± 5.0 | 41.5°, 41.7° |
| 2e7 | 22.9° ± 1.4 | 22.9° ± 1.8 (Bo 0.00049) | 33.3° ± 2.3 | 39.1° ± 4.0 | 44.8°, 46.8° |

## Limits of this check

- One tilt and speed (27.5°, 60 rpm), dry salt only, and 0.75 revolution per run (0.70 for 2e6 seed 2). Two
  initial packings at most, and only at 2e5 and 2e6 Pa.
- The twin's grains have no cohesion. Cohesion was tested only in the angle-of-repose deck.
- The walls take the grains' stiffness in both decks. Real PLA (about 3.5 GPa) is stiffer than any E tested here.
  Wall stiffness matters less than grain stiffness once it is much larger, but it is not tested separately.
- q15's 0.3 % rule comes from secondary sources. Its primary papers (Lommen et al. 2014, Katterfeld et al. 2019)
  were not read.

## Rerunning

```bash
python stiffness.py run twin_E2e5            # one case per process; twin_E2e6, twin_E2e7 (2 MPI ranks),
                                             # twin_E2e5_s2, twin_E2e6_s2
python aor_stiffness.py run aor_E2e5_dry ... # see `python aor_stiffness.py list`
python aor_stiffness.py summarize            # -> aor_stiffness.json
python analyse.py                            # -> result.json, stiffness_check.png
```

Scratch output goes to `/tmp/sims-scratch/dem-stiffness-check` (override with `SCRATCH` / `SCRATCH_AOR`).

Wall times on this runner were measured while up to five cases shared its 4 vCPUs (2 physical cores):

- twin: 19 min at 2e5 Pa and 41 min at 2e6 Pa on one core; 61 min at 2e7 Pa on two ranks;
- angle of repose: 1, 2.5 and 7 min per pour at the three stiffnesses.
