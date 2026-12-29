# Where this kind of calibration work is published

Follow-up 6 from the Dec 4 meeting ([transcript](transcript.md)): KONA and a few journals close to it that publish
DEM calibration.

**How the list was made.**

- **Citation network.** The first count is where KONA 2021 (El Kassem et al.) draws its references and where the
  works citing it appeared. It comes from the citation network on this PR
  ([`../citation-network/network.json`](../citation-network/network.json): 54 references, 21 citing works).
- **Papers we read.** Added to that are the venues of the calibration papers that Edison q15–q17 and the KONA
  comment leaned on.
- **Venue facts.** Publisher and access are given as commonly known. Check the current author guidelines before
  submitting.

## Core powder-technology journals

| Journal | Publisher, access | KONA 2021's network: references / citing | Why it fits | Example from our sources |
|---|---|---|---|---|
| **KONA Powder and Particle Journal** | Hosokawa Powder Technology Foundation; free to read on J-STAGE | 1 / 2 | The paper we build on (an original research paper there, not only reviews). Small, selective, read by the powder-technology community | El Kassem et al. 2021 (the auger-dosing calibration) |
| **Powder Technology** | Elsevier; subscription with an open-access option | **15 / 4** | The main venue for DEM calibration, coarse-graining and feeder studies. Most of KONA's references are here | Hu, Chan, Tsuji, Tanaka and Washino 2022 (coarse-graining); Lubbe et al. 2022 (Bayesian calibration of GPU-DEM); Coetzee 2017 (the calibration review) |
| **Advanced Powder Technology** | Elsevier, for the Society of Powder Technology, Japan | 2 / 1 | Same community; strong on cohesive powders and coarse-graining | Washino et al. 2025 (coarse-grained DEM of cohesive packing) |
| **Particuology** | Elsevier, for the Chinese Society of Particuology | 3 / 1 | DEM of particle flow and calibration | – |
| **Computational Particle Mechanics** | Springer | 3 / – | Methods: contact models, coarse-graining, calibration procedures | – |
| **Chemical Engineering Science** | Elsevier | 3 / – | Process-scale DEM (feeders, mixers) | – |
| **Granular Matter** | Springer | – / – | Not in KONA's network, but publishes calibration and rolling-friction work regularly | – |

## Open-access and application journals

| Journal | Publisher, access | Network | Why it fits | Example |
|---|---|---|---|---|
| **Minerals**, **Processes** | MDPI; open access, fast | Minerals: – / 2 | Two of KONA 2021's citing works; Processes carries DEM software papers | Fang et al. 2021, Chrono::GPU (Processes) |
| **Journal of Manufacturing and Materials Processing** | MDPI; open access | – | Bayesian-optimization DEM calibration for AM powders | Katagiri, Kusano and Watanabe 2025 (BO-based DEM parameter identification, applied to powder spreading) |
| **Progress in Additive Manufacturing** | Springer | – | DEM calibration of AM powders | Sani et al. 2026 (calibrating AM powders in a rotating drum with Froude scaling) |
| **Additive Manufacturing**, **Powder Metallurgy** | Elsevier; Taylor & Francis | – | AM-powder flow and spreading, for the AlSi10Mg and oxidation work | – |
| **Digital Discovery** | RSC; open access | – | Self-driving-lab hardware and data; fits the doser-as-instrument angle | – |
| **Journal of Open Source Software** | open access | – | For the twin and calibration code as software | Cheng et al. 2024 (GrainLearning) |

## Which one, for what

- **The calibration method itself** (a dosing fingerprint, a DEM twin, Bayesian optimization instead of a DOE):
  Powder Technology has the largest audience for it. KONA is the natural answer to El Kassem et al. and is free to
  read. Advanced Powder Technology or Particuology are close alternatives.
- **Fine AM powders and the oxidation study:** Progress in Additive Manufacturing, Additive Manufacturing, or JMMP,
  where Katagiri et al. published BO-based calibration.
- **The doser as a self-driving-lab instrument that also measures powder properties:** Digital Discovery.
- **The code:** JOSS, alongside whichever paper.

## Question for Sterling

Which audience is the first paper for: powder technology (the calibration method), additive manufacturing (the
metal powders), or self-driving labs (the instrument)? That decides between Powder Technology or KONA, an AM
journal, and Digital Discovery.
