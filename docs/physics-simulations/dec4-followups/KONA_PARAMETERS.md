# KONA's DEM parameters next to ours

Follow-up 1 from the Dec 4 meeting ([transcript](transcript.md), 4:22 to 8:16): "the table of fixed and varied DEM
parameters, with values and sources", because the lab has not had to choose some of them before (Young's modulus).

**The paper.** El Kassem, Salloum, Brinz, Heider and Markert, "A Semi-Automated DEM Parameter Calibration Technique of
Powders Based on Different Bulk Responses Extracted from Auger Dosing Experiments", *KONA Powder and Particle Journal*
38 (2021) 235–250, [doi:10.14356/kona.2021010](https://doi.org/10.14356/kona.2021010), CC BY 4.0.

- **Where the values come from:** read from the open-access PDF on J-STAGE (Tables 1–5 and 7, §2–3), the same file
  as the 23 Nov read through the Pi (9,649,827 bytes, sha256 `f365d0fe…409e`, as in
  [`../citation-network/manifest.json`](../citation-network/manifest.json)).
- **Ours:** the PR #180 salt twin, as used by every auger run on this PR (runs 1, 32 and 35). Its values and their
  sources are from #180's `sim/dem/README.md` (branch `claude/issue-158-20261010-0534`).

## The two set-ups in brief

| | KONA (El Kassem et al. 2021) | Ours (PR #180 twin) |
|---|---|---|
| Powder | SpheroLac 100, crystalline lactose monohydrate, free-flowing | Table salt (NaCl), free-flowing |
| Device | Vertical micro-auger in a 45° steel funnel (Ø63 → Ø6 mm), 400–800 rpm, 6 g fill, onto a 0.1 mg balance in a glass cup | 3D-printed PLA auger in a rotating tube, 20.9 mm bore, cone to a Ø3 mm exit with the core tip inside it, tilted 0–45°, 15–100 rpm |
| What is simulated | The whole 6 g dose (5.2 g analysed), 7.6–22.8 s of flow per run | The funnel plus the lowest 1.5 flight turns, topped up from above, 0.25–1.5 revolutions per run |
| Code and hardware | LIGGGHTS-Premium 4.X (DCS Computing), 64 CPU cores | LIGGGHTS-PUBLIC 3.8 (Debian package), 1–2 cores of a 4-vCPU runner |
| Fit targets | Angle of repose of the heap in the cup, bulk density in the funnel, mass flow (g/s) at 3 speeds | None yet. The twin is a forward model compared with mg/rev at several tilts |
| Fit method | Quadratic D-optimal design, 20 runs (Cornerstone 6.1.1.1), multivariate regression, overlaid contour plots, one parameter set per speed | Not done yet; see [`BO_CALIBRATION.md`](BO_CALIBRATION.md) |

## Parameter table

"Fixed" means held constant through the study. "Varied" means a factor of KONA's 20-run design. The last column says
where the value came from: *measured*, *literature* (with the citation the paper gives), *assumed* (no source given),
or *calibrated*.

| Parameter | Unit | KONA value | KONA: fixed or varied, and source | Our value | Our source |
|---|---|---|---|---|---|
| Contact law, normal and tangential | – | Hertz–Mindlin | fixed; Hertz 1882, Mindlin 1949 | Hertz–Mindlin with tangential history (`model hertz tangential history`) | standard; #180 |
| Rolling resistance model | – | EPSD2 (elastic-plastic spring-dashpot), damping torque off | fixed; Ai et al. 2011, Iwashita & Oda 2000 | EPSD2 (`rolling_friction epsd2`) | #180; it stands in for the cubic grain shape |
| Cohesion model | – | none (free-flowing powder) | fixed | none for salt. SJKR, k = 750–6000 J/m³, for the "cohesive" variants only | #180; runs 2–8, 32 |
| Particle shape in the model | – | spheres | fixed; measured aspect ratio 0.746 and roundness 0.891 (Camsizer XT dynamic image analysis) were judged near-spherical | spheres | #180; salt is cubic, so rolling friction stands in for shape |
| Particle size in the model | µm | **690**, one size | fixed; measured D[4,3] = 115 µm (Camsizer XT), scaled up 6× by coarse-graining (Bierwisch et al. 2009) | **361 / 425 / 489** (30 / 40 / 30 % by number), real size | assumed: the handbook d50 of table salt (#163) ± 15 %. No size distribution has been measured |
| Particle density | kg/m³ | 1536.1 | fixed; **measured** (helium pycnometer, Ultrapyc 1200e) | 2165 | literature: NaCl handbook value (#163) |
| Young's modulus, particle | Pa | **2.6 × 10⁷** (0.026 GPa) | fixed; reduced from the real value "within a certain permissible limit" to save time, following Govender et al. 2015 and Marigo & Stitt 2015 (real lactose value not given) | **2 × 10⁵** | assumed: softened about 2 × 10⁵ times from NaCl (about 37 GPa, the Hill average of its single-crystal constants). See run 35 below |
| Young's modulus, auger and funnel | Pa | 2.0 × 10¹¹ | fixed; literature (MakeItFrom 2019a, stainless steel EN 1.4404) | 2 × 10⁵ (the deck gives walls the grains' value) | our input decks; PLA is about 3.5 × 10⁹ |
| Young's modulus, catch container | Pa | 6.78 × 10¹⁰ | fixed; literature (MakeItFrom 2019b, borosilicate glass 3.3) | – (grains are counted and deleted below the exit) | – |
| Poisson's ratio, particle | – | 0.3 | fixed; no source given | 0.3 | assumed (#180); NaCl is about 0.25 |
| Poisson's ratio, walls | – | 0.28 (steel), 0.21 (glass) | fixed; MakeItFrom 2019a, b | 0.3 | our decks (same as grains) |
| Restitution, particle–particle | – | 0.2 | fixed; assumed | 0.5 | assumed (#180) |
| Restitution, particle–wall | – | 0.2 | fixed; assumed | 0.5 | assumed (#180) |
| Sliding friction, particle–particle (μs,pp) | – | **0.3 / 0.55 / 0.8** | **varied**; range after Roessler & Katterfeld 2019 and Wilkinson et al. 2017. **Calibrated: 0.523 / 0.313 / 0.51** at 400 / 600 / 800 rpm | **0.5** (0.3 on the "smooth" end of run 32's path) | assumed: "uncalibrated, typical values for salt" (#180) |
| Sliding friction, particle–wall (μs,pw) | – | **0.1 / 0.25 / 0.4** | **varied**; same sources. **Calibrated: 0.375 / 0.36 / 0.347** | **0.4** (grain on PLA) | assumed (#180). Test 3 of #205 (tilting plate) would measure it |
| Rolling friction, particle–particle (μr,pp) | – | **0.1 / 0.4 / 0.7** | **varied**; same sources. **Calibrated: 0.1 / 0.32 / 0.1** | **0.3** (0.1 on the "smooth" end) | assumed (#180) |
| Rolling friction, particle–wall (μr,pw) | – | 0.2 | fixed; assumed | 0.3 (the decks use one value for every pair) | assumed (#180) |
| Restitution and friction, wall–wall | – | 0.2 | fixed; needed only to complete LIGGGHTS's material matrix | 0.5 and 0.4 | the same; no effect |
| Auger speed | rpm | **400 / 600 / 800** | **varied** (a process factor of the design) | 15–100 (30 in the fingerprint) | a test condition, not a fit parameter |
| Tilt | ° | – (vertical auger) | – | 0–45 | a test condition |
| Time step | s | 2.62 × 10⁻⁶, below 20 % of the Rayleigh time | fixed; Rayleigh time after Li et al. 2005 | 2.06 × 10⁻⁵ (0.2 of the Rayleigh time, #180) or 3.09 × 10⁻⁵ (0.3, runs 32 and 35) | #180; the same formula |
| Number of particles | – | 22,705 (the 6 g fill) | fixed | about 29,000 at the start, kept topped up | #180 |
| Gravity | m/s² | 9.81 | fixed | 9.81, tilted with the auger | – |
| Measured responses | – | angle of repose 33.2–33.4°, bulk density 0.758 g/cm³, mass flow 0.2568 / 0.3744 / 0.5074 g/s | the fit targets (Tables 5, 8). Total translational kinetic energy was simulated but not measured, so not fitted | mg/rev at 0, 22.5 and 45° (Sam's battery) and at 27.5° (#180: 105 ± 11 mg/rev) | comparisons, not fit targets |

KONA reports its calibrated runs within 0.87 % (mean) and 2.86 % (worst) of the measured responses (its Table 8).
The 20 design runs and the three confirmation runs are its Tables 3 and 7.

## What the comparison shows

1. **Every parameter we use has a counterpart in KONA's table.** KONA adds two things we don't do: real wall
   stiffnesses and Poisson's ratios for steel and glass, and a measured particle density, size and shape for its lot.
   We add tilt, cohesion (for the non-salt powders) and a three-size distribution at real size.
2. **Their "calibrated" friction values depend on speed.** At 400 and 800 rpm the fit lands on μs,pp 0.51–0.52 and
   μr,pp 0.1; at 600 rpm on μs,pp 0.31 and μr,pp 0.32. One powder cannot have two sets of contact parameters. This is
   the trade-off between sliding and rolling friction that run 29 found for our tilt sweep. A fit of all conditions at
   once, with uncertainty, would show it as a ridge in the posterior instead of three different points
   ([`BO_CALIBRATION.md`](BO_CALIBRATION.md)).
3. **Our particles are 130 times softer than theirs.** KONA's 26 MPa is close to the 20 MPa top level of the stiffness
   check (run 35, [`../runs/dem-stiffness-check/`](../runs/dem-stiffness-check/README.md)).
4. **About half of KONA's fixed values are assumed, like ours.** Restitution 0.2 and particle–wall rolling friction 0.2
   carry no source, and the friction ranges come from other materials (Roessler & Katterfeld's bulk materials,
   Wilkinson et al.'s DEM of a Freeman rheometer). The values with real sources are the ones that are easy to
   measure (density, size, shape) or that hardly matter (the walls' modulus).
5. **Coarse-graining.** KONA scaled its 115 µm lactose up 6× to 690 µm with no cohesion. The exit was 6 mm, about
   9 coarse grains wide. Our exit annulus is 1.07 mm, 2.5 salt grains wide, so the same trick at the same factor
   would leave fewer than one coarse grain across it for AlSi10Mg ([`PARTICLE_SIZE.md`](PARTICLE_SIZE.md)).

## How to choose each parameter for our powders

The order follows Edison q2's staged calibration: measure what can be measured, fix what hardly matters, and leave
only the rest to the fit.

| Parameter | How to set it | Status |
|---|---|---|
| Particle density | Handbook value, or a helium pycnometer (as KONA did) for a mixed or unknown powder | handbook values in #163 |
| Size distribution | **Measure** it (sieves for salt-sized powders, image analysis for fine ones; [`PARTICLE_SIZE.md`](PARTICLE_SIZE.md)). Use 3–6 size classes | not measured for any jar |
| Shape | Spheres plus rolling friction, unless the shape is extreme (run 15 found 8-sphere cube clumps and spheres with rolling friction give similar heaps) | spheres |
| Young's modulus | **Not a material property to calibrate but a numerical setting:** choose the softest value at which the responses you fit stop changing. Run 35 tests this for our twin | 2 × 10⁵ Pa; see run 35 |
| Poisson's ratio | 0.25–0.3; it hardly matters | 0.3 |
| Wall modulus and Poisson's ratio | Real PLA values (3.5 GPa, 0.36) are fine; they barely matter once they are much stiffer than the grains | grains' values in our decks; worth fixing in the next round |
| Restitution | 0.2–0.5. Dense, slow auger flow is insensitive to it. A drop test would settle it for a powder where it matters | 0.5 |
| Grain–wall sliding friction | **Measure** it: the tilting plate of #205 (test 3), on PLA | assumed 0.4 |
| Grain–grain sliding friction, rolling friction, cohesion | **Calibrate** them against the dosing fingerprint, with uncertainty, plus one held-out bulk test | [`BO_CALIBRATION.md`](BO_CALIBRATION.md) |

## Sources KONA gives for its fixed values

- Ai J., Chen J.F., Rotter J.M., Ooi J.Y., *Powder Technol.* 206 (2011) 269–282, doi:10.1016/j.powtec.2010.09.030 (EPSD2).
- Bierwisch C., Kraft T., Riedel H., Moseler M., *J. Mech. Phys. Solids* 57 (2009) 10–31, doi:10.1016/j.jmps.2008.10.006 (coarse-graining).
- Govender N., Pizette P., Wilke D.N., Abriak N.-E., "Validation of the GPU based Blaze-DEM framework for hopper discharge",
  Proc. 4th Int. Conf. on Particle-Based Methods (2015) (reduced stiffness).
- Iwashita K., Oda M., *Powder Technol.* 109 (2000) 192–205, doi:10.1016/S0032-5910(99)00236-3 (rolling resistance).
- Li Y., Xu Y., Thornton C., *Powder Technol.* 160 (2005) 219–228 (Rayleigh time step).
- MakeItFrom (2019a) EN 1.4404 stainless steel; (2019b) borosilicate glass; accessed 19 Jan 2019.
- Marigo M., Stitt E.H., *KONA* 32 (2015) 236–252, doi:10.14356/kona.2015016 (reduced stiffness, calibration).
- Roessler T., Katterfeld A., *Particuology* 45 (2019) 105–115, doi:10.1016/j.partic.2018.08.005 (friction ranges).
- Wilkinson S.K., Turnbull S.A., Yan Z., Stitt E.H., Marigo M., *Comput. Chem. Eng.* 97 (2017) 161–174, doi:10.1016/j.compchemeng.2016.11.034 (friction ranges; DEM of a Freeman rheometer).

All entries are as given in KONA's reference list.
