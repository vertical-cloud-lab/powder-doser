"""Analyse the stiffness-check twin runs (stiffness.py) and the angle-of-repose runs (aor_stiffness.py).

For each twin case it reports what Edison q15 asked a stiffness study to watch:
* delivery: mg per revolution after the first quarter revolution (#180's steady window) and over the whole
  0.75 revolution, plus the mass in each eighth of a revolution;
* a no-flow proxy: the share of 1/40-revolution windows (25 ms at 60 rpm) in which no grain left;
* the auger's torque about its axis and its axial force (fix mesh/surface/stress), averaged over the window;
* grain-grain overlaps from the particle dumps (mean, 99th percentile and maximum, as a share of the pair's
  mean diameter) at the end of settling and during rotation;
* packing: the solid fraction of the bed on the low side of the tilted tube (x < -6.5 mm, from 4 mm below the
  top of the funnel to 1 mm below the top flight), which stays full: random points in the twin's free space
  that fall inside a grain;
* leakage: grains inside the solid core (only reachable through the mesh), grains outside the tube (mostly
  spill over the open top of the meshed section, as #180 notes), and mass that got past the plug while settling.

usage: python analyse.py      # -> result.json, stiffness_check.png
"""
from __future__ import annotations

import glob
import json
import math
import os
import re
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from geometry import AugerParams  # noqa: E402
from run_case import free_point_mask  # noqa: E402

SCRATCH = os.environ.get("SCRATCH", "/tmp/sims-scratch/dem-stiffness-check")
TWINS = ["twin_E2e5", "twin_E2e6", "twin_E2e7"]


def read_dump(path):
    with open(path) as f:
        lines = f.readlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("ITEM: ATOMS"))
    cols = lines[i].split()[2:]
    A = np.loadtxt(lines[i + 1:], ndmin=2)
    step = int(lines[1].split()[0])
    return step, {c: A[:, j] for j, c in enumerate(cols)}


def dumps(wd):
    fs = glob.glob(os.path.join(wd, "dump", "p.*.txt"))
    return sorted(fs, key=lambda p: int(re.findall(r"p\.(\d+)\.txt", p)[0]))


def overlaps(d):
    x = np.column_stack([d["x"], d["y"], d["z"]])
    r = d["radius"]
    tree = cKDTree(x)
    pairs = tree.query_pairs(2 * r.max(), output_type="ndarray")
    if len(pairs) == 0:
        return {}
    i, j = pairs[:, 0], pairs[:, 1]
    dist = np.linalg.norm(x[i] - x[j], axis=1)
    delta = r[i] + r[j] - dist
    c = delta > 0
    rel = delta[c] / (r[i][c] + r[j][c])          # overlap / mean diameter of the pair
    n = len(r)
    return {"n_grains": int(n), "contacts": int(c.sum()), "coordination": round(2 * c.sum() / n, 3),
            "overlap_mean_pct": round(100 * float(rel.mean()), 4),
            "overlap_p99_pct": round(100 * float(np.percentile(rel, 99)), 4),
            "overlap_max_pct": round(100 * float(rel.max()), 4)}


def packing(d, P, z0, z1, x_max=-6.5, n=200_000, seed=1):
    """Solid fraction of the bed on the low side of the tilted tube (x < x_max mm, z0 < z < z1 mm), which stays
    full: random points in the free space (the twin's own geometry test) that fall inside a grain."""
    rng = np.random.default_rng(seed)
    R = P.bore_r
    pts = np.column_stack([rng.uniform(-R, x_max, n), rng.uniform(-R, R, n), rng.uniform(z0, z1, n)])
    pts = pts[free_point_mask(P, pts, 0.0, margin=1.0)]
    c = np.column_stack([d["x"], d["y"], d["z"]]) * 1e3
    r = d["radius"] * 1e3
    dist, idx = cKDTree(c).query(pts, k=8, distance_upper_bound=2 * r.max())
    inside = np.zeros(len(pts), bool)
    for k in range(idx.shape[1]):
        ok = idx[:, k] < len(r)
        inside[ok] |= dist[ok, k] < r[idx[ok, k]]
    return {"z_range_mm": [z0, z1], "points": int(len(pts)), "solid_fraction": round(float(inside.mean()), 4)}


def leakage(d, P):
    """Grains inside the solid core above the funnel (they can only get there through the mesh), and grains
    outside the tube (most spilled over the open top of the meshed section, as #180 notes)."""
    x, y, z = d["x"] * 1e3, d["y"] * 1e3, d["z"] * 1e3
    rr = np.hypot(x, y)
    in_core = (rr < P.shaft_r - 0.3) & (z > P.funnel_h + 0.5) & (z < P.z_top)
    outside = (rr > P.bore_r + 0.5) & (z > 1.0)
    return int(in_core.sum()), int(outside.sum())


def twin(case):
    wd = os.path.join(SCRATCH, case)
    meta = json.load(open(os.path.join(wd, "case.json")))
    cfg = meta["cfg"]
    P = AugerParams(**cfg["geometry"])
    A = np.loadtxt(os.path.join(wd, "outflow.txt"), ndmin=2)
    t, m, n, fz, tz = A[:, 0], A[:, 1] * 1e6, A[:, 2], A[:, 4], A[:, 5]
    T, t0 = meta["period_s"], meta["settle_s"]
    revs_done = (t[-1] - t0) / T
    res = {"case": case, "youngs_Pa": cfg["youngs"], "dt_s": meta["dt"], "steps": int(round(t[-1] / meta["dt"])),
           "wall_s": meta.get("wall_s"), "np": cfg["np"], "revs_simulated": round(revs_done, 3)}
    res["mg_past_plug_while_settling"] = round(float(np.interp(t0, t, m)), 3)
    m_open = np.interp(t0, t, m)
    k_max = int(math.floor(revs_done * 8 + 1e-6))
    edges = t0 + T * np.arange(k_max + 1) / 8
    res["sector_mg"] = [round(float(s), 2) for s in np.diff(np.interp(edges, t, m))]
    res["mg_total_after_open"] = round(float(m[-1] - m_open), 2)
    res["grains_total_after_open"] = int(n[-1] - np.interp(t0, t, n))
    res["mg_per_rev_whole"] = round(res["mg_total_after_open"] / revs_done, 1)
    a = t0 + 0.25 * T
    if revs_done > 0.3:
        res["mg_per_rev_after_quarter"] = round(float(m[-1] - np.interp(a, t, m)) / (revs_done - 0.25), 1)
        # no-flow proxy: 1/40-revolution windows after the first quarter with no grain out
        w = T / 40
        e = np.arange(a, t[-1] + 1e-12, w)
        cnt = np.diff(np.interp(e, t, n))
        res["no_flow_share_of_1_40_rev_windows"] = round(float(np.mean(cnt < 0.5)), 3)
        win = t >= a
        res["torque_mean_Nm"] = float(np.mean(tz[win]))
        res["torque_std_Nm"] = float(np.std(tz[win]))
        res["axial_force_mean_N"] = float(np.mean(fz[win]))
    # settled bed (end of settling) and the bed during rotation, from dumps
    fs = dumps(wd)
    if fs:
        steps = np.array([int(re.findall(r"p\.(\d+)\.txt", f)[0]) for f in fs])
        times = steps * meta["dt"]
        z0, z1 = P.funnel_h - 4.0, P.flight_top - 1.0
        k_set = int(np.argmin(np.abs(times - t0)))
        _, d = read_dump(fs[k_set])
        core, outside = leakage(d, P)
        res["settled"] = {"t_s": round(float(times[k_set]), 4), **overlaps(d), "packing_bed": packing(d, P, z0, z1),
                          "grains_inside_core": core, "grains_outside_tube": outside}
        later = [k for k in range(len(fs)) if times[k] > t0 + 0.25 * T]
        if later:
            rows = []
            for k in later:
                _, d = read_dump(fs[k])
                o = overlaps(d)
                rows.append((times[k], o["overlap_mean_pct"], o["overlap_p99_pct"], o["overlap_max_pct"],
                             o["coordination"], packing(d, P, z0, z1)["solid_fraction"], leakage(d, P)[0]))
            R = np.array(rows)
            res["rotating"] = {"t_s": [round(float(v), 3) for v in R[:, 0]],
                               "overlap_mean_pct": round(float(R[:, 1].mean()), 4),
                               "overlap_p99_pct": round(float(R[:, 2].mean()), 4),
                               "overlap_max_pct": round(float(R[:, 3].max()), 4),
                               "coordination": round(float(R[:, 4].mean()), 3),
                               "solid_fraction_bed": round(float(R[:, 5].mean()), 4),
                               "grains_inside_core_max": int(R[:, 6].max())}
    return res


def main():
    out = {"twin": [], "aor": None}
    for c in TWINS:
        wd = os.path.join(SCRATCH, c)
        if os.path.exists(os.path.join(wd, "outflow.txt")) and os.path.exists(os.path.join(wd, "case.json")):
            try:
                out["twin"].append(twin(c))
            except Exception as e:  # noqa: BLE001
                out["twin"].append({"case": c, "error": repr(e)})
    p = os.path.join(HERE, "aor_stiffness.json")
    if os.path.exists(p):
        out["aor"] = json.load(open(p))
    with open(os.path.join(HERE, "result.json"), "w") as f:
        json.dump(out, f, indent=1)
    for r in out["twin"]:
        print(json.dumps({k: r.get(k) for k in ("case", "revs_simulated", "mg_per_rev_after_quarter", "mg_per_rev_whole",
                                                "torque_mean_Nm", "no_flow_share_of_1_40_rev_windows")}))
        if "settled" in r:
            s = r["settled"]
            print("   settled:", {k: s.get(k) for k in ("overlap_mean_pct", "overlap_p99_pct", "overlap_max_pct", "coordination")},
                  s["packing_bed"]["solid_fraction"], s["grains_inside_core"], s["grains_outside_tube"])


if __name__ == "__main__":
    main()
