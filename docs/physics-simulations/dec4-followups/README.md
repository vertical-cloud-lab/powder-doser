# Follow-ups from the Dec 4 meeting

Sterling's Dec 4 meeting read this PR and the KONA paper (El Kassem et al. 2021, KONA Powder and Particle Journal
38). The redacted transcript of that part is [`transcript.md`](transcript.md); it is committed unchanged, redacted on
purpose. Six follow-ups were asked for on #196. Each has its own file, and the questions that need a decision are
collected at the end.

| # | Follow-up | File | In short |
|---|---|---|---|
| 1 | KONA's DEM parameters next to ours | [`KONA_PARAMETERS.md`](KONA_PARAMETERS.md) | KONA fixed stiffness, restitution, density and size, and varied speed plus three frictions. The differences that matter are KONA's grains 130× stiffer than ours (26 MPa against 0.2 MPa), its 6× coarse-graining, and its friction set changing with speed |
| 2 | The stiffness check | [`../runs/dem-stiffness-check`](../runs/dem-stiffness-check) (run 35) | At E = 2e5 Pa the overlaps break the 0.3 % rule and the bed packs 3 % denser. Auger torque and axial force (within 1.5 %), the dry heap (+1.8° over 100×) and delivery do not change measurably; delivery stays within its run-to-run scatter (82–157 mg/rev between two packings). Cohesion must be carried as a Bond number (k ∝ E^(2/3)): with k fixed it vanishes at 100×. For calibration, use 2e6 Pa and runs of at least 2 revolutions |
| 3 | A Bayesian-optimization calibration instead of a 20-run DOE | [`BO_CALIBRATION.md`](BO_CALIBRATION.md), benchmark [`bo_vs_doe.py`](bo_vs_doe.py) | Salt first, at real size on CPU. Calibrate μs, μr and Bo against mg/rev at three tilts and speeds, afterflow, no-flow share and mass per tap. About 30–75 DEM runs (10–15 parameter sets), or 120–450 core-hours at 2e6 Pa. On a stand-in model, sequential BO matched the fingerprint 3.5× better than a KONA-style 20-run design with the same budget |
| 4 | Real particle size (45 µm) and a measured size distribution | [`PARTICLE_SIZE.md`](PARTICLE_SIZE.md) | About 25 M grains (42 M with the distribution) in the twin's section: out of reach on CPU, and days per revolution on a GPU. Coarse-graining by 2–4× with the Bond number kept is the practical route on a GPU. The size distribution should be measured; the doser can't infer it |
| 5 | Surface oxidation as an experiment | [`OXIDATION_PLAN.md`](OXIDATION_PLAN.md) | Commercial AlSi10Mg is already passivated, so dosing it inert, then in air, then inert again mostly tests moisture. Never-exposed Al 4047 from the lab's atomizer is the real test. The plan uses 4 printed copies of one auger with pairing within auger, a sham arm, dry and humid air arms, and LECO and XPS as ground truth |
| 6 | Journals | [`JOURNALS.md`](JOURNALS.md) | KONA, Powder Technology (15 of KONA 2021's references), Advanced Powder Technology, Particuology, Computational Particle Mechanics, Granular Matter. On the AM side: Progress in Additive Manufacturing and JMMP. On the SDL side: Digital Discovery |

Sources added for these follow-ups:

- **Edison q16** ([surface oxidation and flowability of Al-alloy powders](../edison/q16_surface_oxidation_flow.answer.md))
- **Edison q17** ([fine-powder DEM, coarse-graining and size distributions](../edison/q17_fine_powder_dem_psd.answer.md))
- **Earlier queries:** q15 (stiffness and the screw-mechanics neighbours of KONA) and the citation network (`../citation-network/`)

## Questions for Sterling

Grouped by what they hold up.

**Simulation and calibration**

1. **A GPU** (lab, BYU cluster or cloud), or a budget for one? Fine powders at any useful size depend on it
   ([`PARTICLE_SIZE.md`](PARTICLE_SIZE.md)).
2. **CPU time for the salt calibration:** about 120–450 core-hours at 2e6 Pa. Is there a 16–32-core machine (4–14 h),
   rather than 17–60 three-hour Actions jobs?
3. **Stiffness:** run 35 suggests calibration runs use E = 2e6 Pa (3.2× the steps) rather than 2e5 Pa. Is that
   cost acceptable, or should 2e5 Pa stay for screening, with 2e6 Pa only for the final calibration?
4. **The tap's motion:** an accelerometer on the housing, so mass per tap can be a calibration target?
5. **Grain–wall friction:** measure it on a printed coupon, or calibrate it as a fourth parameter?
6. **The second powder after salt:** sieved salt fractions, barium chloride, or calcium lactate?
7. **Size distributions:** vendor certificates for the AlSi10Mg and Al 4047 lots, and access to laser diffraction?
8. **Imaging the falling stream** under the exit to size grains in line: worth trying, or out of scope?

**Oxidation experiment** ([`OXIDATION_PLAN.md`](OXIDATION_PLAN.md))

9. Can the atomizer deliver Al 4047 that has never seen air, moved under argon into a glove box?
10. Which glove box, and does it log O₂ and H₂O?
11. Is inert gas fusion (LECO) and XPS available at BYU, or should samples go out?
12. Exposure arms: lab air only, or also dry and humid air?
13. Has the doser's habit of "pulling itself apart" in the glove box (July) been fixed?
14. Who signs off on exposing never-passivated aluminium powder to air?

**Publishing** ([`JOURNALS.md`](JOURNALS.md))

15. Which audience is the first paper for: powder technology, additive manufacturing, or self-driving labs?
