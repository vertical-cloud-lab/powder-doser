# Surface oxidation as a powder property: an experiment plan

Follow-up 5 from the Dec 4 meeting ([transcript](transcript.md), 19:05 to 23:05): "dose in an inert environment,
expose the powder to air, then dose again in the inert environment, so oxidation is the only change", with repeats
across separately printed copies of one auger rather than insisting on the same auger.

**Status:** a plan only. Nothing has been dosed, and the open questions at the end need answers before a pilot.

## What the literature says first (Edison q16)

[q16](../edison/q16_surface_oxidation_flow.answer.md) (LITERATURE_HIGH, sent and answered on 5 Dec) changes the
design. In short:

- **Commercial gas-atomized AlSi10Mg is already oxidized.** It carries a native Al₂O₃ film of about 4 nm (XPS) and
  500–670 ppm oxygen (inert gas fusion) as received (Raza et al. 2021; Fedina et al. 2022).
- **That film stops growing on its own within seconds to minutes at room temperature.** It self-limits at 1–2 nm in
  dry oxygen and 2–5 nm in air (Cabrera–Mott; Gorobez et al. 2021).
- **Dry or moderately humid air adds almost nothing over days.** Aluminium micropowder kept 4 days at 50 % RH showed
  no measurable thickening; 4 days at 95 % RH grew it from 5–6 nm to about 8 nm, partly as oxyhydroxide that went
  away again on drying (Lienhard et al. 2020). Provo's indoor air (15–40 % RH) is drier than either.
- **What changes flow after air exposure is mostly adsorbed water, not oxide.** Moisturised AlSi10Mg (72 h at 80 %
  RH, 50 °C) stopped flowing through a Hall funnel (Cordova et al. 2020). Steel powders' FT4 flow energy rose about
  50 % at 80 % RH (Marchetti et al. 2021). Drying largely reversed such changes.
- **No study has inferred an oxide change, as distinct from a moisture change, from bulk flow** (DEM-based or
  otherwise), and no model predicts oxide growth on Al-Si-Mg powder from composition, temperature and humidity.

**What this means for the plan:**

1. With commercial AlSi10Mg, "inert, air, inert" in Provo's air would most likely show **no oxide effect at all**.
   The cycle itself, and any moisture picked up, would be the only changes. That makes it a good *null control*,
   not a test of oxidation.
2. A real oxidation contrast needs powder that has **never seen air**: Al 4047 atomized in the lab and kept under
   argon from the atomizer to the glove box, if that is possible (question 1). The first air exposure then forms the
   native film, a change from roughly 0 to 2–5 nm.
3. Moisture has to be separated from oxide by design: a dry-air arm, a humid arm, and a drying step.
4. **Safety:** fine aluminium that has never been passivated can heat up or ignite when it first meets air. Industry
   passivates it by bleeding oxygen in slowly. The "air exposure" step for never-exposed powder therefore has to be
   a controlled passivation, agreed with whoever is responsible for the lab's safety (question 6), on top of the
   #141 rules.

## The experiment

### Powders

| Powder | Role | Expected change on air exposure |
|---|---|---|
| **Al 4047 from the lab's atomizer, never exposed to air** | The oxidation test | Native oxide forms (about 0 → 2–5 nm); the largest contrast available |
| **Commercial AlSi10Mg** (in the lab) | Null control: already passivated | None from oxide in dry air; some from moisture |
| **Table salt** | Process control: cannot oxidize, and takes up no water below about 73 % RH (run 27) | None. Any change measures the handling cycle itself |

### Arms

Each powder lot is split into portions after the first ("before") dosing. Every portion goes through the same
handling, so only the gas it sits in differs.

| Arm | Between the two inert dosings | What it isolates |
|---|---|---|
| **Sham** | Spread as a thin layer (≤ 2 mm) in an open dish, kept in the glove box for the same time | The handling cycle, time, and any drift |
| **Dry air** | Same dish in a desiccator of dry air (< 5 % RH), outside the box | Oxide growth without water |
| **Lab air** | Same dish in the lab (log RH and T; Provo indoor air, 15–40 % RH) | What actually happens when powder is left out |
| **Humid** (optional) | Same dish over a saturated salt solution (about 75–85 % RH) | Moisture and hydroxide; the effect q16 expects to dominate |
| **Humid, then dried** (optional) | Humid arm, then vacuum-dried (85 °C, 12 h, as Cordova et al.) before going back in | Which part of the humid change is reversible water |

Exposure time: 24 h first (q16: the native film forms within minutes, so 24 h is long enough for it, and short
enough to repeat). Add 7 days only if 24 h shows a change.

### Augers: repeats across printed copies

- Print **4 copies of one auger** from the same STL (commit hash recorded), on the same printer and nozzle, with the
  same slicer profile and filament spool. Label them A–D.
- **Measure each exit before use:** bore and core-tip position, by calliper or a photo against a scale (#180: moving
  the core tip by 1 mm doubles delivery in the DEM). This is also the first measurement of how much printed copies
  differ, which issue 210 and PR 131 need anyway.
- **Pair everything within an auger.** Each portion is dosed before and after exposure on the *same* auger, so the
  print-to-print difference cancels. Each auger gets one portion of every arm of one powder, in a random order. An
  auger stays with one powder for the whole study, so no cleaning is needed between doses of the same powder.
- Weigh each auger empty, loaded, and after emptying, so the unexposed powder left inside (carry-over) is known.

### Each dosing (under argon, in a glove box)

1. Load the portion to a fixed mass (a fixed fill level; #140 measured a 1.8-fold fill-level effect).
2. Run the fingerprint: protocol C (6 revolutions at 0, 22.5 and 45°, 30 rpm), protocol D (15, 45, 90 rpm at
   22.5°), protocol E (taps), and three stop-and-wait events for afterflow.
3. If the angle-of-repose stand can go in the box, photograph the heap the doser builds (#205 test 1).
4. Log the box's O₂ and H₂O (ppm), temperature, the auger ID, and the times out of and back into the box.

### Independent checks of the surface

| Measurement | What it shows | Sensitivity (q16) |
|---|---|---|
| Oxygen by inert gas fusion (e.g. LECO ONH) on a 0.1–1 g split of each portion | Bulk oxygen, ppm | Detects 1–10 ppm; changes of 50–700 ppm are expected after real exposures |
| XPS of the Al 2p peak, metallic vs oxidised | Oxide thickness | ±0.2–0.3 nm; resolves a 2–3 nm change |
| Loss on drying (150 °C) or TGA | Adsorbed water | Enough for the expected moisture; cannot tell oxide from hydroxide |
| SEM of a few grains | Shape, satellites, fines; agglomerates after the humid arm | Qualitative |

These are the ground truth the doser is being tested against: the question is whether the dosing fingerprint (and
the DEM parameters inferred from it) moves when, and only when, the surface measurements do.

### How many repeats

The effect is the difference-in-differences: (after − before) in an exposed arm minus (after − before) in the sham
arm, on log mg/rev at each tilt, and on afterflow and mass per tap. With the auger as a block:

- What limits the comparison is how repeatable one auger is between two sessions on the same powder. Six
  revolutions pin one session's mean to about 1.6 % for AlSi10Mg (4 % scatter per revolution at 45°, Sam's battery),
  but salt drifted about 10 % between days and with fill (run 34), which is why the plan fixes the fill and runs the
  sham arm alongside.
- If session-to-session repeatability is about 5 %, **3 augers** detect a change of about 12 % in mg/rev
  (two standard errors), and **5 augers** about 9 %. q16's moisture analogues are 20–50 %; nobody knows the size of
  a pure oxide effect.
- So **start with a pilot** that measures that repeatability: salt and AlSi10Mg, sham arm only, on all 4 copies.
  It costs a day in the box and answers "how different are printed copies?" at the same time.

### Analysis

- A mixed model on log mg/rev: tilt, arm × phase as fixed effects, auger and portion as random effects. Report the
  arm × phase contrasts with intervals.
- Then the physics: calibrate effective sliding friction and cohesion (as a Bond number) before and after with the
  same emulator ([`BO_CALIBRATION.md`](BO_CALIBRATION.md)), and report the shift with its uncertainty. For a 45 µm
  powder this needs the coarse-grained or GPU DEM of [`PARTICLE_SIZE.md`](PARTICLE_SIZE.md), so it comes after the
  measurements, not before.
- **Simulating oxide growth itself** (Sterling at 19:05): q16 found no model that predicts oxide thickness on
  Al-Si-Mg powder from composition, temperature and humidity, only Cabrera–Mott and logarithmic laws for clean
  aluminium with fitted constants. Building one is a separate project. For this study the measured oxygen and XPS
  numbers stand in for it.

## Order of work

1. Answer the open questions below.
2. Print and measure 4 auger copies.
3. Pilot: sham arm with salt and AlSi10Mg on all 4 augers (repeatability; print-to-print spread).
4. AlSi10Mg: sham, dry air, lab air (and optionally humid and humid-then-dried), 24 h each, with oxygen and loss on
   drying on every portion. Expect a null result from oxide; this checks the method can return one.
5. Never-exposed Al 4047, if it can be made: sham and a controlled passivation, with oxygen and XPS.
6. DEM calibration of the before and after fingerprints.

## Open questions for Sterling

1. **Can the atomizer deliver Al 4047 that has never seen air,** collected and moved under argon into a glove box?
   Without that, the study measures moisture and handling, not oxidation.
2. **Which glove box?** The doser ran wirelessly in the Lessard lab's box at the U of U in July (#117, #131), and in
   May the lab's own inert volume was "one to two months" away (`docs/candidate-powders.md`). Is it running, and does
   it log O₂ and H₂O?
3. **Oxygen and XPS:** is there access to inert gas fusion (LECO) and XPS at BYU, or should they go out?
4. **Exposure:** lab air only, or also the humid and dry-air arms? The literature says the humid arm is where a
   change is most likely; the dry-air arm is where an oxide-only change would show.
5. **The device in the box:** in July it "slowly pulled itself apart while running". Has that been fixed?
6. **Safety sign-off** for exposing never-passivated aluminium powder to air.
