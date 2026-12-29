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
TWINS = ["twin_E2e5", "twin_E2e6", "twin_E2e7", "twin_E2e5_s2", "twin_E2e6_s2"]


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


E_COLOR = {2.0e5: "#257de0", 2.0e6: "#f47230", 2.0e7: "#00b894"}   # fixed categorical order (validated palette)
INK, INK2, GRID = "#2b2b2b", "#6b6b6b", "#e6e6e6"


def figure(out):
    """stiffness_check.png: (a) delivered mass after the plug opens, (b) grain overlaps, (c) heap angles."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.0))
    # (a) cumulative mass out vs revolutions after opening
    ax = axes[0]
    for r in out["twin"]:
        if "error" in r:
            continue
        wd = os.path.join(SCRATCH, r["case"])
        meta = json.load(open(os.path.join(wd, "case.json")))
        A = np.loadtxt(os.path.join(wd, "outflow.txt"), ndmin=2)
        t, m = A[:, 0], A[:, 1] * 1e6
        t0, T = meta["settle_s"], meta["period_s"]
        k = t >= t0
        rev = (t[k] - t0) / T
        E = r["youngs_Pa"]
        second = r["case"].endswith("_s2")
        ax.plot(rev, m[k] - np.interp(t0, t, m), color=E_COLOR[E], lw=2, ls="--" if second else "-")
        ax.annotate(f"{E:.0e}".replace("e+0", "e") + (" (seed 2)" if second else ""), (rev[-1], m[k][-1] - np.interp(t0, t, m)),
                    xytext=(4, 0), textcoords="offset points", fontsize=7.5, color=INK, va="center")
    ax.set_xlabel("revolutions after the exit opens")
    ax.set_ylabel("mass delivered (mg)")
    ax.set_title("(a) delivery, 27.5° and 60 rpm, by Young's modulus (Pa)", fontsize=9, loc="left")
    ax.set_xlim(0, 1.0)
    ax.text(0.02, 0.97, "solid: first initial packing\ndashed: second (seed 2)", transform=ax.transAxes, fontsize=7.5,
            color=INK2, va="top")
    # (b) overlaps of the settled bed
    ax = axes[1]
    rows = [r for r in out["twin"] if "settled" in r and not r["case"].endswith("_s2")]
    Es = np.array([r["youngs_Pa"] for r in rows])
    for key, mk, lab in (("overlap_mean_pct", "o", "mean"), ("overlap_p99_pct", "s", "99th percentile"),
                         ("overlap_max_pct", "^", "maximum")):
        v = np.array([r["settled"][key] for r in rows])
        ax.plot(Es, v, color=INK2, lw=1, zorder=1)
        ax.scatter(Es, v, c=[E_COLOR[e] for e in Es], marker=mk, s=46, edgecolors="white", linewidths=1.5, zorder=2)
        ax.annotate(lab, (Es[-1], v[-1]), xytext=(6, 0), textcoords="offset points", fontsize=7.5, color=INK, va="center")
    ax.axhline(0.3, color=INK2, lw=1, ls=":")
    ax.annotate("0.3 % (q15)", (2.1e5, 0.3), xytext=(0, 3), textcoords="offset points", fontsize=7.5, color=INK2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(1.4e5, 6e7)
    ax.set_xlabel("Young's modulus E (Pa)")
    ax.set_ylabel("grain overlap, % of pair diameter")
    ax.set_title("(b) overlaps in the settled bed (twin)", fontsize=9, loc="left")
    # (c) heap angles
    ax = axes[2]
    aor = out.get("aor") or []
    by = {a["case"]: a for a in aor if a.get("angle_fit_deg") is not None}
    for tag, mk, ls, lab in (("dry", "o", ":", "dry"), ("k6000", "D", "--", "k fixed at 6000 J/m³"),
                             ("kBo", "o", "-", "k ∝ E^(2/3), Bo ≈ 5")):
        pts = []
        for E, et in ((2.0e5, "E2e5"), (2.0e6, "E2e6"), (2.0e7, "E2e7")):
            name = f"aor_{et}_{'k6000' if (tag == 'kBo' and et == 'E2e5') else ('kBo5' if tag == 'kBo' else tag)}"
            if name in by:
                vals = [by[name]["angle_fit_deg"]] + ([by[name + "_s2"]["angle_fit_deg"]] if name + "_s2" in by else [])
                pts.append((E, float(np.mean(vals)), vals))
        if not pts:
            continue
        P = np.array([(e, mv) for e, mv, _ in pts])
        ax.plot(P[:, 0], P[:, 1], color=INK2, lw=1, ls=ls, zorder=1)
        for e, mv, vals in pts:
            ax.scatter([e] * len(vals), vals, c=E_COLOR[e], marker=mk, s=40,
                       edgecolors="white", linewidths=1.5, zorder=2, alpha=0.95 if tag != "dry" else 0.8)
        dy = {"dry": -8, "k6000": 8, "kBo": 0}[tag]
        ax.annotate(lab, (P[-1, 0], P[-1, 1]), xytext=(6, dy), textcoords="offset points", fontsize=7.5, color=INK, va="center")
    ax.set_xscale("log")
    ax.set_xlim(1.4e5, 2.2e8)
    ax.set_xlabel("Young's modulus E (Pa)")
    ax.set_ylabel("heap angle, cone fit (°)")
    ax.set_title("(c) angle of repose (dots: pours; lines: means)", fontsize=9, loc="left")
    for ax in axes:
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(colors=INK2, labelsize=8)
    fig.suptitle("Run 35: does the softened stiffness (E = 2e5 Pa) change what the DEM predicts?", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "stiffness_check.png"), dpi=150)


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
    # summary fields in the survey's result.json format (collect_results.py)
    tw = [r for r in out["twin"] if "error" not in r]
    walls = [r.get("wall_s") or 0 for r in tw] + [a.get("wall_s") or 0 for a in (out["aor"] or [])]
    head = {"run": "dem-stiffness-check", "code": "LIGGGHTS-PUBLIC", "version": "3.8.0 (Debian package liggghts)",
            "status": "ran",
            "notes": "twin_E2e6_s2 was stopped at 0.70 of its 0.75 revolution by the runner's 30-minute limit on "
                     "background jobs; its delivery window is 1/4 to 0.70 revolution",
            "wall_s": round(float(sum(walls)), 1), "cores": "1-2 per case, 4 vCPUs shared"}
    kr = {"twin_mg_per_rev_after_quarter": {r["case"]: r.get("mg_per_rev_after_quarter") for r in tw},
          "settled_overlap_mean_pct": {r["case"]: r["settled"]["overlap_mean_pct"] for r in tw if "settled" in r},
          "settled_overlap_max_pct": {r["case"]: r["settled"]["overlap_max_pct"] for r in tw if "settled" in r},
          "aor_angle_fit_deg": {a["case"]: (round(a["angle_fit_deg"], 1) if a.get("angle_fit_deg") is not None else None)
                                for a in (out["aor"] or [])}}
    out = {**head, "key_results": kr, **out}
    with open(os.path.join(HERE, "result.json"), "w") as f:
        json.dump(out, f, indent=1)
    figure(out)
    for r in out["twin"]:
        print(json.dumps({k: r.get(k) for k in ("case", "revs_simulated", "mg_per_rev_after_quarter", "mg_per_rev_whole",
                                                "torque_mean_Nm", "no_flow_share_of_1_40_rev_windows")}))
        if "settled" in r:
            s = r["settled"]
            print("   settled:", {k: s.get(k) for k in ("overlap_mean_pct", "overlap_p99_pct", "overlap_max_pct", "coordination")},
                  s["packing_bed"]["solid_fraction"], s["grains_inside_core"], s["grains_outside_tube"])


if __name__ == "__main__":
    main()
