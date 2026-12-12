"""Cohesion and stiffness: the angle-of-repose deck of ../dem-liggghts-aor at three Young's moduli.

SJKR cohesion adds an attractive force k*A, where A is the contact area. A softer grain makes a bigger contact
area, so the same cohesion energy density k means more cohesion at low stiffness. For two equal spheres the
pull-off force is (4/27) A^3/B^2 with A = k*pi*R and B = (4/3) E* sqrt(R*) (../dem-liggghts-aor/ligcommon.py), so
the pull-off Bond number goes as k^3 / E*^2. Raising E by 100x at fixed k divides Bo by 10^4; keeping Bo
needs k scaled by (E/E0)^(2/3).

Cases (4000 salt-sized grains poured onto a 12 mm base, exactly as in ../dem-liggghts-aor):

    aor_E2e5_dry, aor_E2e5_k6000                       the deck as run there (Bo about 5 at k = 6000 J/m3)
    aor_E2e6_dry, aor_E2e6_k6000, aor_E2e6_kBo5        10x stiffer: k fixed, and k scaled to keep Bo
    aor_E2e7_dry, aor_E2e7_k6000, aor_E2e7_kBo5        100x stiffer
    aor_E2e5_k6000_s2, aor_E2e6_kBo5_s2, aor_E2e7_kBo5_s2   the Bo-about-5 cases poured again with another seed

The time step is 0.2 of the Rayleigh time at each E (the deck's own rule), so the cost grows as sqrt(E).

usage:
    python aor_stiffness.py list
    python aor_stiffness.py run CASE [CASE ...]
    python aor_stiffness.py summarize               # -> aor_stiffness.json
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AOR_DIR = os.path.normpath(os.path.join(HERE, "..", "dem-liggghts-aor"))
sys.path.insert(0, AOR_DIR)
import ligcommon as L  # noqa: E402  (../dem-liggghts-aor/ligcommon.py)
import run as AOR  # noqa: E402  (../dem-liggghts-aor/run.py)

SCRATCH = os.environ.get("SCRATCH_AOR", "/tmp/sims-scratch/dem-stiffness-check/aor")
E0, K0 = 2.0e5, 6000.0


def k_same_bo(E):
    return K0 * (E / E0) ** (2.0 / 3.0)


CASES = {}
for E, tag in ((2.0e5, "E2e5"), (2.0e6, "E2e6"), (2.0e7, "E2e7")):
    CASES[f"aor_{tag}_dry"] = (E, 0.0)
    CASES[f"aor_{tag}_k6000"] = (E, K0)
    if E != E0:
        CASES[f"aor_{tag}_kBo5"] = (E, round(k_same_bo(E), 1))
# a second pour (another insertion seed) of the cases at Bo about 5, to see how much one pour scatters
for c in ("aor_E2e5_k6000", "aor_E2e6_kBo5", "aor_E2e7_kBo5"):
    CASES[c + "_s2"] = CASES[c]
SEED2 = 86028121          # a prime above 10000, and not one of the deck's particle-template seeds


def configure(E, k):
    L.SALT["youngs"] = E
    L.CED_COHESIVE = k
    # ligcommon.rayleigh_dt binds E as a default argument at import time, so rebind the deck's dt rule
    L.default_dt = lambda scale=1.0: 0.2 * L.rayleigh_dt(L.SALT["diam_mm"][0] * 1e-3 * scale, E=L.SALT["youngs"])


def run(case):
    E, k = CASES[case]
    configure(E, k)
    wd = os.path.join(SCRATCH, case)
    os.makedirs(wd, exist_ok=True)
    dt = AOR.build("coh" if k > 0 else "dry", wd)
    if case.endswith("_s2"):
        f = os.path.join(wd, "in.aor")
        deck = open(f).read()
        assert "seed 86028157" in deck
        open(f, "w").write(deck.replace("seed 86028157", f"seed {SEED2}"))
    res = {"case": case, "youngs": E, "ced": k, "dt": dt}
    rc, wall, tail = L.run_liggghts(wd, "in.aor")
    res.update(rc=rc, wall_s=wall)
    if rc == 0:
        files = L.dump_series(os.path.join(wd, "dump", "p.*.txt"))
        _, d = L.read_dump(files[-1])
        res.update(AOR.heap_profile(d))
        res["n_poured"] = AOR.N_POUR
    else:
        res["error_tail"] = tail[-2000:]
    bo = [L.bond_number_sjkr(k, dd * 1e-3, E=E)[0] for dd in L.SALT["diam_mm"]] if k > 0 else [0, 0, 0]
    res["bond_number_by_size"] = [round(b, 6) for b in bo]
    L.write_json(os.path.join(wd, "run.json"), res)
    print({kk: res.get(kk) for kk in ("case", "rc", "wall_s", "angle_fit_deg", "angle_fit_sector_std_deg", "angle_iso_deg")},
          flush=True)
    return rc


def summarize():
    out = []
    for c in CASES:
        p = os.path.join(SCRATCH, c, "run.json")
        if os.path.exists(p):
            r = json.load(open(p))
            out.append({k: r.get(k) for k in ("case", "youngs", "ced", "dt", "wall_s", "rc", "angle_fit_deg",
                                              "angle_fit_sector_std_deg", "angle_iso_deg", "apex_height_mm",
                                              "n_on_base", "bond_number_by_size")})
    with open(os.path.join(HERE, "aor_stiffness.json"), "w") as f:
        json.dump(out, f, indent=1)
    for r in out:
        print(r)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for c, (E, k) in CASES.items():
            configure(E, k)
            print(c, f"E={E:.0e} k={k:.0f} dt={L.default_dt():.3e}")
    elif cmd == "run":
        rc = 0
        for c in sys.argv[2:]:
            rc |= run(c)
        sys.exit(rc)
    elif cmd == "summarize":
        summarize()
