# Running the DEM at our particle size (45 µm) with a measured size distribution

Follow-up 4 from the Dec 4 meeting ([transcript](transcript.md)): what it would take to simulate the powder at its real size
with a measured size distribution instead of one size (PR 180's particle scaling), and whether the size
distribution could be inferred from doser data.

**Short answer.**

- **At real size, it can't be done on any machine we have.** The twin's section (the funnel and the lowest
  1.5 flight turns) holds about 25 million 45 µm grains, or about 40 million with a 20–63 µm distribution. One
  revolution would take months on this runner and roughly two weeks on one GPU.
- **Coarse-graining makes it possible, but only on a GPU.** Parcels 2–4 times the grain size, with cohesion
  rescaled to keep the Bond number, bring it within reach of a GPU. The narrow exit limits how far this can go: 4×
  parcels leave only 6 across the 1.07 mm annulus.
- **The size distribution should be measured, not inferred.** Laser diffraction or the vendor's certificate gives it
  in minutes. Neither our data (run 33) nor the literature (Edison q17) supports getting a size distribution from
  feeder data, and for a 45 µm powder the doser barely feels the grain size except through cohesion.

## Where the numbers come from

- [PR 180](https://github.com/vertical-cloud-lab/powder-doser/pull/180)'s particle-scaling section, timed on this
  runner (4 vCPUs on 2 physical cores, no GPU):
  - LIGGGHTS manages 0.7–0.9 million particle-steps per second on one core, and 3.7 million on 4 ranks when the
    runner is idle.
  - A 42 µm AlSi10Mg grain weighs 0.10 µg.
  - The rig auger's funnel holds about 18 million such grains, and the whole auger about a billion.
- The twin as run in run 35 ([`../runs/dem-stiffness-check`](../runs/dem-stiffness-check)): about 29,000 salt grains
  (0.36, 0.43 and 0.49 mm) at E = 2e5 Pa. That is 0.7–1.1 million particle-steps per second on one busy core, or
  19 min per 0.87 s simulated.
- Edison [q17](../edison/q17_fine_powder_dem_psd.answer.md) (LITERATURE_HIGH, 5 Dec): the coarse-graining rules and
  their tested limits, the GPU throughput, and whether a size distribution can be inferred from flow.

## What one revolution costs

Grain count in the twin's section, the time step at 0.3 of the Rayleigh time of the smallest grain (the twin's
rule), and particle-steps for one revolution at 30 rpm (the speed the batteries use; the twin runs at 60 rpm,
which halves these). AlSi10Mg, 2670 kg/m³. For a 20–63 µm cut, the size distribution assumes a lognormal by
volume (geometric SD 1.35, about 1.5 times as many grains as one size at d50; 2.1 times with a fines tail). It is
represented by 5 classes, the smallest 20 µm.

| Case | Grains or parcels | Δt at E = 2e5 Pa | Particle-steps per rev | This runner, 4 ranks (3.7 M/s) | One GPU (40 M/s) |
|---|---|---|---|---|---|
| Salt twin today (3 sizes, 60 rpm) | 29 k | 31 µs | 9 × 10⁸ | 22 min on one busy core (measured) | n/a |
| 45 µm, one size | 24 M | 4.3 µs | 1.1 × 10¹³ | 36 days | 3.3 days |
| 20–63 µm, 5 classes | 42 M | 1.9 µs | 4.4 × 10¹³ | 4.5 months | 13 days |
| Coarse-grained 2×, 5 classes | 5.2 M | 3.8 µs | 2.7 × 10¹² | 8.6 days | 19 h |
| Coarse-grained 4×, 5 classes | 0.65 M | 7.6 µs | 1.7 × 10¹¹ | 13 h | 1.2 h |

- **The GPU figure** is q17's: Chrono::GPU managed about 40 M particle-steps per second on an RTX 2060 (Reger
  et al. 2023). Newer GPUs and DEM-Engine may be several times faster. That changes the hours, not the conclusion.
- **Stiffness multiplies all of this.** A tenfold stiffer grain needs a step about 3.2 times shorter (Δt ∝ E^-1/2).
  Run 35 recommends E = 2e6 Pa for calibrating salt (mean overlap 0.1 %). For a cohesive 45 µm powder, the overlap at the
  pull-off force is about (Bo·ρgd·π/6 / E*)^(2/3). At Bo = 50 that is about 0.4 % of the diameter at E = 2e5 Pa and
  0.1 % at 2e6 Pa, so the stiffer grain probably meets the 0.3 % rule of q15. Bo around 50 is what Roy et al.
  calibrated for Ti-6Al-4V (q10).

## The options

### 1. Coarse-graining with the Bond number kept (the practical route, on a GPU)

Replace groups of grains with parcels λ times larger, and rescale the contact law so the bulk behaves the same. Two
rules compete (q17's table; Bierwisch et al. 2009; Nasato et al. 2015; Hu, Chan and Washino 2022; Washino et al.
2025):

- **Stress similarity:** cohesive force ∝ λ². This keeps the bulk tensile strength, but the Bond number falls as 1/λ.
- **Bond-number similarity:** cohesive force ∝ λ³. For JKR this is γ* = λ²γ (Washino's group, tested at λ = 2 and 4
  for loose cohesive packing). For our SJKR model, at a fixed E:
  - the pull-off force is (4/27)A³/B², with A = kπR and B = (4/3)E*√R*, so Bo ∝ k³/(E*²R);
  - keeping Bo therefore needs the cohesion energy density to scale as **k ∝ λ^(1/3)** (and as E^(2/3), as run 35
    shows).

For arching and the start and stop of flow at a narrow exit, Bo is the one that matters (q17).

**The limit is the exit.** The annulus is 1.07 mm wide:

| λ | Parcels across the gap | Empty-annulus band (1.4 d) as a share of the gap | Flow relative to λ = 1 (Beverloo, (D − 1.4d)^2.5) |
|---|---|---|---|
| 1 | 24 | 6 % | 1 |
| 2 | 12 | 12 % | 0.85 |
| 3 | 8 | 18 % | 0.72 |
| 4 | 6 | 24 % | 0.59 |

- Hu, Chan and Washino found coarse-grained mixer flows agreed at vessel-to-parcel ratios of 42 and 84, but not at
  21 or 10.5. q17 therefore recommends λ ≤ 2–3 for an exit like ours.
- The last column is only an orifice estimate: an auger is not an orifice. It shows the bias that coarse parcels
  would carry in delivery unless the exit is corrected for it.
- Note that real salt has only 2.5 grains across this gap and still flows, so few grains across is not the problem
  in itself. The problem is that parcels make the exit look narrower than it is.

**What it would take:**

- A GPU. PR 180 found that neither DEM-Engine nor Chrono::GPU runs without one.
- Moving the twin to DEM-Engine. It handles several particle templates, so a size distribution, and user-written
  contact laws, so cohesion. Chrono::GPU handles one size only (q17, citing Fang et al. 2021).
- One validation: λ = 2 against λ = 1 on a cut-down exit (q17's step 7).

Budget at λ = 2: about 20 GPU-hours per revolution. At λ = 4: 1–4 GPU-hours, depending on stiffness.

LIGGGHTS-PUBLIC 3.8 has no coarse-graining fix (the installed library has none), but the manual version is just
larger grains with E unchanged and k rescaled. Its restitution-based damping already scales.

### 2. Fine grains only where they matter (multi-level coarse-graining)

- Real-size or 2× grains in the exit and the last half-turn; 4–8× parcels in the funnel above.
- Queteschiner et al. (2017, 2018) coupled five levels (λ = 1 to 16) and turned 6 billion grains into 47 million
  parcels, a speed-up above 100×. That is what this geometry wants.
- None of the codes we have does it. It would be our own development, with its own validation.

### 3. Simulate only the dose

- PR 180's suggestion: a 1–10 mg dose is only 10⁴–10⁵ grains of AlSi10Mg.
- The catch is the boundary. The flow is set by the 1.4 mL of powder in the funnel around the core tip (about
  18 M grains), so a dose-only domain needs a stress or inflow condition at its top that we would have to take from
  another model or from measurement.
- Useful for afterflow and tap release, which happen in the last millimetres. Not for mass per revolution.

### 4. Keep one size and fold the distribution into the parameters

- What the twin does now (three sizes, ±15 %). Cheap, but then μs, μr and Bo are effective values for this powder,
  not material properties, and they won't carry over to another lot with a different size distribution.
- This is how KONA worked: one size, 6× its D[4,3].

## Representing a measured size distribution

- **Classes:** q17 found no rule. AM spreading studies use 5–10 classes across 20–63 µm, and q17 recommends 3–5. In
  LIGGGHTS this is one `particletemplate/sphere` per class plus a `particledistribution/discrete` with the measured
  volume (mass) fractions. DEM-Engine takes the same as templates.
- **The fines tail sets both the cost and the cohesion:**
  - the smallest class sets the time step (Δt ∝ d_min);
  - the fines dominate the grain count (number ∝ d⁻³);
  - the fines raise the bulk cohesion out of proportion to their volume (q17: grains under 20 µm have Bo well above 1).
  - Two choices:
    - cut the distribution at about 20 µm and let the calibrated Bo absorb the fines, which is cheap but makes Bo
      lot-specific;
    - or keep a fines class if the measurement shows more than a few per cent by volume under 20 µm.
- **Measure it once per lot:**
  - laser diffraction (ASTM B822), or the vendor's certificate (d10, d50, d90);
  - an SEM image for shape and satellites, which matter for rolling friction.

## Can the doser infer the size distribution?

**Not for fine powders, and not usefully for coarse ones.** The reasons:

1. **Our data.** Run 33 ([`../runs/ml-property-dose`](../runs/ml-property-dose)) trained every model we could on 12
   powders, holding each powder out. No model predicted d50 from the fingerprint (Q² ≤ 0.21). Cohesion dominates
   flow at this exit and swamps the size signal.
2. **Size enters a fine powder's flow mainly through cohesion.**
   - The Bond number of a van der Waals contact goes as γ/(ρgd²), so the fingerprint can at best pin Bo.
   - It cannot split Bo into size and surface energy, and surface energy is exactly what oxide, moisture and
     roughness change (the oxidation plan's point).
   - The geometric size effect is small at 45 µm: the empty-annulus band is 6 % of the gap. A ±10 µm change in d50
     moves delivery by about ±3 % (Beverloo), under the 5–10 % that one session repeats to.
3. **Single grains are invisible.**
   - One 45 µm grain is 0.1 µg, about 100 times below a 0.01 mg balance division.
   - The spread of small increments comes from avalanches and taps, not from counting grains.
   - For salt (87 µg a grain, 11 grains per mg) the counting noise is visible. Even there, avalanches cluster the
     grains, so the variance gives a cluster size, not a grain size.
4. **The literature (q17) found no study that recovered a size distribution from feeder or hopper flow.**
   - At most, a Beverloo fit over several orifice sizes gives one effective mean diameter, through the kd term.
   - For coarse powders, our doser with a series of exit sizes could do that.
   - A sieve does it better.

**What could be added instead (a question below):**

- Image the falling stream under the exit with a backlit camera, as dynamic image analysers do in free fall (KONA
  used a Camsizer XT).
- Below the exit the stream is dilute, so grains can be sized one by one.
- For 20–63 µm grains this needs about 4 µm per pixel or better and a short depth of field, so a macro lens or a
  microscope objective rather than the rig's camera.

The fingerprint's job stays what run 33 and q17 both point to: calibrate the parameters that can't be measured
directly (friction, rolling friction and the Bond number), with the size distribution measured and fixed.

## Suggested order

1. Measure the size distribution of each powder we will calibrate (laser diffraction or certificate; SEM).
2. Finish the salt calibration at real size on CPU ([`BO_CALIBRATION.md`](BO_CALIBRATION.md)); salt needs no
   coarse-graining.
3. For AlSi10Mg: arrange a GPU, port the twin to DEM-Engine, and check λ = 2 against λ = 1 on a cut-down exit.
   Then calibrate at λ = 2–3 with Bo-preserving cohesion.
4. Only if 3 shows that the exit matters more than the funnel: multi-level coarse-graining.

## Questions for Sterling

1. **A GPU:** is there one we can use (lab, BYU's cluster, or cloud), or a budget for one? Everything in option 1
   depends on it.
2. **Size distributions:** do we have the vendor certificates for the AlSi10Mg and the Al 4047 lots, and access to
   laser diffraction?
3. **Imaging the falling stream:** worth trying as a doser add-on, or out of scope?
