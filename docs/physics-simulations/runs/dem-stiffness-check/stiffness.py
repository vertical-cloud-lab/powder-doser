"""Stiffness check of the PR #180 auger twin: does the softened Young's modulus change what the twin predicts?

The twin (and every LIGGGHTS run in this survey) uses E = 2e5 Pa for salt grains of 0.36-0.49 mm, about
2e5 times softer than NaCl. Edison q15 (secondary sources on Lommen et al. 2014 and Katterfeld et al. 2019)
puts the range where bulk flow stops depending on stiffness at E or G of 1e7-1e8 Pa and above, with
overlaps under about 0.3 %. This driver reruns the #180 validation case at three stiffnesses, everything
else identical:

    twin_E2e5   E = 2e5 Pa  (the twin as used so far)
    twin_E2e6   E = 2e6 Pa  (10x)
    twin_E2e7   E = 2e7 Pa  (100x, inside the range the speed-up studies call safe for E)
    twin_E2e5_s2, twin_E2e6_s2   the same at 2e5 and 2e6 Pa from a second random initial packing (seed)

Case: rig_t27p5_r60 of PR #180 (27.5 deg tilt, 60 rpm, about 29 k salt-sized grains, CAD cone exit with the
core tip inside the 3 mm hole), 0.12 s settle with the exit plugged, then 0.75 revolution. Dry contacts
(mu_pp 0.5, mu_pw 0.4, EPSD2 mu_roll 0.3, e 0.5). The time step is 0.3 of the Rayleigh time of the smallest
grain at each stiffness, so the cost grows as sqrt(E).

Logged: outflow mass, the auger's axial force and torque about its axis (fix mesh/surface/stress), and
particle dumps every 0.06 s for overlaps and packing (analyse.py).

usage:
    python stiffness.py list
    python stiffness.py run CASE [CASE ...]     # serially; start several processes to run cases in parallel
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.environ.get("SCRATCH", "/tmp/sims-scratch/dem-stiffness-check")
PY = sys.executable

GEOMETRY = {  # identical to rig_t27p5_r60 in PR #180 (and ../dem-liggghts-auger-short, ../heldout-powders)
    "bore_r": 10.45, "core_r": 3.98, "shaft_r": 3.98, "pitch": 10.4, "flight_t": 0.5, "n_turns": 1.5,
    "funnel_h": 12.0, "exit_r": 1.5, "funnel_top_r": 10.45, "tip_r": 0.43, "flight_into_funnel": True,
    "throat_h": 0.0, "feed_h": 5.0,
}
BASE = {
    "geometry": GEOMETRY, "d_mean_mm": 0.425, "d_spread": 0.15, "density": 2165.0, "youngs": 2.0e5,
    "poisson": 0.3, "restitution": 0.5, "mu_pp": 0.5, "mu_pw": 0.4, "mu_roll": 0.3, "ced": 0.0,
    "incline_deg": 27.5, "rpm": 60, "revs": 0.75, "settle_s": 0.12, "stop_s": 0.0, "log_every_s": 0.0025,
    "dump_every_s": 0.06, "dump_start_s": 0.0, "np": 1, "fill_frac": 1.0, "fill_x_max_mm": -4.0,
    "feed": True, "seed": 12345, "mesh_format": "stl",
}
DT_FACTOR = 0.3   # of the Rayleigh time of the smallest grain (#180 used 0.2; ../heldout-powders 0.3)
CASES = {
    "twin_E2e5": {"youngs": 2.0e5},
    "twin_E2e6": {"youngs": 2.0e6},
    "twin_E2e7": {"youngs": 2.0e7, "np": 2},
    # a second initial packing at two stiffnesses, to measure the run-to-run spread of delivery
    "twin_E2e5_s2": {"youngs": 2.0e5, "seed": 54321},
    "twin_E2e6_s2": {"youngs": 2.0e6, "seed": 54321},
}


def rayleigh_dt(d, rho, E, nu):
    G = E / (2 * (1 + nu))
    return math.pi * (d / 2) * math.sqrt(rho / G) / (0.1631 * nu + 0.8766)


def config(case):
    cfg = {**BASE, **CASES[case], "name": case}
    dmin = cfg["d_mean_mm"] * (1 - cfg["d_spread"]) * 1e-3
    cfg["dt"] = DT_FACTOR * rayleigh_dt(dmin, cfg["density"], cfg["youngs"], cfg["poisson"])
    return cfg


def run(case):
    wd = os.path.join(SCRATCH, case)
    os.makedirs(wd, exist_ok=True)
    cfg = config(case)
    path = os.path.join(wd, "config.json")
    with open(path, "w") as f:
        json.dump(cfg, f, indent=1)
    env = dict(os.environ, OMP_NUM_THREADS="1")
    p = subprocess.run([PY, os.path.join(HERE, "run_case.py"), path, "--workdir", wd], env=env,
                       capture_output=True, text=True)
    with open(os.path.join(wd, "driver.log"), "w") as f:
        f.write(p.stdout + "\n" + p.stderr)
    return p.returncode


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for c in CASES:
            cfg = config(c)
            print(c, f"E={cfg['youngs']:.0e} dt={cfg['dt']:.3e} np={cfg['np']}")
    elif cmd == "run":
        rc = 0
        for c in sys.argv[2:]:
            rc |= run(c)
        sys.exit(rc)


if __name__ == "__main__":
    main()
