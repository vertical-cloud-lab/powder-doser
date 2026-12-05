# A Bayesian-optimization calibration in place of KONA's 20-run DOE

Follow-up 3 from the Dec 4 meeting ([transcript](transcript.md)): which of our powders, which bulk responses (mass
per revolution plus afterflow, no-flow and tap release), and roughly how many DEM runs.

**Short answer.**

- **Powders.** Salt first: it runs at real size on CPU and has the most data. Then a second coarse powder from the
  battery (barium chloride or calcium lactate). AlSi10Mg comes last, because it needs a GPU and coarse-graining
  ([`PARTICLE_SIZE.md`](PARTICLE_SIZE.md)).
- **Parameters.** Three:
  - sliding friction μs;
  - rolling friction μr;
  - cohesion expressed as a Bond number Bo, which run 35 shows stays put when the stiffness changes, if k is
    scaled as E^(2/3).

  Grain–wall friction is measured on a printed coupon, or becomes a fourth parameter.
- **Responses.**
  - mg/rev at 0, 22.5 and 45° and at three speeds;
  - afterflow, from a stop phase in each run;
  - the no-flow share, from the same outflow record;
  - mass per tap, which needs the tap's motion measured first (question 1).
- **How many runs:**
  - **Benchmark.** On a stand-in doser model, sequential BO reached the noise floor after 21 single-condition runs
    (7 parameter sets × 3 tilts). There its median fingerprint error was 8 %, against 27 % for a KONA-style 20-run
    quadratic design.
  - **For the DEM.** With 3–4 parameters, more conditions per set and more scatter, plan on **10–15 parameter sets,
    i.e. 30–75 DEM runs**. That is about 1.5 to 4 times KONA's 20, for one parameter set that fits every condition
    at once, plus its uncertainty.
  - **Cost for salt.** About 55–140 core-hours at today's stiffness. The E = 2e6 Pa that run 35 recommends for
    calibration costs 2–3× that, so this needs a 16–32-core machine rather than Actions runners.

## What KONA did, and what to keep

- KONA ([`KONA_PARAMETERS.md`](KONA_PARAMETERS.md)) varied four factors on 3 levels in a 20-run quadratic D-optimal
  design: the auger speed and three friction coefficients.
- It fitted a quadratic regression to the angle of repose, the bulk density and the mass flow, and read a
  parameter set off overlaid contour plots, **one set per speed**. The three sets differ (μs,pp 0.52, 0.31 and 0.51
  at 400, 600 and 800 rpm), which is the sign of a model that can't match all speeds with one set of material
  properties. Either the parameters aren't identifiable from those responses, or the quadratic can't follow the
  response surface.
- **Keep:**
  - measured inputs where they can be measured (density by pycnometer, size distribution);
  - a small design;
  - several bulk responses.
- **Change:**
  - one parameter set for all conditions;
  - a flexible emulator (a GP) in place of the quadratic;
  - runs chosen sequentially;
  - a posterior, not a point.

## The benchmark (stand-in model, not DEM)

[`bo_vs_doe.py`](bo_vs_doe.py) runs on the cheap stand-in doser model of runs 28–29
([`doser_standin.py`](../runs/bayes-gp-emulator-mcmc/doser_standin.py)) and compares three ways of spending
simulations.

**Set-up:**

- 12 synthetic powders: true (μs, μr, Bo) in the stand-in's box.
- The measured fingerprint is mg/rev at 0, 22.5 and 45° with 5 % noise.
- Every simulation is one parameter set at one tilt, with 8 % scatter, like a DEM run of under one revolution.

**The three ways:**

- **KONA-style:** a 20-run D-optimal design for a full quadratic in (μs, μr, Bo, tilt) on 3 levels, then the
  quadratic's best joint match to all three tilts.
- **One-shot Sobol + GP:** the same number of runs, space-filling, with a GP per tilt.
- **Sequential BO:** 4 Sobol parameter sets × 3 tilts, then one new parameter set (× 3 tilts) per step, chosen by a
  lower confidence bound on the misfit.

![bo_vs_doe](bo_vs_doe.png)

| Method | Runs | Fingerprint error, median RMS of ln(mg/rev + 1) | Held-out angle-of-repose error, median |
|---|---|---|---|
| KONA-style D-optimal + quadratic | 20 | 0.27 | 7.2° |
| One-shot Sobol + GP | 21 / 30 / 60 | 0.18 / 0.10 / 0.06 | 4.5 / 2.3 / 2.6° |
| Sequential BO | 21 / 30 / 60 | **0.08** / 0.09 / 0.07 | 2.7 / **1.5** / 3.1° |

What it shows:

- **With the same budget, sequential BO gets about 3.5 times closer than the quadratic design** (0.08 against 0.27).
  It spends its runs near the answer, and a GP can follow the flow/no-flow transition that a quadratic smooths away.
- **BO reaches the noise floor after about 7 parameter sets** (21 runs). Beyond that the error stays at 7–9 %, set
  by the 5 % measurement noise and the 8 % simulation scatter. A space-filling design needs 30–60 runs to get there.
- **The fingerprint does not pin the parameters.** The held-out angle-of-repose error stops falling at 1.5–3° and
  even rises again at 60 runs: many (μs, μr, Bo) fit three tilts equally well, and the recommendation wanders along
  that ridge. Run 29 found the same with MCMC (the tilt sweep leaves μr unidentified; a wall-friction test fixes μs
  to ± 0.05). Adding afterflow, the no-flow share and tap release is what should break the ridge, which is why
  they are in the plan.
- **Caveats.**
  - The stand-in is smooth and cheap, and real DEM runs scatter more: #180's per-revolution means carry 5–20 %, and
    in run 35 two initial packings at the same stiffness gave 82 and 157 mg/rev over half a revolution.
  - The KONA-style arm is our reconstruction of the method, not KONA's code.
  - Treat the counts as a rough guide, not a guarantee.

**Bug fixed before these numbers:** the first version's "measured" fingerprint repeated the 0° value at all three
tilts, and its Sobol arm gave every parameter set the same noise draw. The numbers above are from the corrected
script.

## The plan for the DEM

### Powders, in order

| Powder | d50 | Why | Cost per simulated revolution (60 rpm, one core, E = 2e5 Pa) |
|---|---|---|---|
| **Salt** | 425 µm | Real size works on CPU. It has Sam's fingerprint, the 60 campaign doses with 2,467 taps and 58 afterflow events (run 34), #180's afterflow, and it is the process control in the oxidation plan | 22 min (measured, run 35) |
| **Barium chloride** or **calcium lactate** | 300 / 220 µm | Coarse enough for real size on CPU: about 4× and 14× salt's cost (cost ∝ d⁻⁴). Barium chloride is denser and free-flowing (literature AoR 34°); calcium lactate is more cohesive (40°), so it would test whether Bo can be identified | 1.5 h / 5 h |
| **AlSi10Mg** | 42 µm | The powder that matters for the lab. Needs coarse-graining with Bo kept, on a GPU | 1–20 GPU-hours ([`PARTICLE_SIZE.md`](PARTICLE_SIZE.md)) |

- **Sieved fractions of salt** (question 3) would test whether the calibrated μs and μr stay the same when only size
  changes. The parameters are meant to be material properties, so they should.
- **Humid or oxidized versions of one powder** (the oxidation plan) test the reverse: a change in Bo alone.

### Parameters

| Parameter | Range | How |
|---|---|---|
| Sliding friction, grain–grain μs | 0.1–1.0 | calibrated |
| Rolling friction μr (EPSD2) | 0.02–0.6 | calibrated |
| Cohesion as a Bond number Bo | 0–0.1 for salt-sized grains (run 32: Bo ≈ 0.08 already cuts the flow 10×); 0–200 for fine powders (q10) | calibrated. LIGGGHTS' k follows from Bo, grain size and E: Bo ∝ k³/(E*²R), so k ∝ (Bo E*² R)^(1/3) |
| Grain–wall friction μs,pw | 0.2–0.7 | **measured** on a printed PLA/PETG coupon (tilting plate or shear cell), or a 4th calibrated parameter (question 2) |
| Density, size distribution | – | **measured** (pycnometer; laser diffraction or certificate) |
| Young's modulus, restitution | – | **fixed** numerical settings: E from run 35, e = 0.5 (dense, slow flow is insensitive to it) |

### Responses

Every run logs the outflow mass (2.5 ms resolution), the auger torque and axial force, as run 35 does. One run
gives several responses:

| Response | In the DEM | Measured by | Notes |
|---|---|---|---|
| **mg/rev at 0, 22.5, 45°** (30 rpm) | 1 revolution after a ¼-revolution warm-up | protocol C (Sam's battery) | the core of the fingerprint |
| **Speed response** (15, 45, 90 rpm at 22.5°) | 2 extra runs | protocol D | a speed exponent, which KONA's per-speed sets could not reproduce |
| **Afterflow** | stop the auger, run 0.4–0.6 s more | stop events (run 34; #180: 37–54 mg in the twin) | depends on where the flight end stops (#180), so use 2 stop positions or average over them |
| **No-flow share** | share of windows with no grain out, on the balance's time base and resolution | increment logs | only informative near the flow/no-flow edge (0°, cohesive powders); for salt at 22.5–45° it is 0 in the DEM and in the data |
| **Mass per tap** | a short displacement pulse on the housing mesh while stopped | protocol E, 2,467 campaign taps | **needs the tap's amplitude and duration**: an accelerometer on the housing (question 1) |
| **Angle of repose, bulk density** | separate cheap decks (`dem-liggghts-aor`, `dem-liggghts-tap`) | #205 test 1, tap density | held out for validation, not fitted |

### Method

1. **Initial design:** 4–6 parameter sets from a Sobol sequence, each run at all conditions.
2. **Emulator:**
   - one GP per response, with the condition (tilt, speed) as an input;
   - fitted in log units for the masses;
   - a learned noise term for the DEM's scatter.
3. **Next point:** the parameter set with the lowest lower confidence bound on the joint misfit to all responses
   (as in the benchmark), or the BOLFI form: expected improvement on the log-likelihood.
   - One parameter set per step, simulated at every condition in parallel. The conditions are independent runs, so
     a step takes as long as one run.
4. **Stop** when the best misfit is at the measurement's own scatter (salt: 5–10 % between sessions, run 34) and
   two steps in a row don't improve it.
5. **Posterior:** MCMC on the final emulator (run 29's set-up), reporting μs, μr and Bo with intervals and their
   correlations. Where a parameter stays unidentified, say so rather than reporting a point.
6. **Validate** on held-out responses: the angle of repose, tap density, and a held-out tilt or speed.

**Amortizing across powders.**

- The emulator's runs belong to a grain size and density, not to a powder.
- Powders that share the twin's grains (salt and sieved salt) reuse every run, and only the sequential steps are
  new: about 5 parameter sets per extra powder.
- A powder of another size needs its own runs, unless size and density become emulator inputs, which costs more
  runs up front.

### How many runs, and what they cost

| | Salt (real size) |
|---|---|
| Parameter sets | 10–15 (benchmark: 7 for 3 parameters; plus margin for a 4th parameter and DEM scatter) |
| Runs per set | 3 (tilts) to 5 (tilts + 2 speeds) |
| **DEM runs** | **30–75** |
| Simulated time per run | 2 revolutions after a ¼-revolution warm-up, because run 35 found half-revolution windows scattering up to 1.9× between initial packings, plus 0.12 s settle and a 0.5 s stop: about 5.1 s at 30 rpm (the speed of the measured fingerprint), 2.9 s at 60 rpm, 9.6 s at 15 rpm |
| Core-hours at E = 2e5 Pa (1,335 s per simulated second on one busy core, run 35) | **about 55–140** |
| Core-hours at E = 2e6 Pa (run 35's recommendation for calibration; 2.1× the wall time on one core, 3.2× the steps) | **about 120–450** |
| On this runner (2 physical cores) | 50–190 h at 2e6 Pa: 17–60 three-hour jobs, which is impractical |
| On a 32-core workstation | 4–14 h at 2e6 Pa |

- Run 35 recommends a tenfold stiffer E for calibration, which is already in the 2e6 Pa row (Δt ∝ E^-1/2).
- The tap phase adds a few tenths of a second per run.
- For AlSi10Mg at λ = 2–4, the same 30–75 runs are 50–2,000 GPU-hours (PARTICLE_SIZE.md). That is why the cheap
  multi-fidelity route matters there: many runs at λ = 4, a few at λ = 2 to correct them.
- For comparison, the literature (Edison q17) puts GP-surrogate DEM calibrations at about 50 runs (Katagiri et al.
  2025, AM powder spreading) and recommends 50–100 in total. Our 30–75 sits at the low end because each run gives
  several responses and the runs are chosen one step at a time.

## What is needed before starting

- Run 35's conclusions ([`../runs/dem-stiffness-check`](../runs/dem-stiffness-check)):
  - E = 2e6 Pa for calibration runs;
  - cohesion carried as Bo, with k ∝ E^(2/3);
  - at least 2 revolutions per run, because half-revolution windows scatter up to 1.9× between initial packings.
- **One measured fingerprint per powder,** taken in one session with its scatter. Run 34 showed that salt drifted
  14–17 % in a week, so the targets should come from the same jar and session as the validation tests (run 34's
  campaign `PLAN.md`).
- A stop phase and a tap phase in the twin's deck. The stop phase is a small change (`stop_s` already exists in the
  driver). The tap needs the motion (question 1).

## Questions for Sterling

1. **Tap motion:** can we put an accelerometer on the housing, or get the solenoid's stroke and the housing's mass,
   so the twin can reproduce a tap? Without it, mass per tap can't be a calibration target.
2. **Grain–wall friction:** measure it on a printed coupon (tilting plate, quick), or calibrate it as a fourth
   parameter (about 3–5 more parameter sets)?
3. **Second powder:**
   - sieved salt fractions (tests transfer across size);
   - barium chloride (density);
   - or calcium lactate (cohesion at real size)?
4. **Compute:** at 2e6 Pa the salt calibration is 120–450 core-hours, or 17–60 three-hour Actions jobs. Is there a
   lab or cluster machine with 16–32 cores (4–14 h)?
