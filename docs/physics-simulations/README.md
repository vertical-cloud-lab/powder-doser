# Physics-based simulations for the doser and the powder tests

Requested on PR #184 ([comment](https://github.com/vertical-cloud-lab/powder-doser/pull/184#issuecomment-6537306678)):
find which physics-based simulations could be run for what the optimization paper (#179, PR #184) and the
28 Oct meeting discuss, using a series of Edison queries and full texts read through the doser Pi, then
attempt to run **all** of the methods found.

| Folder / file | What |
|---|---|
| [`LITERATURE.md`](LITERATURE.md) | The 21 method families found, where each is used, which doser question it could answer, and the open-source codes |
| [`edison/`](edison/) | The nine Edison queries ([`run_queries.py`](edison/run_queries.py)). The key was refused with 403 in the session that wrote them ([`STATUS.md`](edison/STATUS.md)); after the key was rotated they were sent at 03:00 UTC from a session on #196, and their answers land here |
| [`fulltext/`](fulltext/) | Headed-Chrome reader that opens open-access papers through the Pi with pointer moves and clicks ([`fetch_fulltexts.py`](fulltext/fetch_fulltexts.py)); [`manifest.json`](fulltext/manifest.json) pins what was read (texts not committed) |
| [`citation-network/`](citation-network/) | El Kassem et al. (*KONA* 2021), the closest auger-dosing precedent: its references, its 21 citing works, key figures read through the Pi, and Edison q12–q13 on what is left new |
| [`dec4-followups/`](dec4-followups/) | The six follow-ups from Sterling's Dec 4 meeting: KONA's DEM parameters next to ours, a Bayesian-optimization calibration plan, real particle size, a surface-oxidation experiment plan, journals, and the questions that need a decision ([`README.md`](dec4-followups/README.md)) |
| [`runs/<id>/`](runs/) | One folder per simulation attempt: inputs and scripts to rerun, `README.md`, `result.json`, figure, and an animation where the run evolves in time |
| [`results.md`](results.md), [`results.json`](results.json) | All runs in one table, built by [`collect_results.py`](collect_results.py) |

## Results

31 runs, 24 ran and 7 partly (reduced scale or one part failing), plus four follow-ups (below): run 32 on held-out powders, run 33 on machine-learning models between properties and dosing, run 34 on a BO campaign's doses as data, and run 35, the stiffness check asked for after the Dec 4 meeting. Animations and figures are in each folder; the PR description (#196) shows them all.

| # | Family ([catalog](LITERATURE.md)) | Run | Code | Status | Headline |
|---|---|---|---|---|---|
| 1 | DEM: auger twin | [`dem-liggghts-auger-short`](runs/dem-liggghts-auger-short) | LIGGGHTS 3.8 | ran | #180 rig case reruns here. A quarter turn delivers 16.7 mg dry (#180: 12 mg) and 0.13 mg (one grain) cohesive |
| 2 | DEM on a standard test | [`dem-liggghts-aor`](runs/dem-liggghts-aor) | LIGGGHTS 3.8 | ran | Angle of repose 21.9° ± 1.4° dry, 39.3° ± 3.6° cohesive |
| 3 | DEM on a standard test | [`dem-liggghts-drum`](runs/dem-liggghts-drum) | LIGGGHTS 3.8 | ran | Dynamic angle 39.2° ± 4.4° dry; cohesive slab avalanches from 62° to 25° (± 12.4°) |
| 4 | DEM on a standard test | [`dem-liggghts-hall`](runs/dem-liggghts-hall) | LIGGGHTS 3.8 | ran | Hall 138 s/50 g (Beverloo: 0.358 g/s, DEM 0.363), Carney 17.4 s/50 g; cohesive Hall jams after 56 grains |
| 5 | DEM on a standard test | [`dem-liggghts-tap`](runs/dem-liggghts-tap) | LIGGGHTS 3.8 | ran | Hausner ratio 1.07 dry, 1.16 cohesive (30 taps; cohesive still compacting) |
| 6 | DEM on a standard test | [`dem-liggghts-shear`](runs/dem-liggghts-shear) | LIGGGHTS 3.8 | ran | At 50–200 Pa: dry c = 6.6 Pa, φ = 24.8°, *ff*<sub>c</sub> 20.8; cohesive c = 11.9 Pa, φ = 32.3°, *ff*<sub>c</sub> 13.8 |
| 7 | DEM: spreading | [`dem-liggghts-spread`](runs/dem-liggghts-spread) | LIGGGHTS 3.8 | ran | Dry layer φ 0.34, 90 % coverage. Cohesive: no layer on a smooth plate; φ 0.26, 72 % coverage on a cohesive one |
| 8 | DEM: liquid bridges | [`dem-liggghts-capillary`](runs/dem-liggghts-capillary) | LIGGGHTS 3.8 | ran | `easo/capillary/viscous` works; wet heaps (Bo of order 100) build columns and clumps, not cones |
| 9 | DEM → μ(I) | [`dem-lammps-shear-mui`](runs/dem-lammps-shear-mui) | LAMMPS 2024 | ran | μ(I) from 0.493 to 0.568, μ<sub>s</sub> 0.488; JKR (Bo ≈ 10) lifts μ by about 0.1 and gives c ≈ 8.4 Pa |
| 10 | DEM: charging | [`dem-lammps-charge`](runs/dem-lammps-charge) | LAMMPS 2024 | ran | 1×10⁻⁵ C/kg barely changes the bed; 1×10⁻⁴ C/kg stops a dense bed forming (partly a cutoff artefact) |
| 11 | DEM: liquid bridges | [`dem-yade-capillary`](runs/dem-yade-capillary) | Yade (daily) | partial | Collapsed height H/H₀ 0.07 dry, 0.25 at 0.1 % water, 0.33 at 1 %. The dry baseline lacks rolling resistance (broken in this contact law) |
| 12 | DEM on a standard test | [`dem-yade-directshear`](runs/dem-yade-directshear) | Yade (daily) | ran | Periodic triaxial at 50–400 Pa: peak 47°, residual 44°; no cohesion above ± 20 Pa noise at Bo 5 or 50 |
| 13 | DEM: orifice | [`dem-mercurydpm`](runs/dem-mercurydpm) | MercuryDPM (source) | partial | 5.9 d orifice clogs after 112 grains; 8.2 d flows at 0.84 × Beverloo |
| 14 | DEM: orifice | [`dem-chrono-cpu`](runs/dem-chrono-cpu) | PyChrono 10 (SMC) | ran | 1.9–15 g/s through 5.5–10 mm; Beverloo fit C 0.61, k 1.18 |
| 15 | DEM: grain shape | [`dem-nonspherical`](runs/dem-nonspherical) | Yade (daily) | partial | Heap angle 28.5° spheres, 37.7° spheres + rolling resistance, 40.3° cube clumps; LIGGGHTS superquadrics not runnable in the Debian build |
| 16 | Contact dynamics | [`contact-dynamics`](runs/contact-dynamics) | LMGC90 (source) | partial | 2D silo: 4 d jams, 5–10 d flow; 2D Beverloo C = 0.87, k = 1.23 |
| 17 | CFD–DEM | [`cfd-dem`](runs/cfd-dem) | OpenFOAM v1912 DPMFoam | partial | MFiX not installable. A 100 µm AlSi10Mg plug falls 28 mm in 80 ms with air (76 ms vacuum, 93 ms for one isolated grain) |
| 18 | DEM–FEM | [`dem-fem-coupling`](runs/dem-fem-coupling) | 4C (Docker) | partial | An 11 mg dose hitting a compliant pan: 0.38 mm sag at 28 ms, then rebound above flat. Stopped at 48 of 70 ms |
| 19 | DEM: tribocharging | [`dem-tribocharge-numba`](runs/dem-tribocharge-numba) | own numba DEM | ran | Charge saturates in 0.75 rev: 27.5 µC/kg in dry air, 14.2 in argon; 5.2 % vs 4.0 % of grains held on the wall |
| 20 | MPM | [`mpm-taichi`](runs/mpm-taichi) | Taichi 1.7.4 | ran | Column runout 3.06 (c = 0) vs 1.11 (c = 100 Pa). The silo did **not** follow the 3/2 law at this resolution (a finer grid more than doubled the flow) |
| 21 | SPH | [`sph-granular`](runs/sph-granular) | own numba WCSPH | ran | Runout 4.23 vs 1.35; agrees with MPM. PySPH 1.0b2 built but has no granular scheme |
| 22 | FEM plasticity | [`fem-druckerprager`](runs/fem-druckerprager) | own Q8 FEM | ran | An arch over a 3 mm slot holds above c ≈ 13.5 Pa (φ 34°), i.e. *ff*<sub>c</sub> below about 7.9 at 400 Pa |
| 23 | μ(I) and non-local | [`mui-rheology`](runs/mui-rheology) | own numpy | ran | Bagnold profiles to 10⁻⁵. Non-local model: a 2.5 d layer of salt-like powder stops at 37.4°, a 15 d layer at 34.1° |
| 24 | Closed form | [`analytic-orifice-screw`](runs/analytic-orifice-screw) | own numpy | ran | Annulus-limited Beverloo, no fit: 0 / 136 / 149 / 185 mg/rev against measured 28 / 108 / 105 / 195 |
| 25 | Cellular automata | [`ca-avalanche`](runs/ca-avalanche) | own numba | ran | Oslo model verified (τ 1.550); feeder CA: cohesion makes bursts 2.7× larger |
| 26 | Monte Carlo packing | [`mc-packing`](runs/mc-packing) | own numba | ran | Salt PSD: poured 1262 kg/m³, dense 1370 kg/m³, Hausner analog 1.085 |
| 27 | Moisture | [`moisture-sorption`](runs/moisture-sorption) | own scipy | ran | Pure NaCl: no change in flow below about 73.5 % RH; bridges and Bo ≈ 40–130 from 75 % RH |
| 28 | Bayesian SMC | [`bayes-grainlearning`](runs/bayes-grainlearning) | GrainLearning 2.0.5 | ran | 240 evaluations of a stand-in model: μ<sub>s</sub> 0.62 ± 0.02, Bo 0.017 ± 0.013 |
| 29 | Emulator + MCMC | [`bayes-gp-emulator-mcmc`](runs/bayes-gp-emulator-mcmc) | scikit-learn + emcee | ran | The tilt sweep alone leaves rolling friction unidentified; a wall-friction test fixes μ<sub>s</sub> to ± 0.05 |
| 30 | Learned simulator | [`gns-gnn-simulator`](runs/gns-gnn-simulator) | GNS (PyTorch) | partial | Trained 13 min on 45 DEM runs: runout −6 % / +20 % in range; blew up out of range |
| 31 | PINN (extra) | [`surrogate-pinn`](runs/surrogate-pinn) | PyTorch | ran | Janssen stress: forward error ≤ 3.3 %; inverse K·μ<sub>w</sub> 0.199 ± 0.004 (truth 0.2) |
| 32 | Follow-up: held-out powders | [`heldout-powders`](runs/heldout-powders) | LIGGGHTS 3.8 + numpy | ran | #180 twin vs Sam's salt with no fit: 286 vs 265 mg/rev (45°), 138 vs 146 (22.5°). Literature AoR → DEM path → mg/rev predicts held-out powders as well as an AoR regression (RMSE 0.71 vs 0.74 log₁₀), not better |
| 33 | Follow-up: ML, properties ⇄ dosing | [`ml-property-dose`](runs/ml-property-dose) | scikit-learn | ran | Leave one powder out, 12 powders: the fingerprint predicts AoR (RMSE 3.0–3.5°, mean 5.9°) and nothing else; AoR predicts flow / no flow (11/12) and mg/rev within 0.74 log₁₀; adding the other handbook properties makes every model worse |
| 34 | Follow-up: BO campaign doses as data | [`campaign-as-data`](runs/campaign-as-data) | numpy | ran | The 60 salt campaign doses give 58 bulk mg/rev values (15–40°, 20–100 rpm; ±19 % per dose), 2,467 taps and 58 afterflow events. They don't reproduce the August fingerprint (123 vs 146 mg/rev at 22.5°, speed exponent 0.58 vs 0.78), so each campaign needs its own fingerprint block ([`PLAN.md`](runs/campaign-as-data/PLAN.md)) |
| 35 | Follow-up: stiffness check (Dec 4) | [`dem-stiffness-check`](runs/dem-stiffness-check) | LIGGGHTS 3.8 | ran | E = 2e5 → 2e7 Pa: auger torque and axial force within 1.5 %, bed 3 % less dense, dry heap +1.8°; delivery within its run-to-run scatter (82–157 mg/rev); fixed k loses cohesion, k ∝ E^(2/3) keeps it. Overlaps 0.44 % at 2e5 Pa: use 2e6 Pa to calibrate |

One family has no run of its own: **coarse-grained DEM** (family 5). It is used inside runs 11, 13, 14 and 17, where grains were scaled up 2.9–4×.

## Follow-up: can the simulations predict powders held out of Sam's battery? (run 32)

Asked on #196 ([comment](https://github.com/vertical-cloud-lab/powder-doser/pull/196#issuecomment-6616177989)).
Details, tables and figures: [`runs/heldout-powders/`](runs/heldout-powders/).

- **Data.** The 12 powders of the #116 battery (Sam's paper) that have #163 literature properties. Each is
  predicted leave-one-out from those properties: mg/rev at 45 and 22.5° (protocol C), plus correlations with the
  1 g doses and the speed exponent.
- **Correlations.** The literature angle of repose is the one strong predictor: ρ = −0.84 with mg/rev at 45°, +0.92
  with 1 g dose time, +0.76 with the speed exponent. Grain size, and closed-form physics built on it (Bond number,
  Beverloo through the annulus), show nothing.
- **The twin.** With salt's parameters and no fitting, the #180 twin reproduces protocol C: 286 vs 265 mg/rev at
  45°, 138 vs 146 at 22.5°, and speed exponent 0.82 vs 0.78. With salt-sized grains it stalls at very weak cohesion
  (Bo ≈ 0.08 already cuts the flow 10×), because the exit annulus is only 2.5 grains wide.
- **Held-out prediction.** Literature AoR → position on a DEM repose-angle path → the twin's mg/rev there ×
  density. With one fitted offset (about 6°, stable across folds and tilts), it is as accurate as a two-parameter
  regression on the repose angle, but not better (RMSE 0.71 vs 0.74 log₁₀ at 45°; Wilcoxon p = 0.79). Without the
  offset it ranks the powders well (ρ = 0.84) but under-predicts the finer free-flowing ones.
- **What the simulations don't add yet.** The inverse (repose angle from the dosing fingerprint), a few-shot tilt
  transfer, and the speed response of the cohesive powders all come out worse with the DEM than with simple
  baselines.
- **What would change that:** inputs measured on the same jars instead of handbook values, a second observable
  that separates friction from cohesion, and grains fine enough at the exit for the fine powders.
  A check of the last point with 0.35 mm instead of 0.425 mm grains (annulus 3.1 instead of 2.5 grains wide) let
  the k = 1.5 kJ/m³ case through 6.4× faster, against 1.85× for salt.

## Follow-up: machine-learning models from dosing to properties and back (run 33)

Asked on #196 (5 Nov 2026): how to train ML models that predict powder properties from dosing behaviour and, given
the properties, the dose outcome. Details, tables and figures: [`runs/ml-property-dose/`](runs/ml-property-dose/).

- **What was trained.** Both directions on the 12 battery powders with handbook properties: the training mean, one
  input fixed in advance, nested input selection, ridge, PLS, a GP with ARD, a random forest, nearest powders, and a
  joint Gaussian factor model of both blocks that is conditioned either way. All scored leave one powder out.
- **Inverse.** The fingerprint predicts AoR (joint model 3.0°, line on mg/rev at 45° 3.5°, mean 5.9°), as well as
  the handbook spread allows (ceiling Q² 0.57). No model predicts density, Hausner ratio, d50 or moisture
  (Q² ≤ 0.21).
- **Forward.** AoR predicts flow / no flow (11/12) and mg/rev at 45° within 0.74 log₁₀ (run 32's DEM chain 0.71).
  Adding the other six handbook properties makes every model worse; within the 7 powders that convey no property
  explains the rate. Six revolutions of the powder itself predict its other tilts better (0.30–0.47 log₁₀).
- **What limits it:** handbook labels, 12 powders (6 inputs inflate the held-out error variance 2.7× at n = 12,
  1.3× at n = 30), and powder classes in which light, hygroscopic and cohesive go together. Simple models win, and
  their intervals are honest; the ARD GP overfits and is overconfident.
- **Recipe:** one row per jar with same-jar labels; powders chosen to break the confounds (sieved fractions, one
  powder dry and humid, metal powders near the flow / no-flow step) up to 25–30 jars; models no bigger than the
  data; no-flow treated as censored; prospective, pre-registered tests; the DEM as prior or latent model.

## Follow-up: can BO campaigns collect training data too? (run 34)

Asked on #196 (10 Nov 2026): would dosing data from BO campaigns on every powder also serve the simulation and the
ML models? Details: [`runs/campaign-as-data/`](runs/campaign-as-data/); the draft workflow is
[`PLAN.md`](runs/campaign-as-data/PLAN.md).

- **The salt campaign's own doses** (#166, 60 doses with telemetry) give 58 bulk-phase mg/rev values over 15–40°
  and 20–100 rpm, 37 trim-phase values, 2,467 taps and 58 afterflow events, at no extra cost. A four-term model
  fits them to ±19 % per dose.
- **They don't stand in for the fingerprint.** 123 mg/rev at 22.5° and 30 rpm against Sam's 146 (August), a speed
  exponent of 0.58 against 0.78, and wrong extrapolations to 0° and 45°. The same settings delivered 14–17 % less a
  week later, and the misfit fell about 8 % per 10 g dosed out of the hopper. The BO put 11 of its 14 doses in one
  corner of the box.
- **Bug found:** the firmware counts bulk revolutions with a one-second clock (median error 8 %, up to 25 %).
- **Draft:** run each campaign as a session on one jar: #205 tests, an opening fingerprint, a 22-dose screen that
  is identical for every powder, the BO, validation repeats, a closing fingerprint and a same-day salt reference.
  About 5–6 h per jar, half unattended. The fingerprint and tests feed the property predictor, the fixed screen the
  forward dose-outcome model, the BO doses the multi-task GP, and all of it the DEM.

## Follow-up: the Dec 4 meeting (run 35 and `dec4-followups/`)

Sterling's Dec 4 meeting read this PR next to the KONA paper (El Kassem et al. 2021) and asked for six follow-ups
on #196. The index, with short answers and the questions that need a decision, is
[`dec4-followups/README.md`](dec4-followups/README.md).

- **KONA's DEM parameters next to ours** ([`KONA_PARAMETERS.md`](dec4-followups/KONA_PARAMETERS.md)). KONA:
  - fixed its stiffness (130× ours), restitution, density and a 6× coarse-grained size;
  - varied speed and three frictions in a 20-run design;
  - ended with a different friction set for each speed.
- **Stiffness check (run 35, [`runs/dem-stiffness-check`](runs/dem-stiffness-check))**, from E = 2e5 to 2e7 Pa:
  - the auger's torque and axial force stay within 1.5 %;
  - the soft bed packs 3 % denser, and the dry heap is 1.8° lower;
  - delivery stays within its run-to-run scatter (two packings at one stiffness: 82 and 157 mg/rev over half a
    revolution);
  - cohesion survives a change of stiffness only if k is scaled as E^(2/3), i.e. carried as a Bond number;
  - the 2e5 Pa overlaps (0.44 % mean) break the usual 0.3 % rule, so calibration runs should use 2e6 Pa and at
    least 2 revolutions.
- **Bayesian-optimization calibration** ([`BO_CALIBRATION.md`](dec4-followups/BO_CALIBRATION.md)):
  - salt first, then a second coarse powder, then AlSi10Mg on a GPU;
  - μs, μr and Bo fitted against mg/rev over tilt and speed, afterflow, the no-flow share and mass per tap;
  - about 30–75 DEM runs.
  - On the stand-in model, sequential BO matched the fingerprint 3.5× better than a KONA-style 20-run design with
    the same budget.
- **Real particle size** ([`PARTICLE_SIZE.md`](dec4-followups/PARTICLE_SIZE.md), Edison q17):
  - 45 µm grains are about 25 M (42 M with a size distribution) in the twin's section, so they need coarse-graining
    with Bo kept and a GPU;
  - the size distribution should be measured, because the doser can't infer it.
- **Surface oxidation** ([`OXIDATION_PLAN.md`](dec4-followups/OXIDATION_PLAN.md), Edison q16):
  - commercial AlSi10Mg is already passivated, so the real test is never-exposed Al 4047;
  - 4 printed copies of one auger, pairing within auger, a sham arm, dry and humid arms, and LECO and XPS as ground
    truth.
- **Journals** ([`JOURNALS.md`](dec4-followups/JOURNALS.md)):
  - KONA, Powder Technology, Advanced Powder Technology, Particuology, Computational Particle Mechanics and
    Granular Matter;
  - on the AM side, Progress in Additive Manufacturing and JMMP;
  - on the self-driving-lab side, Digital Discovery.

## What the Edison answers add

All nine tasks succeeded. A session on PR #196 fetched and committed them at 03:34 UTC ([`edison/`](edison): one `.answer.md` and one `.task.json` per query, and the status note). They arrived after the runs above were built, so here is how they line up with them.

- **Precedent (q6): "No."** Edison found no verified publication that does all three steps: infer cohesive and frictional DEM parameters from a small screw doser's *own* response, check them against a shear cell, and predict spreadability from them ([answer](edison/q6_precedent_feeder_as_instrument.answer.md)). It calls this a qualified finding. The closest work:
  - DEM of paracetamol screw feeding, where adhesion changed the output (López et al.);
  - friction inferred from a *separate* drawdown test, then used in a cohesionless feeder model (Bhalode 2022);
  - a 30°-inclined micro-feeder alongside shear-cell flow functions, without DEM inversion (Hou 2024);
  - two El-Kassem auger-dosing papers, whose full texts it couldn't verify.

  This supports the paper's novelty claim, and it matches what the full texts showed.
- **Update, 23 Nov 2026 (q12, q13).** A later search found El Kassem et al. (*KONA* 2021), who fit three DEM friction coefficients of one free-flowing lactose to an auger doser's mass flow, dosed-heap angle of repose and bulk density. Edison q13 adds Imole et al. 2016 (cocoa, screw doser's mass per dose; confirmed in the full text) and Shen et al. 2021 (wheat flour, screw-conveyor mass flow). So fitting DEM to a doser's own output is not new; doing it for many powders with uncertainty and held-out checks still has no precedent. Details, figures and the citation network: [`citation-network/`](citation-network/).
- **Ranking (q1).** Its first choice for this doser is the existing LIGGGHTS DEM, with SJKR/JKR cohesion, as the primary calibration model plus a surrogate for Bayesian inference. Second is EDEM or Rocky as a commercial JKR cross-check. Third is reduced-order feed-factor models, which are fast enough for control loops and sampling ([answer](edison/q1_feeder_simulation_methods.answer.md)).
- **Calibration (q2).** Calibrate in stages: first the dry parameters (restitution from drop tests, wall friction from a Jenike or inclined-wall test, modulus from the literature), then cohesion with those held fixed. Single tests can't identify the parameters uniquely ([answer](edison/q2_dem_calibration_standard_tests.answer.md)). This agrees with run 29, where a wall-friction observable broke the degeneracy that the tilt sweep left.
- **Effective parameters (q7, q8).** Treat what the fingerprint gives as *effective, device- and condition-dependent* parameters. A model has to match several responses at once: mg/rev, zero-flow events, release per tap, afterflow, and packing under a stated protocol. Matching salt at one point doesn't identify other powders. Edison suggests a calibrated screw-capacity model for the mean, plus a separate probabilistic model for outlet arching, afterflow and taps ([q7](edison/q7_continuum_reduced_order.answer.md), [q8](edison/q8_tapping_packing_shape.answer.md)). Runs 24 and 25 are first versions of those two pieces.
- **Spreading (q3).** Parameters calibrated on consolidation have produced an overly cohesive spread layer when transferred (Katagiri et al. 2025). So doser-calibrated parameters need their own spreading check ([answer](edison/q3_spreadability_simulation.answer.md)), as run 7's substrate sensitivity also suggests.
- **Moisture (q4).** Pendular-bridge DEM predicts forces for an assigned liquid volume. Whether humid air supplies that volume, and whether salt recrystallizes into solid bridges, needs separate sorption, transport and phase-change models ([answer](edison/q4_moisture_capillary.answer.md)). That is the split between run 27 and runs 8 and 11. No run here models solid-bridge caking.
- **Static (q5).** Keep the mechanical model and add charging only where measured outlet charge-to-mass and wall deposition show it matters. Humidity can push charge generation and decay in opposite directions ([answer](edison/q5_electrostatics.answer.md)).
- **Learned simulators (q9).** Start with a probabilistic emulator of DEM outputs (GP or a small network), not a pretrained particle simulator. No published checkpoint covers a tapped, intermittently flowing, cohesive auger ([answer](edison/q9_ml_surrogate_simulators.answer.md)). That matches runs 29 and 30.
- **New methods.** The answers name no method family outside [`LITERATURE.md`](LITERATURE.md). Two things they stress have no run here:
  - solid-bridge (dissolution–recrystallization) caking of salts;
  - a commercial EDEM or Rocky cross-check, which needs a licence.

## What this suggests for the paper (PR #184)

These are smoke tests and small studies, not calibrated predictions. Still, several points bear directly on the plan in `OUTLINE.md` §4A and §2.6 of the draft.

1. **One DEM parameter set can be checked against every cheap test the lab plans to run.**
   - **Cost.** With the #180 twin's salt parameters, the angle of repose, rotating drum, Hall/Carney, tapping, shear cell and blade spreading each took 1–10 CPU-minutes on one core (runs 2–7).
   - **Effect of cohesion.** Switching on SJKR cohesion at Bo ≈ 5 moved every test in the expected direction:

     | Test | Dry | Cohesive |
     |---|---|---|
     | Angle of repose | 22° | 39° |
     | Drum avalanche scatter | ± 4° | ± 12° |
     | Hausner ratio | 1.07 | 1.16 |
     | *ff*<sub>c</sub> | 21 | 14 |
     | Hall funnel | flows | jams |
     | Auger | flows | stops |

   - **So** the inferred cohesion and friction can be tested against the in-house measurements from the 28 Oct meeting (angle of repose, bulk and tapped density, Hall/Carney) inside the same model, not only against an outsourced *ff*<sub>c</sub>.
2. **The tilt sweep alone will not pin down every contact parameter.**
   - **Our run.** In the emulator study (29), mg/rev vs tilt left rolling friction unidentified. A second observable that constrains wall friction broke the degeneracy.
   - **The full texts agree.** Karkala et al. needed a shear cell *and* dynamic yield strength. Lupo et al. could not match angle of repose and unconfined yield strength with one JKR parameter set.
   - **Suggestion.** Infer from the tilt sweep plus at least one of: wall friction, mass per tap, or the angle of repose or tapped density measured on the same jar.
3. **The doser works at tens to hundreds of Pa; shear cells test at kPa.**
   - **Reservoir.** The stress saturates at 320–534 Pa beyond a few cm of fill (24).
   - **Exit.** Only about 14 Pa is available to break an arch over the exit (24). The FEM run puts the arching threshold at c ≈ 13.5 Pa, i.e. *ff*<sub>c</sub> below about 7.9 at 400 Pa consolidation (22). The DEM shear cell ran at 50–200 Pa (6).
   - **For Fig. 6c.** Comparing inferred cohesion with a kPa-level *ff*<sub>c</sub> needs the flow function extrapolated to low stress.
   - **For the paper's claim.** This is also an argument for it: the doser responds in a stress range standard testers don't reach.
4. **Cheap physics follows the tilt trend and could serve as a prior.**
   - **Exit annulus.** Beverloo through the core-tip annulus with g·sin(tilt), with no fitted parameter, gets 45° within 5 % and the shape from 22.5° to 45° (24).
   - **Other orifices.** The DEM Hall and Carney runs land within 1–4 % of Beverloo (4); MercuryDPM gives 0.84× (13); Chrono and LMGC90 return Beverloo constants (14, 16).
   - **Suggestion.** A Beverloo-annulus mean function could seed the BO and the inference. The 0° point (screw-driven, 28 mg/rev) still needs the DEM.
5. **Moisture and static need measurements before more simulation.**
   - **Moisture.** Pure NaCl should dose the same until about 73.5 % RH, with bridges forming at 73.5–75.2 % (27). So the "before and after humid air" test should straddle 75 % RH and log RH. Once bridges form, DEM heaps change completely (8, 11).
   - **Static.** In LAMMPS, 1×10⁻⁵ C/kg barely changes a bed while 1×10⁻⁴ C/kg dominates it (10). The condenser model puts salt on PLA at 1.4–2.8×10⁻⁵ C/kg (19), near the low end, but its inputs are assumed. A Faraday-cup charge-to-mass measurement on the auger output (#84, #117) decides which regime the doser is in.
6. **Spreading tests need a specified substrate.** Dry salt spreads (φ 0.34). A cohesive powder slid off a smooth plate as one block but spread on a cohesive one (7). The CubXL or wiper protocol should fix the plate material and finish.
7. **Fine metal powders need more than this runner.**
   - **Air.** Air drag matters for 35 µm grains: an isolated grain takes 307 ms to fall 28 mm, against 76 ms in vacuum (17).
   - **Grain count.** Fine-powder DEM needs coarse-graining or a GPU (#180).
   - **Inference cost.** The 48-point emulator design costs about 96 CPU-hours in LIGGGHTS (29).
   - **Learned simulators.** They train in minutes but fail outside their training range (30).

## Caveats

- **Scale and settings.** Every run is reduced in size and time:
  - single-threaded, one seed per case;
  - Young's modulus softened by about 10⁵ in the DEM runs;
  - grains scaled 2.5–4× in several engines;
  - 2D in the contact-dynamics, MPM, SPH, FEM, charging and GNS runs.

  Each `README.md` lists its own limitations.
- **Inputs are not same-lot measurements.** Salt parameters are the #180 twin's, the "cohesive" powder is a chosen Bond number, and the charging and moisture constants are literature or assumed values. None of these is a measurement on the doser's jars.
- **Stand-in model.** The Bayesian runs (28, 29) calibrate a stand-in model, not the DEM, and two of its constants were tuned toward the DEM's nominal parameters.
- **Literature status.** Rows marked *abs.* in `LITERATURE.md` rest on abstracts or search snippets; **FT** rows were checked against the full text.
- **Runner housekeeping.** The 4C Docker image (9.7 GB unpacked) and about 2 GB of scratch outputs stayed on the runner and were not committed. A NumPy in `~/.local` shadows the system one, so Yade needs `PYTHONNOUSERSITE=1`.


## Rerunning

Each `runs/<id>/README.md` has its own commands. The codes come from:

- Debian packages: `liggghts` (LIGGGHTS-PUBLIC 3.8), `lammps`, `yade`, `openmpi-bin`;
- pip: `taichi`, `pysph`, `grainlearning`, `scikit-learn`, `emcee`, `torch` (CPU), `numba`, `imageio-ffmpeg`;
- conda: `pychrono`, `mfix` where a run used them;
- source: MercuryDPM.

Every run was sized for a shared 4-core GitHub runner with no GPU, single-threaded, mostly under 10 minutes. They
are smoke tests and small studies, not calibrated predictions. The numbers that matter for the paper still need
same-lot measurements (PR #184, OUTLINE §4A).
