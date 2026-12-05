#!/usr/bin/env python3
"""Edison literature queries: which physics-based simulations fit the powder doser work (PR #184, #179).

A series of Edison Scientific tasks (paperqa3 literature, high-effort literature and precedent search)
asks what physics-based simulations could be run on the doser and on the standard powder tests discussed in
PR #184 (DEM inference of cohesion and friction, shear cell, Hall/Carney, angle of repose, densities,
moisture, static, spreadability).

Usage (from docs/physics-simulations/):
  python edison/run_queries.py dispatch        # create every task, record ids in edison/_task_ids.json
  python edison/run_queries.py status          # one status line per task (no waiting)
  python edison/run_queries.py wait [max_s] [key ...]   # poll in the foreground until done, then fetch
  python edison/run_queries.py fetch [key ...]           # write edison/<key>.{task.json,answer.md}

The API key is read from EDISON_PLATFORM_API_KEY and is never printed.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDS = HERE / "_task_ids.json"
TAG = "powder-doser-physics-simulations"
DONE = {"success", "fail", "failed", "cancelled", "error"}

CONTEXT = (
    "Context: we run an open-source, 3D-printed (PLA/PETG) auger powder doser for self-driving labs in alloy "
    "discovery for additive manufacturing. A small helical auger (1 mL and 10 mL reservoirs, about 3 mm outlet) "
    "is turned by a stepper motor at 1-30 rpm, the doser can be tilted 0-30 degrees from horizontal, and a "
    "solenoid taps the housing; doses of 0.05-8 g fall onto an analytical balance under closed-loop control. "
    "We have dosed 13 powders (NaCl table salt, gas-atomized AlSi10Mg and Al 4047, two silicon grades, rice "
    "flour, xanthan gum, carboxymethyl cellulose, BaCl2 and others) and record a 'dosing fingerprint': mass per "
    "auger revolution versus tilt and speed, the mass freed by one tap, the afterflow time constant after the "
    "auger stops, and the fraction of increments with no flow. A LIGGGHTS DEM model of the auger outlet "
    "(Hertz-Mindlin, SJKR cohesion, constant-directional-torque rolling friction) reproduces the measured "
    "105 mg/rev for salt with no fitted parameters but costs 26-30 CPU-minutes per simulated revolution. We "
    "want to (i) infer powder properties (cohesion, friction, moisture sensitivity, packing) from dosing data "
    "by simulation-based Bayesian calibration, (ii) check the inferred values against standard tests (ASTM "
    "D7891 FT4 shear cell, D6773 Schulze ring shear, B213 Hall and B964 Carney flow, B212/B527 apparent and "
    "tap density, angle of repose, B214 sieving, B822 laser diffraction, loss on drying), and (iii) anticipate "
    "spreadability in powder-bed additive manufacturing. "
)

QUERIES = {
    "q1_feeder_simulation_methods": ("LITERATURE_HIGH", (
        "Which physics-based simulation methods have been used to model screw or auger feeders and the "
        "micro-dosing of powders: DEM with any contact model, coupled CFD-DEM, continuum approaches (material "
        "point method, SPH, FEM with Drucker-Prager or mu(I) rheology), cellular automata, and analytical or "
        "reduced-order feed-factor models? For each method give the codes used (open-source such as LIGGGHTS, "
        "LAMMPS granular, MercuryDPM, Yade, Project Chrono, MFiX, Blaze-DEM, or commercial such as EDEM, Rocky, "
        "PFC), the contact and cohesion models, speed-ups (coarse-graining, reduced Young's modulus, GPU), "
        "typical computational cost, what was validated against experiments (mass flow rate, feed factor, "
        "fluctuations, refill), and which studies used the simulation to infer powder properties from feeder "
        "data. Rank the methods by suitability for a millimetre-scale auger dosing cohesive fine powders "
        "(10-100 micrometres) and salts, and list concrete published input parameters we could reuse.")),
    "q2_dem_calibration_standard_tests": ("LITERATURE_HIGH", (
        "How are DEM contact parameters (sliding friction, rolling friction, JKR or SJKR surface energy, "
        "restitution, Young's modulus) calibrated for cohesive powders by simulating standard characterization "
        "tests: shear cells (Jenike, Schulze ring shear, FT4 rotational shear), FT4 dynamic flow (basic "
        "flowability energy), angle of repose (fixed funnel, rotating drum, lifting cylinder), Hall and Carney "
        "funnel discharge, bulk and tapped density, and uniaxial compression? Which tests are sensitive to which "
        "parameters, which parameter combinations are not identifiable from one test, and which combinations of "
        "tests break the degeneracy? Which surrogate and Bayesian methods are used (GrainLearning sequential "
        "Monte Carlo, Gaussian-process emulators, Kriging, polynomial chaos, neural-network surrogates, MCMC, "
        "approximate Bayesian computation, design of experiments), with how many simulations? Give quantitative "
        "examples for metal additive-manufacturing powders, salts and pharmaceutical powders.")),
    "q3_spreadability_simulation": ("LITERATURE", (
        "What physics-based simulations are used to predict powder spreadability and packing in powder-bed "
        "additive manufacturing (laser powder bed fusion, binder jetting, electron beam melting): DEM of blade "
        "and roller recoating with cohesive contact models, coarse-grained DEM, coupled DEM-CFD, and continuum "
        "models? Which spreadability metrics (packing fraction, surface roughness, coverage, mass per area, void "
        "fraction, segregation) are computed, how are they validated against spreading experiments, and how "
        "well do standard flowability tests (Hall flow, angle of repose, Hausner ratio, shear-cell ffc, FT4 "
        "energy, avalanche angle in a rotating drum) predict spreadability? Which open-source codes and "
        "published input decks exist?")),
    "q4_moisture_capillary": ("LITERATURE", (
        "How do physics-based simulations represent humidity and moisture effects on fine-powder flow: liquid "
        "(capillary) bridge force models in DEM (Willett, Rabinovich, Lian, pendular regime), "
        "relative-humidity-dependent cohesion, hygroscopic salts such as NaCl and BaCl2 with deliquescence and "
        "caking by solid bridges, and moisture sorption kinetics? Which open-source DEM codes implement "
        "capillary forces (LIGGGHTS, LAMMPS, Yade, MercuryDPM)? How have these models been validated against "
        "shear-cell, angle-of-repose or flow-rate measurements at controlled humidity, and could they model an "
        "experiment in which a powder is dosed before and after exposure to humid air?")),
    "q5_electrostatics": ("LITERATURE", (
        "What physics-based models and simulations describe triboelectric charging of powders during feeding, "
        "conveying and dosing (condenser model, work-function or surface-state models, DEM with charge transfer "
        "plus Coulomb and image forces, CFD-DEM with electrostatics), particularly contacts between metal or "
        "salt particles and polymer walls (PLA, PETG, nylon); the effect of humidity and of inert gases "
        "(argon, nitrogen) on charge relaxation and gas breakdown; and adhesion of charged fine particles to "
        "walls? Which open-source codes implement this, which parameters are needed, and how were the "
        "simulations validated (Faraday-cup charge-to-mass ratio)?")),
    "q6_precedent_feeder_as_instrument": ("PRECEDENT", (
        "Has anyone used the dosing or discharge response of a small screw or auger feeder or powder doser "
        "(mass per revolution as a function of tilt angle and screw speed, flow intermittency, afterflow) "
        "together with discrete element simulations to inversely infer powder properties such as cohesion or "
        "interparticle friction, that is, used the feeder itself as a powder characterization instrument, and "
        "validated the inferred values against shear-cell or other standard flowability measurements?")),
    "q7_continuum_reduced_order": ("LITERATURE", (
        "Which continuum and reduced-order physics models predict granular discharge through small orifices "
        "and screw conveyors for cohesive powders: Beverloo and modified Beverloo laws with cohesion, "
        "Jenike-Johanson arching and hopper design from shear-cell flow functions, Janssen stress saturation, "
        "mu(I) and non-local rheologies, Drucker-Prager or Mohr-Coulomb plasticity in FEM, the material point "
        "method, smoothed-particle hydrodynamics, cellular automata and avalanche models, and screw-conveyor "
        "volumetric-efficiency models (for example Roberts; Owen and Cleary)? Which have open-source "
        "implementations (for example Taichi MPM, PySPH, Uintah, Basilisk, OpenFOAM granular solvers), what "
        "inputs do they need, and how accurately do they predict mass flow rate compared with DEM and "
        "experiment?")),
    "q8_tapping_packing_shape": ("LITERATURE", (
        "How are tapping, vibration and compaction of fine powders simulated: DEM of tapped density and "
        "Hausner ratio, vibration-assisted dosing from vibrated capillaries and funnels, Monte Carlo and "
        "random-packing algorithms (Lubachevsky-Stillinger, Jodrey-Tory, random sequential addition) for "
        "packing density from a particle-size distribution, and image-based workflows that turn SEM or "
        "micro-CT particle images into DEM particles? How well do these reproduce measured bulk and tapped "
        "density and the mass released by a single tap? How are irregular particle shapes (salt crystals, "
        "water-atomized or milled powders) represented (multi-sphere, superquadric, polyhedral DEM), and how "
        "much does shape matter compared with cohesion?")),
    "q9_ml_surrogate_simulators": ("LITERATURE", (
        "What machine-learned surrogate simulators exist for granular flow (graph-network simulators such as "
        "GNS and 'learning to simulate', neural operators, Gaussian-process or neural-network emulators of DEM "
        "outputs), how are they trained from DEM data, how well do they generalize to new geometries and contact "
        "parameters, and have they been used for inverse problems such as estimating friction or cohesion from "
        "observed flow? Which open-source implementations and pretrained models exist?")),
    # Asked on PR #196 (2026-11-03) by the paper's lead author: how would the simulator help optimize new
    # powders and infer their properties, and how do we test whether that is feasible within the project?
    "q10_simulator_workflow_feasibility": ("LITERATURE_HIGH", (
        "Project scope: the work is one manuscript for the journal Additive Manufacturing with a conference "
        "talk in mid-March 2027, one graduate student plus AI agents, one doser, and simulation compute of a "
        "4-core cloud runner (a 48-run DEM design costs about 96 CPU-hours). Calibration today is "
        "multi-objective Bayesian optimization (Ax; Sobol screening, then SAASBO with qNEHVI) of eight "
        "controller settings (bulk and trickle tilt, tap tilt, bulk speed, two tap on/off choices, the switch "
        "point to trickle feeding and the stopping band) to minimize dose time and error; salt took 42 doses "
        "(20 screening, 14 chosen by the optimizer, 8 validation) and gave 0.5 g in a median 78 s with 1.8 mg "
        "error, against 245 s hand-tuned. A multi-task Gaussian process across powders (a task-index kernel "
        "plus a descriptor kernel built from the dosing fingerprint) is planned for metal powders (AlSi10Mg, "
        "Al 4047, 316L, 630 bronze, Al 6063 and lab-atomized custom alloys). In-house tests are angle of "
        "repose, bulk and tapped density, Hall and Carney funnels, moisture sensitivity by dosing before and "
        "after exposure to humid air, and PSD from SEM or laser diffraction; shear-cell ffc has to be "
        "outsourced. Our team needs a clear, step-by-step picture of how a physics-based simulator would help "
        "us (a) infer the properties of a new powder from its dosing data and (b) calibrate the doser's "
        "settings for a new powder with fewer doses. Lay out such a workflow end to end and, for each step, "
        "cite published examples and give typical numbers of simulations and experiments: (1) which simulator "
        "parameters stand for which powder properties (sliding and rolling friction, surface energy or "
        "granular Bond number, capillary or moisture terms) and how each maps to measurable quantities "
        "(angle of repose, Hausner ratio, shear-cell ffc, Hall flow, moisture content); (2) designing the "
        "simulation runs and building an emulator of the dosing fingerprint (Gaussian process, polynomial "
        "chaos, neural network); (3) Bayesian calibration of a new powder's parameters from its measured "
        "fingerprint, with a model-discrepancy term (Kennedy-O'Hagan) and identifiability checks, including "
        "synthetic recovery of known parameters; (4) using the calibrated parameters to predict the powder's "
        "behaviour in standard tests and in blade spreading, and how that has been validated; (5) using the "
        "simulator to speed up Bayesian optimization of feeder or dosing settings for a new material, for "
        "example as a prior mean function, as a low-fidelity source in multi-fidelity BO, as physics-based "
        "task descriptors in multi-task or transfer-learning BO, or to narrow the search space, with any "
        "published evidence of how many experiments this saves compared with single-task BO or with carrying "
        "over the settings of the most similar material. Then propose a feasibility test that fits our scope: "
        "the smallest set of simulations, powders and measurements that would show whether the simulator "
        "adds value, explicit go/no-go criteria, the simplest baselines it must beat (for example a direct "
        "statistical mapping from the dosing fingerprint to measured properties with no simulator, a "
        "closed-form Beverloo outlet model, and single-task BO), and which results would tell us to drop the "
        "simulator from the paper.")),
    # Asked on PR #196 (2026-11-05): how should machine-learning models be trained to predict powder properties
    # from dosing behaviour and, given the properties, predict the dosing outcome?
    "q11_ml_property_dose_models": ("LITERATURE_HIGH", (
        "Our data so far: 13 powders (NaCl, Si 75-150 um and Si <44 um, gas-atomized AlSi10Mg, Na2SO4, "
        "BaCl2 dihydrate, calcium lactate, xanthan gum, carboxymethyl cellulose, sodium alginate, white and brown "
        "rice flour, fumed silica), each run once through a fixed protocol on a cone-exit auger: mass per "
        "revolution at 0, 22.5 and 45 degree tube tilt (30 rpm, six single revolutions each), a speed exponent "
        "from 15 to 90 rpm, mass released per solenoid tap, mass that flows during a 15 s static hold, and "
        "closed-loop doses of 50, 200 and 1000 mg (error, time, pass rate). Mass per revolution spans more than "
        "three decades and five powders barely convey. The property values we have are handbook or supplier "
        "values for each material class (angle of repose, bulk and tapped density, Hausner ratio, d50, true "
        "density, equilibrium moisture), not measurements on our lots, and their published ranges are wide "
        "(angle of repose ranges 6-16 degrees). Literature angle of repose correlates with log mass per "
        "revolution at 45 degrees (Spearman -0.84); d50 and Hausner ratio do not. We plan to measure angle of "
        "repose, PSD, bulk and tapped density and moisture on the same jars, to add powders (metal AM powders, "
        "sieved size fractions, humidity-conditioned salt), and we have the DEM twin described above. "
        "Questions: (1) Which published studies built statistical or machine-learning models that predict "
        "feeder or doser performance (feed factor, mass flow rate, flow variability, feeding capacity, refill "
        "behaviour, dosing accuracy) from raw-material properties, for example material property libraries with "
        "PCA or PLS for loss-in-weight, screw and micro-feeders, and which studies predicted powder properties "
        "(flowability class, ffc, Hausner ratio, cohesion, particle size, moisture) from process or flow signals "
        "(feeder, rotating drum or avalanche tester, vibrating capillary, hopper or funnel discharge)? For each, "
        "give the number of materials, the descriptors and responses, the model, the validation scheme and the "
        "accuracy reached. (2) For datasets of 10-40 materials, which model classes and practices work best "
        "(PLS, ridge or lasso, Gaussian processes, random forests, gradient boosting, neural networks, Bayesian "
        "latent-variable or multi-output models, monotone or physics-constrained models)? How should repeated "
        "measurements per material, censored responses (no flow), and noisy or literature-derived property "
        "labels be handled, and how should models be validated (leave-one-material-out, nested "
        "cross-validation, prospective tests on new materials)? (3) How have physics-based models (DEM, "
        "Beverloo, Jenike or screw-conveyor models) been combined with data-driven models in this setting: "
        "simulation-generated training data, physics-informed features such as granular Bond number or "
        "orifice-to-particle size ratio, residual or discrepancy learning, multi-fidelity or transfer learning, "
        "and with what measured gains? (4) How many materials and which measurements are typically needed to "
        "reach useful accuracy, and which descriptors have proven most predictive of flow in small feeders "
        "(cohesion or ffc, wall friction, bulk density, PSD width, particle shape, moisture, electrostatics)? "
        "(5) How can a model that predicts properties from dosing data and a model that predicts dosing from "
        "properties be kept consistent (one joint latent-variable model, Bayesian inversion of a forward model, "
        "or two separate regressions), and have such models been used to choose initial settings, priors or "
        "task descriptors for Bayesian optimization of feeding or dosing for a new material?")),
    # Asked on PR #196 (2026-11-23): a search for the TMS 2027 abstract's title turned up El Kassem et al.
    # (KONA 2021), which looks close to the paper's plan. Map its citation network and say what is left new.
    "q12_kona_citation_network": ("LITERATURE_HIGH", (
        "Our TMS 2027 abstract is titled 'Auger-Based Powder Dosing as a Mechanistic Probe of Powder Flow "
        "Behavior: Multi-Task Bayesian Calibration and Physics-Based Property Inference'. It frames calibration of "
        "the doser as multi-objective, multi-task Bayesian optimization of controller settings across powders "
        "(mostly alloy precursors and AM feedstocks such as AlSi10Mg and stainless steel, dosed under inert "
        "atmosphere), and DEM with cohesive-frictional contact laws and measured particle-size distributions to "
        "infer effective cohesion and friction from dosing data, checked against shear-cell and Hall-flow "
        "measurements, and to anticipate spreadability and packing uniformity. A web search for that title "
        "returned: B. El Kassem, N. Salloum, T. Brinz, Y. Heider and B. Markert, 'A Semi-Automated DEM Parameter "
        "Calibration Technique of Powders Based on Different Bulk Responses Extracted from Auger Dosing "
        "Experiments', KONA Powder and Particle Journal 38 (2021) 235-250, doi:10.14356/kona.2021010. Map the "
        "citation network of that paper. (1) Summarize exactly what it did: the dosing device and its geometry, "
        "the powders, the measured bulk responses, the DEM code and contact, rolling-resistance and cohesion "
        "models, which parameters were varied and which fixed, the design of experiments, the regression models, "
        "how the contour-overlay calibration works, how many simulations, how the result was validated and what "
        "limitations the authors state. (2) Backward: which earlier works does it build on most, including the "
        "same group's auger-dosing and DEM papers (for example PAMM 2018, Journal of Drug Delivery Science and "
        "Technology 2020, Computational Particle Mechanics 2020/2021) and the DEM calibration and screw-feeder "
        "literature it relies on? (3) Forward: list as many as possible of the papers that cite it (2021 to "
        "2026), each with full reference and DOI, and for each say what it took from the KONA paper and whether "
        "it calibrates DEM from a feeder or doser response, uses surrogate-based or Bayesian inference with "
        "uncertainty, validates on tests held out of the fit (shear cell, Hall flow, angle of repose, tapped "
        "density), covers several powders, or concerns metal additive-manufacturing powders or spreading. Group "
        "the citing papers by theme. (4) Did the same authors follow it up (for example a doctoral thesis at "
        "RWTH Aachen, later Bosch or Aachen work) by extending the method to cohesive powders, other dosing "
        "devices, or inverse identification? (5) Compare with our work as described in the context: which of our "
        "elements already appear in El Kassem et al. or in the papers that cite it, and which do not (a tilt-angle "
        "sweep of an inclined auger, solenoid tapping, multi-task Bayesian optimization of dosing controller "
        "settings, a fingerprint over 13 or more powders, Bayesian inference with uncertainty, held-out "
        "shear-cell and Hall-flow checks, metal AM powders and spreadability). Name the three papers in this "
        "network closest to our work and state, as precisely as the evidence allows, what our novelty claim "
        "should be and which claims we should drop or soften.")),
    "q13_precedent_after_kona": ("PRECEDENT", (
        "El Kassem et al. (KONA Powder and Particle Journal 38, 2021, 235-250, doi:10.14356/kona.2021010) "
        "calibrated DEM contact parameters of one free-flowing lactose powder from the angle of repose, bulk "
        "density and mass flow rate measured with an auger dosing device, using a design of experiments and "
        "regression. Beyond that paper and its direct predecessors by the same group: has anyone used the "
        "measured response of a screw or auger doser or feeder (mass per revolution or flow rate versus screw "
        "speed, tilt angle or fill level, flow intermittency, afterflow) as the primary data to infer DEM or "
        "continuum contact parameters for several different powders, with uncertainty quantification such as "
        "Bayesian calibration, and then checked the inferred values against standard tests that were not used in "
        "the fit (shear cell, Hall or Carney flow, tapped density, spreading)?")),
    # q14 and q15 (4 Dec 2026): the cited and citing works of the KONA paper ranked most relevant in
    # ../citation-network/RELEVANCE.md whose publishers' pages stopped the Pi's browser at a bot check.
    "q14_kona_neighbours_calibration": ("LITERATURE_HIGH", (
        "Since that context was written the rig has been run at 0-45 degrees tilt and 15-100 rpm. We ranked the "
        "references and citing works of El Kassem et al. (KONA Powder and Particle Journal 38, 2021, 235-250, "
        "doi:10.14356/kona.2021010) by relevance to this project. Please read the full texts of the following and "
        "answer from the text itself, giving section, table or figure numbers and stating plainly when something is "
        "not reported. (1) El Kassem, Heider, Brinz, Markert, 'A multivariate statistical approach to analyze the "
        "impact of material attributes and process parameters on the quality performance of an auger dosing "
        "process', J. Drug Deliv. Sci. Technol. 60 (2020) 101950, doi:10.1016/j.jddst.2020.101950: which powders "
        "(names, particle sizes, how cohesive), which material attributes were measured and with which instruments "
        "(shear cell, FT4, tapped density, angle of repose, particle size and shape), which augers, speeds and fill "
        "amounts, which dosing responses (mean dose, relative standard deviation, flow rate), the multivariate "
        "methods (PCA, PLS) and their fit and cross-validation statistics, which attributes predicted the dosing "
        "performance best, and whether any powder or condition was held out to test prediction. (2) El Kassem, "
        "Brinz, Heider, Markert, PAMM 18 (2018) e201800261, doi:10.1002/pamm.201800261: the powders, the auger and "
        "the DEM set-up, and what was found. (3) Roessler, Richter, Katterfeld, Will, Powder Technol. 343 (2019) "
        "803-812, doi:10.1016/j.powtec.2018.11.034: how the ambiguous parameter combinations arise, which second "
        "test resolves them, the procedure and number of simulations. (4) Roessler and Katterfeld, Particuology 45 "
        "(2019) 105-115, doi:10.1016/j.partic.2018.08.005: the cohesive angle-of-repose test, which parameters were "
        "varied, whether cohesion and friction trade off (ambiguity) and how that was handled. (5) Westbrink et al., "
        "'Optimization of DEM parameters using multi-objective reinforcement learning', Powder Technol. (2021), "
        "doi:10.1016/j.powtec.2020.10.067: the bulk tests used as objectives, the parameters, the number of "
        "simulations, and how well the result transfers to tests not used in the fit. (6) The 2026 Particuology "
        "paper 'Systematic DEM parameter calibration and validation for co-processed pharmaceutical granules: a "
        "polyhedral particle and multi-response optimization approach', doi:10.1016/j.partic.2026.07.019: the "
        "calibration tests, the validation tests kept out of the fit, the optimization method and any uncertainty "
        "estimate. (7) Coetzee, 'Review: Calibration of the discrete element method', Powder Technol. 310 (2017) "
        "104-142, doi:10.1016/j.powtec.2017.01.015: its recommendations on direct measurement versus bulk "
        "calibration, uniqueness of calibrated parameter sets, cohesive materials, and how many independent bulk "
        "tests are needed. Finish with a short list of what each of the seven papers means for inferring effective "
        "friction and cohesion of many powders from an auger doser's response with uncertainty.")),
    "q15_kona_neighbours_screw_mechanics": ("LITERATURE_HIGH", (
        "Since that context was written the rig has been run at 0-45 degrees tilt (outlet end lowered, so "
        "delivery rises with tilt: about 28, 108 and 195 mg per revolution of salt at 0, 22.5 and 45 degrees) and "
        "at 15-100 rpm; the auger's exit is an annulus about 1.07 mm wide between the flight tip and the tube. We "
        "ranked the references of El Kassem et al. (KONA 38, 2021, doi:10.14356/kona.2021010) by relevance. Please "
        "read the full texts of the following and answer from the text itself, giving equations, section, table or "
        "figure numbers and stating plainly when something is not reported. (1) Owen and Cleary, 'Prediction of "
        "screw conveyor performance using the Discrete Element Method (DEM)', Powder Technol. 193 (2009) 274-288, "
        "doi:10.1016/j.powtec.2009.03.012: how throughput, volumetric efficiency and power vary with screw speed, "
        "inclination angle and fill level; the quantitative trends and any fitted relations; and what they say "
        "about particle recirculation and back-flow through the flight-tube clearance. (2) Roberts, 'The influence "
        "of granular vortex motion on the volumetric performance of enclosed screw conveyors', Powder Technol. 104 "
        "(1999) 56-67, doi:10.1016/S0032-5910(99)00039-X: the model's equations for volumetric efficiency and "
        "throughput as functions of speed, pitch, diameters, fill and wall/internal friction, and the conditions "
        "under which it applies. (3) Fernandez, Cleary and McBride, Chem. Eng. Sci. 66 (2011) 5585-5601, "
        "doi:10.1016/j.ces.2011.07.043: which screw designs were compared, how they change the hopper drawdown and "
        "the feed rate, and anything on small screws or clearances. (4) Shimizu and Cundall, J. Eng. Mech. 127 "
        "(2001) 864-872, doi:10.1061/(ASCE)0733-9399(2001)127:9(864): horizontal and vertical screw conveyor "
        "throughput versus speed and how it compared with empirical predictions. (5) Lommen, Schott and Lodewijks, "
        "'DEM speedup: stiffness effects on behavior of bulk material', Particuology 12 (2014) 107-112, "
        "doi:10.1016/j.partic.2013.03.006: how far the particle stiffness can be lowered before which bulk "
        "responses change, and any rule of thumb (our DEM lowers Young's modulus to about 2e5 Pa for 0.4 mm salt "
        "grains). (6) Zhou, Xu, Yu and Zulli, Powder Technol. 125 (2002) 45-54, doi:10.1016/S0032-5910(01)00520-4: "
        "the fitted relation of angle of repose to sliding and rolling friction, particle size and container "
        "width. (7) Cleary, Progress in Computational Fluid Dynamics 7 (2007), doi:10.1504/PCFD.2007.013005, and "
        "Owen and Cleary, PCFD 10 (2010) 327-333, doi:10.1504/PCFD.2010.035366: what was measured and how DEM "
        "compared. Finish with what each paper implies for modelling our small, tilted auger: the tilt trend, the "
        "role of the flight-tube clearance and back-flow, a closed-form mean model to serve as a Bayesian prior, "
        "and how soft the DEM particles may be.")),
    # Dec 4 meeting follow-ups (PR #196, Sterling's 2026-12-05 comment): surface oxidation, fine powders and PSD
    "q16_surface_oxidation_flow": ("LITERATURE_HIGH", (
        "Since that context was written the rig has been run at 0-45 degrees tilt and 15-100 rpm. We plan a "
        "control experiment on surface oxidation of metal powders: dose a gas-atomized aluminium alloy powder "
        "(commercial AlSi10Mg, d50 about 42-45 micrometres, and Al 4047 (Al-12Si) atomized in our own lab) under "
        "argon or nitrogen in a glove box, expose it to the lab's air (Provo, Utah: about 1,400 m altitude, indoor "
        "relative humidity typically 15-40 %), then dose it again under inert gas, with repeats across several "
        "separately 3D-printed copies of one auger. Please answer from the literature, with numbers and the "
        "conditions they apply to: (1) how fast and how thick the native oxide or hydroxide grows on Al and "
        "Al-Si(-Mg) powder surfaces at room temperature in dry versus humid air, and how much oxide commercial "
        "gas-atomized powder already carries (passivation after atomization, typical oxygen content in ppm, XPS "
        "oxide thickness in nm); (2) measured effects of air or humidity exposure, storage time, reuse or "
        "deliberate oxidation on the flowability of metal additive-manufacturing powders (AlSi10Mg and other Al "
        "alloys, Ti-6Al-4V, 316L, nickel alloys): Hall or Carney flow, angle of repose, avalanche angle "
        "(Revolution, GranuDrum), FT4 basic flow energy and shear-cell cohesion, tapped density, spreadability; "
        "(3) which mechanism dominates such changes at room temperature (oxide growth changing friction, surface "
        "energy and van der Waals forces, adsorbed water and capillary bridges, hydroxide formation, "
        "electrostatics) and how studies separated oxide growth from adsorbed moisture (drying, dry-air versus "
        "humid-nitrogen exposures); (4) how a surface oxide is represented in DEM (friction, rolling friction, "
        "JKR or SJKR surface energy) and any study that inferred a change in surface state from bulk-flow "
        "measurements; (5) which independent measurements can confirm the oxide change (inert gas fusion oxygen "
        "analysis, XPS depth profiling, TGA, dynamic vapour sorption, BET) and their detection limits relative to "
        "the expected change; (6) models of oxide growth on aluminium as a function of composition, temperature "
        "and humidity (Cabrera-Mott, logarithmic and parabolic laws, first-principles or kinetic Monte Carlo) "
        "that could predict the exposure needed for a measurable change. Finish with recommended exposure "
        "conditions and times, controls, and the expected effect size on mass flow or angle of repose, and say "
        "plainly where the literature has no numbers.")),
    "q17_fine_powder_dem_psd": ("LITERATURE_HIGH", (
        "Since that context was written the rig has been run at 0-45 degrees tilt and 15-100 rpm. The auger's "
        "exit is an annulus about 1.07 mm wide (a 0.43 mm radius core tip inside a 3 mm hole), and our LIGGGHTS "
        "twin uses salt-sized spheres (0.36-0.49 mm, three sizes) with Young's modulus softened to 2e5 Pa, about "
        "29,000 grains in the funnel and the lowest 1.5 flight turns. We want to simulate gas-atomized AlSi10Mg "
        "(d50 about 42-45 micrometres, a typical 20-63 micrometre additive-manufacturing cut, with a measured "
        "size distribution) in this auger: about 2e7 particles in the funnel and 1e9 in the whole auger at real "
        "size. Please answer from the literature, with numbers: (1) published DEM of screw or auger feeders, "
        "hoppers or small orifices with real-size particles below 100 micrometres: particle counts, codes (GPU "
        "codes such as Chrono DEM-Engine, Blaze-DEM, MFiX-Exa, Rocky, EDEM GPU, or CPU codes), hardware and "
        "wall-clock cost; (2) coarse-graining (Bierwisch et al. 2009, Radl et al., Thakur et al., Chan and "
        "Washino, Queteschiner et al. multi-level coarse-graining, and later work) for cohesive fine powders: "
        "which scaling rules preserve flow rate, Bond number and arching, and the smallest outlet-to-parcel size "
        "ratio at which coarse-grained discharge still matches the real-size result; is coarse-graining valid "
        "when the outlet gap is only 10-25 primary particles wide; (3) how many size classes a DEM size "
        "distribution needs to reproduce flow rate, packing and segregation, and how the fines tail (below 20 "
        "micrometres) changes cohesion and flow; (4) whether particle size or size-distribution width can be "
        "inferred from bulk-flow measurements: Beverloo empty-annulus (k d) fits of flow rate against orifice "
        "diameter, clogging or arching statistics against outlet size, mass-flow fluctuation statistics, "
        "segregation during discharge, acoustic or imaging methods, and any study that inferred a size "
        "distribution from a feeder's or hopper's flow; (5) the cost of Bayesian or surrogate-based DEM "
        "calibration with polydisperse fine particles. Finish with a recommended route to simulate a 45 "
        "micrometre powder through a 1 mm exit gap on a budget of a few GPU-days or CPU-weeks, and say whether "
        "the size distribution should be measured (laser diffraction, image analysis) rather than inferred.")),
}


def _client():
    from edison_client import EdisonClient

    key = os.environ.get("EDISON_PLATFORM_API_KEY")
    if not key:
        raise SystemExit("EDISON_PLATFORM_API_KEY is not set.")
    return EdisonClient(api_key=key)


def _client_retry(tries: int = 6):
    for attempt in range(tries):
        try:
            return _client()
        except Exception as exc:  # noqa: BLE001
            print(f"login attempt {attempt + 1} failed ({type(exc).__name__}); retrying", flush=True)
            time.sleep(15 * (attempt + 1))
    raise SystemExit("could not log in to Edison")


def dispatch(keys: list[str] | None = None) -> None:
    from edison_client import JobNames

    client = _client_retry()
    ids = json.loads(IDS.read_text()) if IDS.exists() else {}
    for key, (job, text) in QUERIES.items():
        if keys and key not in keys:
            continue
        if key in ids:
            print(f"{key}: already dispatched ({ids[key]['task_id']})")
            continue
        query = CONTEXT + text
        task_id = None
        for attempt in range(6):
            try:
                task_id = str(client.create_task({"name": getattr(JobNames, job), "query": query, "tags": [TAG]}))
                break
            except Exception as exc:  # noqa: BLE001 - the login endpoint intermittently returns 403
                print(f"{key}: attempt {attempt + 1} failed ({type(exc).__name__}); retrying", flush=True)
                time.sleep(15 * (attempt + 1))
                client = _client_retry()
        if task_id is None:
            print(f"{key}: NOT dispatched", flush=True)
            continue
        ids[key] = {"task_id": task_id, "job": job, "job_name": getattr(JobNames, job).value,
                    "dispatched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "query": query}
        IDS.write_text(json.dumps(ids, indent=2) + "\n")
        print(f"{key}: {job} -> {task_id}", flush=True)


def _status(client, task_id: str) -> str:
    return str(client.get_task(task_id=task_id).status)


def status() -> dict[str, str]:
    client = _client_retry()
    ids = json.loads(IDS.read_text())
    out = {}
    for key, ent in ids.items():
        try:
            out[key] = _status(client, ent["task_id"])
        except Exception as exc:  # noqa: BLE001 - report and continue
            out[key] = f"error: {type(exc).__name__}"
        print(f"{key}: {out[key]}", flush=True)
    return out


def _dump(task) -> dict:
    if hasattr(task, "model_dump"):
        return task.model_dump(mode="json")
    return json.loads(json.dumps(task, default=str))


def fetch(keys: list[str] | None = None) -> None:
    client = _client_retry()
    ids = json.loads(IDS.read_text())
    for key, ent in ids.items():
        if keys and key not in keys:
            continue
        task = client.get_task(task_id=ent["task_id"], verbose=True)
        data = _dump(task)
        st = str(task.status)
        (HERE / f"{key}.task.json").write_text(json.dumps(data, indent=2, default=str) + "\n")
        answer = ""
        for path in (("environment_frame", "state", "state", "response", "answer", "formatted_answer"),
                     ("environment_frame", "state", "state", "response", "answer", "answer"),):
            cur = data
            try:
                for p in path:
                    cur = cur[p]
                if isinstance(cur, str) and cur.strip():
                    answer = cur
                    break
            except (KeyError, TypeError):
                continue
        if not answer:
            for k in ("formatted_answer", "answer"):
                v = getattr(task, k, None) or data.get(k)
                if isinstance(v, str) and v.strip():
                    answer = v
                    break
        header = (f"# Edison {ent['job']} task `{ent['task_id']}` ({key})\n\n"
                  f"Status: {st}. Dispatched {ent['dispatched_utc']}.\n\n## Query\n\n{ent['query']}\n\n## Answer\n\n")
        (HERE / f"{key}.answer.md").write_text(header + (answer or "_(no answer text in the task record)_") + "\n")
        ent["status"] = st
        ent["fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        print(f"{key}: {st}, answer {len(answer)} chars", flush=True)
    IDS.write_text(json.dumps(ids, indent=2) + "\n")


def wait(poll_s: int = 120, max_s: int = 3300, keys: list[str] | None = None) -> None:
    client = _client_retry()
    ids = {k: v for k, v in json.loads(IDS.read_text()).items() if not keys or k in keys}
    start = time.time()
    while True:
        states = {}
        for key, ent in ids.items():
            try:
                states[key] = _status(client, ent["task_id"])
            except Exception as exc:  # noqa: BLE001
                states[key] = f"error: {type(exc).__name__}"
        print(f"[{int(time.time() - start)} s] " + ", ".join(f"{k.split('_')[0]}={v}" for k, v in states.items()),
              flush=True)
        if all(v in DONE for v in states.values()):
            break
        if time.time() - start > max_s:
            print("not all finished; fetching what is there", flush=True)
            break
        time.sleep(poll_s)
    fetch(keys)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "dispatch":
        dispatch(sys.argv[2:] or None)
    elif cmd == "status":
        status()
    elif cmd == "wait":  # wait [max_s] [key ...]
        nums = [a for a in sys.argv[2:] if a.isdigit()]
        wait(max_s=int(nums[0]) if nums else 3300, keys=[a for a in sys.argv[2:] if not a.isdigit()] or None)
    elif cmd == "fetch":  # fetch [key ...]
        fetch(sys.argv[2:] or None)
    else:
        raise SystemExit(__doc__)
