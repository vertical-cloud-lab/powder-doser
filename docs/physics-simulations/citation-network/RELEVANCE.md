# Which cited and citing works of El Kassem et al. (KONA 2021) matter most for this project

Asked on PR #196 (4 Dec 2026): *"for the KONA paper, look at all cited and citing articles. Which ones are most
relevant? Use Pi as needed to access the full articles for ones you identify."*

All 76 works are scored: KONA's 54 references and the 22 works that cite it. That is one more citing work than on
23 Nov, Tănase et al. 2026 (*Processes*, a bibliometric review of DEM parameters for agricultural materials). The
scores, topics, reasons and how each work was read are in [`relevance_table.md`](relevance_table.md), generated
by [`relevance.py`](relevance.py) (also [`relevance.json`](relevance.json)).

Scoring, against what the project does (the auger doser as a probe of powder flow, DEM and physics-based
inference of properties, multi-task BO, validation on held-out tests):

- **5:** a direct precedent, or a method the paper has to engage with;
- **4:** needed for one part of our method;
- **3:** useful background for a section;
- **2:** generic background;
- **1:** not relevant here.

| score | 5 | 4 | 3 | 2 | 1 |
|---|---|---|---|---|---|
| works | 4 | 13 | 16 | 25 | 18 |

## In short

- **The most relevant work is not in KONA's reference list.** It is the same group's 2020 *J. Drug Deliv. Sci.
  Technol.* paper, which cites KONA. It tested 10 pharmaceutical powders with 30 attributes measured on the same
  lots, in 72 dosing runs, then applied PCA and regression. The paper is paywalled, but the first author's
  open-access RWTH dissertation (El Kassem 2021, [doi:10.18154/RWTH-2021-02069](https://doi.org/10.18154/RWTH-2021-02069))
  carries the same study with every table. It was read in full through the Pi and its tables are transcribed in
  [`elkassem2021_data/`](elkassem2021_data/). The dissertation says plainly that predicting a new powder from its
  attributes "did not work well", and puts this down to too few powders (10). That is the same lesson as run 33
  (12 powders with handbook labels; 25 to 30 jars needed) and supports [`SAME_JAR.md`](../runs/heldout-powders/SAME_JAR.md).
- **Three references score 5**, all on calibration from bulk tests:
  - Roessler et al. 2019, Part I: why one test admits many parameter sets, and how a second test picks one.
    This is our identifiability question (run 29).
  - Roessler & Katterfeld 2019: cohesive calibration on a simple angle-of-repose test, with simplified JKR cohesion.
  - The group's CPM paper (2021, online 2020): the same DoE-and-regression method on a free-flowing and a cohesive lactose, with
    SJKR cohesion. It is the group's only cohesive calibration.
- **Thirteen more score 4.** They group into:
  - screw mechanics: Owen & Cleary 2009, Roberts 1999, Fernandez et al. 2011;
  - simulation shortcuts: Lommen et al. 2014 on lowering stiffness. Edison's reading of it is a warning: our
    DEM's stiffness is about 50 times below the range that work calls safe;
  - calibration and flow tests: Coetzee 2017, Johnstone 2010, Westbrink et al. 2020, Krantz et al. 2009,
    Lumay et al. 2012, Wensrich & Katterfeld 2012;
  - feeders: the group's PAMM 2018 and 2021 loss-in-weight papers, and Katagiri et al. 2021.
- **Re-analysing the dissertation's data shows why our doser is a different instrument.** Their vertical, stirred
  augers run with the flights full. On their auger C, mass per revolution is 0.82 to 1.20 times bulk density × swept
  volume for all 10 powders, however cohesive. A line on bulk density predicts a held-out powder to 0.087 decades. A line on angle of repose
  does worse than the plain mean.

  Our tilted auger runs 0.01 to 20 % full, and the angle of repose controls it. The same contrast holds for speed
  dependence: their exponent stays near 1 whatever the angle of repose, while ours rises with it (Spearman ρ
  +0.03 there, +0.76 here). [Figure below.](#what-the-dissertations-data-say-about-our-doser)
- **For the paper:** cite El Kassem 2020 (JDDST) and the dissertation as the multi-powder precedent, with its own
  conclusion that 10 powders were too few. Cite Roessler et al. (both 2019 papers) and the CPM paper for cohesive
  calibration and ambiguous parameter sets. Use the re-analysis, carefully, to argue that a partly filled,
  outlet-limited auger reads flowability while a full volumetric auger mostly reads bulk density.
- **Most of the network is generic.** 43 of the 76 works score 1 or 2: DEM classics, contact laws, reviews, the
  authors' papers from other fields, and design-of-experiments primers.

## The works that matter most

Ranked within each score. *Read* says how the ranking was informed; full details are in the table.

### Score 5

1. **El Kassem, Heider, Brinz, Markert 2020, *J. Drug Deliv. Sci. Technol.* 60:101950** (cites KONA). A multivariate study of
   auger dosing:
   - 10 powders: Emcompress, SpheroLac 100, Vivapur 12 and 101, Glucidex IT 19, InhaLac 251, Arbocel P 290,
     magnesium stearate, maize starch and ascorbic acid;
   - 30 attributes on the same lots: PSD, shape, bulk, tapped and true density, porosity, compressibility,
     permeability, moisture, Carr index, angle of repose, and shear cell;
   - three augers at 400, 600 and 800 rpm;
   - responses: feed rate, its RSD, the share of the fill dosed, and dosing time.

   PCA gave six components. The regression for predicting a new powder failed, and they say why (quoted below).
   *Read:* the dissertation, Chapters 2 and 3 and Tables 2.2, 2.3 and 3.1 to 3.3, through the Pi.
   ScienceDirect showed its bot check.

   > "the underlying target after performing the PCA and regression analyses was to assess the feasibility of
   > predicting the performance of auger feeders from powder attributes … Unfortunately, the prediction model did
   > not work well here, where the prediction errors were relatively high. This is due to the insufficient data
   > set … one of the proposed solution approaches for future work is to increase the number of studied powders"
   > (dissertation, §3.5.2).
2. **Roessler, Richter, Katterfeld, Will 2019, *Powder Technol.* 343:803–812, Part I** (KONA ref. 41). Calibration
   with one test leaves many parameter sets that fit equally well. A second test, chosen because it responds
   differently, picks one. KONA compares its 20 DEM runs with this paper's 384. This is the reference for our
   identifiability checks (runs 28 and 29, Edison q10) and for why the tilt sweep is worth more than one tilt.
   *Read:* not opened. Elsevier was not requested after its bot check (below), and Edison q14 summarised it from
   citing works: a single
   angle of repose leaves an isoline of sliding and rolling friction, and a draw-down or shear test, each with
   several outputs, cuts across it.
3. **Roessler & Katterfeld 2019, *Particuology* 45:105–115** (KONA ref. 40). Cohesive calibration on a pull-up
   angle-of-repose test with SJKR cohesion. It is the closest published method to fitting our cohesive powders'
   contact parameters.
   - The final angle of a cohesive heap was too variable to fit (40° to 84° for wet sand).
   - They fit how the column bends, as its diameter at four heights, and the height at which it first collapses.
   - Sliding friction, rolling friction and cohesion energy were swept together. The best fit was 0.5, 0.9 and
     520 kJ/m³, at 4.4 % deviation, with no uncertainty.

   For us, transient parts of the fingerprint (afterflow, no-flow increments, tap release) may separate cohesion
   from friction better than steady mass per revolution. *Read:* Edison q14 read the full text.
4. **El Kassem, Salloum, Brinz, Heider, Markert 2021, *Comp. Part. Mech.* 8:87–111** (KONA ref. 12). Uses the same
   DoE-and-regression calibration, on a funnel angle-of-repose test plus porosity. It covers SpheroLac 100
   (free-flowing) and InhaLac 251 (cohesive, SJKR cohesion C<sub>pp</sub> = 50 kJ/m³). It is the only place the
   group calibrates a cohesive powder. KONA then drops cohesion and does a single free-flowing lactose.
   *Read:* full text through the Pi (23 Nov), and the dissertation's Chapter 4.

### Score 4

- **Screw mechanics**, for auger redesign (#204), for a prior mean, and for why fill level matters. Elsevier was
  not requested after its bot check; Edison q15 read what it could.
  - Owen & Cleary 2009 (ref. 34), read in full by Edison. A 38 mm screw with about a 1 mm flight gap, at
    600–1400 rpm, 30–70 % fill and 0–90° upward tilt. Findings:
    - flow falls about linearly with upward tilt to 60°, then levels off;
    - flow scales with fill;
    - no single power law in speed;
    - DEM ran 16 % and 24 % low against experiment at 30° and 60°.

    Our tilt runs the other way (outlet lowered, so gravity helps), and their grains were too big to pass the gap.
  - Roberts 1999 (ref. 39): mass flow = bulk density × volumetric efficiency × area × pitch × speed, with
    efficiency = vortex term × fullness term. The original was not reachable, so the equations come from later
    reproductions. This is the screw model run 24 left out. Edison suggests it as a prior mean, with an added
    leakage term for our 1.07 mm annulus (about 2.7 salt grains wide), which it thinks may drive afterflow.
  - Fernandez, Cleary, McBride 2011 (ref. 14): how pitch, shaft and flights set hopper drawdown. A standard screw
    draws only from the back of the hopper. In the 2009 conference version Edison read, screw-face friction moved
    flow by up to 30 %.
- **Lommen, Schott, Lodewijks 2014** (ref. 25): how far particle stiffness can be lowered before bulk responses
  change. The works that cite it report:
  - little change over 10⁷ to 10¹¹ Pa;
  - shear modulus of at least about 10⁸ Pa and overlaps under about 0.3 % as a rule of thumb.

  Our twin uses E = 2×10⁵ Pa. Matching salt's 105 mg/rev is necessary but not enough. Edison asks for a
  stiffness convergence check: raise E towards 10⁷–10⁸ Pa while watching overlap, packing, mass per revolution,
  torque and clearance leakage. No such run exists in `runs/` yet. *Read:* Edison q15, from citing works.
- **Coetzee 2017** (ref. 8): the standard calibration review, covering direct measurement against bulk
  calibration and non-unique sets. It frames the inference section. *Read:* not opened; Edison q14 drew instead
  on Coetzee & Scheffler 2023 (below) and a 2019 calibration white paper. Their advice:
  - use at least as many independent bulk responses as unknown parameters;
  - calibrate a dry material first, then add cohesion;
  - report correlated parameters, not unique constants.
- **Johnstone 2010, Edinburgh PhD thesis** (ref. 20):
  - calibration from a rotating drum and confined compression, by DoE, regression and a desirability search;
  - then validated on a footing-penetration test kept out of the fit, to within 10 %;
  - an early held-out check like ours, though on beans, not powders.

  *Read:* full text through the Pi (open access).
- **Westbrink, Elbel, Schwung, Ding 2020/21** (cites KONA): multi-objective reinforcement learning on static and
  dynamic angle of repose, fitting friction, rolling friction, restitution and SJKR cohesion.
  - Pretrained on 10,648 proxy simulations, it then needed 7 to 13 DEM runs per new material.
  - A draw-down test held out of the fit transferred well, e.g. a shear angle of 29.4° against 30° for plastic
    granulate.

  It is amortised calibration across materials, as our emulator aims for, and it has a held-out check. It returns
  one parameter set, not a posterior. *Read:* Edison q14 read the first author's thesis (2023, chapter 5).
- **Krantz, Zhang, Zhu 2009** (ref. 22): static and dynamic flow tests on the same powders disagree in rank. This
  is the reference for expecting only partial agreement between properties inferred by the doser and #205's
  held-out tests. *Read:* not read (Elsevier, not requested after its bot check).
- **Lumay et al. 2012** (ref. 26): automated heap, drum, tapping and shear tests (GranuHeap, GranuDrum,
  GranuPack), the commercial versions of #205's in-house tests. *Read:* not read; the repository preprint did not
  load.
- **Wensrich & Katterfeld 2012** (ref. 48): rolling friction as a stand-in for particle shape, as in our twin
  and run 15, and where it stops working. *Read:* not read (Elsevier, as above).
- **El Kassem et al. 2018, *PAMM*** (ref. 11): the group's first auger-dosing DEM paper. *Read:* not read; Wiley
  blocked the browser. Its content is carried into the dissertation.
- **El Kassem et al. 2021, *Pharm. Dev. Technol.* 26:559–575** (cites KONA): a vertical loss-in-weight auger feeder for
  cohesive powders.
  - Magnesium stearate and micronised paracetamol were dosed, the latter with an 11.8 % mismatch between
    loss-in-weight and gain-in-weight.
  - As the container empties, the powder "became less compressed … [which] aided to a decrease in the ṁ". This
    is the drawdown effect seen in #140 and run 34, and an argument for the fixed-fill protocol.

  *Read:* full text through the Pi (BYU subscription).
- **Katagiri et al. 2021, *Mater. Trans.*** (cites KONA): calibrates DEM from a vibration feeder's own output by a
  genetic algorithm, with run time as a second objective. It is the only citing work besides the group's own that
  calibrates from a feeder, though with e-waste items, not powders. *Read:* full text through the Pi (23 Nov).

### Score 3, briefly

These are worth a sentence where the topic comes up:

- angle-of-repose method and physics: Al-Hashemi & Al-Amoudi 2018; Zhou et al. 2002 (Edison q15 found only
  qualitative trends);
- rolling-resistance models: Ai et al. 2011;
- coarse-graining: Bierwisch et al. 2009. Needed before fine AM powders are simulated with enlarged grains; run 32
  found that risky at our 2.5-grain exit;
- other screw DEM: Shimizu & Cundall 2001 (flags the screw–casing clearance as important); Moysey & Thompson
  2005; Cleary 2007; Owen & Cleary 2010;
- a cautionary calibration-to-validation transfer: Marigo & Stitt 2015, read in full. A sand-pile calibration
  carried to rotating drums was "not wholly successful" quantitatively;
- statistical sensitivity of DEM outputs: Yan et al. 2015; Wilkinson et al. 2017 (FT4);
- LIGGGHTS: Kloss et al. 2012;
- calibration methods: Nasato et al. 2021 (neural network on coarse-grained shapes), García Montagut et al. 2025
  (four tests and a GA, read in full), and Díaz Muñoz et al. 2026 (polyhedral pharmaceutical granules; abstract
  only, as Edison q14 could not open it either).

## What the dissertation's data say about our doser

![El Kassem's augers run full whatever the powder; ours runs nearly empty, and cohesion sets how empty](elkassem2021_data/elkassem_vs_battery.png)

*Blue: El Kassem's auger C at 400 rpm, 10 powders, with angle of repose and bulk density measured on the same lots
(dissertation Tables 2.2, 2.3 and 3.1 to 3.3). Orange: our tilted auger at 45° and 30 rpm, 12 of Sam's 13
battery powders (the 12 with a handbook angle of repose and bulk density); open squares barely flow. Fill fraction
= mass per revolution ÷ (bulk density × swept volume per revolution; ours 2904 mm³, run 24). Panel (b) uses the
median over augers for El Kassem and protocol D for ours. Code: [`elkassem2021_data/`](elkassem2021_data/).*

| | El Kassem (10 powders, 3 vertical stirred augers, 400 to 800 rpm) | Ours (Sam's battery, tilted auger, 15 to 100 rpm) |
|---|---|---|
| Fill fraction | 0.82 to 1.20 on auger C, every powder | 0.0001 to 0.20 at 45° |
| What sets mass per revolution | Bulk density: a line on it predicts a held-out powder to 0.087 decades, against 0.194 for the mean | Angle of repose: ρ = −0.84 at 45° (n 12) |
| Angle of repose vs mass per revolution | ρ = −0.13; a line on it misses by 0.223 decades, worse than the mean | ρ = −0.84 |
| Speed exponent vs angle of repose | ρ = +0.03; exponent 0.86 to 1.09 on auger C | ρ = +0.76 (n 11); 0.53 to 1.36 |
| Where cohesion does show | How much of the fill gets dosed (ρ −0.67 against angle of repose and Carr index, +0.85 against d50); feed-rate RSD (ρ +0.73 against moisture, −0.70 against bulk density) | Mass per revolution, speed exponent, dose time and dose error |

- **Two regimes.** A stirred, full-flight auger is a volumetric meter: it delivers its swept volume at the bulk
  density, and cohesion only shows at the margins: incomplete emptying, scatter, and one failure (magnesium
  stearate on auger B, whose rate fell as speed rose). Our auger is limited by its 1.07 mm exit annulus, so how
  freely the powder flows decides how much leaves. Each revolution then carries information about flowability
  that a full auger's does not.
- **One shared sign.** Maize starch (14 µm, cohesive) has a speed exponent of 1.63 on El Kassem's auger A (0.95
  on auger C). That is above 1, like our cohesive powders, but it is a single case.
- **Caveats.** The devices, speeds and stirring differ. Our angle of repose and bulk density are handbook values,
  not measured on our lots, and their ten powders are all pharmaceutical. This is a qualitative contrast, not a
  pooled fit. It is the comparison the paper needs, though: it answers "why not use a standard volumetric auger?"
  with the precedent's own data.

## How the works were read

- **Through the doser Pi, 4 Dec 2026.** Headed Chrome on the runner, under Xvfb, with traffic leaving through
  the Pi as a SOCKS5 tunnel (BYU network), throttled to 400 kB/s. The browser did not hide that it was
  automated, and any publisher bot check was left alone, not bypassed. Script:
  [`pi_fulltexts_ranked.py`](pi_fulltexts_ranked.py). Log of every attempt, with sha256 of what was read:
  [`manifest.json`](manifest.json).
  - *Read in full:* the El Kassem dissertation (RWTH, open access); El Kassem et al. 2021, *Pharm. Dev. Technol.*
    (Taylor & Francis, through BYU's subscription); Marigo & Stitt 2015 (KONA, open); Johnstone 2010 (Edinburgh
    Research Archive, open). Earlier, on 23 Nov: the KONA paper, the CPM paper, Katagiri et al. 2021, García
    Montagut et al. 2025 and Imole et al. 2016.
  - *Bot check shown, left alone:* ScienceDirect on the first try (the JDDST paper). No further Elsevier papers
    were requested, so as not to keep hitting it from BYU's shared address. The one exception was Yan et al. 2015,
    whose Springer DOI unexpectedly redirected there. Wiley
    (PAMM 2018), ASCE (Shimizu & Cundall 2001) and AIP (Sementsov et al. 2024) also showed bot checks.
  - *No PDF found:* Inderscience (Cleary 2007, Owen & Cleary 2010), ORBi (Lumay et al. 2012 preprint), and
    Guo et al. 2025.
- **Edison** (literature search with its own full-text access) for the papers the browser could not open.
  - q14 covered the calibration papers. It read Roessler & Katterfeld 2019 and Westbrink's thesis in full, but
    not the JDDST, PAMM, Roessler Part I, Díaz Muñoz or Coetzee 2017 papers.
  - q15 covered screw mechanics. It read Owen & Cleary 2009 and the 2009 Fernandez paper in full; the other five
    it reconstructed from citing works.
  - So for the JDDST study, our route through the dissertation got further than Edison's.
- **Abstracts** from OpenAlex and Semantic Scholar for everything else.
- **Nothing paywalled is committed:** no PDFs, text or figures, only notes. The dissertation is "All rights
  reserved", so only its numbers are transcribed, with the source given in every file.
- **The Pi** only relayed traffic: nothing was installed or written on it.

## What Edison adds

Both tasks succeeded (sent about 23:09 UTC, done by 23:31): [q14 answer](../edison/q14_kona_neighbours_calibration.answer.md)
and [q15 answer](../edison/q15_kona_neighbours_screw_mechanics.answer.md), with full task records next to them.
What changed in the ranking:

- **Westbrink et al. moved from 3 to 4.** The thesis behind the paper holds a draw-down test out of the fit and
  amortises calibration across materials. Both are things our plan claims, so the paper should cite it as the
  nearest non-Bayesian version.
- **Roessler & Katterfeld 2019 stays at 5, for a new reason.** The final angle of a cohesive heap was too
  variable to fit, so they fit the transient instead. This argues for putting afterflow, no-flow and tap release
  in the likelihood, not only mass per revolution.
- **A to-do for the DEM, not for the paper's citations.** q15 reads the stiffness literature as saying E = 2×10⁵
  Pa is below where bulk responses are known to be safe. A stiffness convergence check on the auger outlet
  (overlap, packing, mg/rev, torque, leakage) should come before the DEM is used to infer powder properties.
- **A prior mean for the BO and the emulator.** Use a Roberts-type throughput, bulk density × efficiency × swept
  volume × speed. Add a tilt factor and a leakage term through the annulus, and let the discrepancy term absorb
  the rest. It fits El Kassem's full augers (fill near 1) but not ours (fill 0.01 to 20 %), which is why the
  leakage term matters.
- **Edison could not verify the JDDST paper** and said not to lean on second-hand descriptions of it. The
  dissertation closes that gap: its tables are in [`elkassem2021_data/`](elkassem2021_data/).

## Also worth reading (outside the network)

- **Coetzee & Scheffler 2023**, "Review: The Calibration of DEM Parameters for the Bulk Modelling of Cohesive
  Materials", *Processes* 11:5, [doi:10.3390/pr11010005](https://doi.org/10.3390/pr11010005) (open access). It is newer
  than anything in KONA's list and covers the cohesive case KONA leaves out.
- From [`README.md`](README.md): Imole et al. 2016 (DEM fit to a screw doser's mass per dose) and Shen et
  al. 2021 (wheat flour fit to screw-conveyor flow), both found by Edison q13. Also Cao et al. 2024 (the size of a
  material library) and Kruppa et al. 2022 (closed-loop screw dosing).

## KONA's reference list has two wrong DOIs

Ref. 9 (Cundall & Strack 1979) points to a 1969 psychiatry paper, and ref. 51 (an overview of pharmaceutical
powder flow) points to a urology paper. The table gives Cundall & Strack's correct DOI and leaves ref. 51 without
one.
