"""Independent recomputation of the open-loop numbers (protocols A-F) from the
raw battery records.  Run from the repo root:

    python audit/numbers-check-2027-01-01/open-loop/recompute.py

Reads only committed files under data/battery/ (raw_serial_*.log; the run JSON
for the three runs with no raw log) and, for the auger table, CAD files under
cad/.  Writes nothing; prints every value used in numbers.csv.
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oltools import ROOT, ROUND1, SALT_CANDIDATES, all_runs, sel, stats  # noqa: E402

RUNS = {r["name"]: r for r in all_runs()}
REP = dict(ROUND1)
REP["salt"] = "20260821T192031Z_salt"        # newest screened salt run (C from here)
TAP_RUN = dict(REP)
TAP_RUN["salt"] = "20260812T215154Z_salt"    # the paper's salt tap (see FINDINGS)
TEN = ["alsi10mg", "silicon-110-200", "sodium-sulfate", "calcium-lactate", "barium-chloride",
       "xanthan-gum", "salt", "carboxymethyl-cellulose", "white-rice-flour", "sodium-alginate"]
SERVO = {0.0: 0.0, 22.5: 45.0, 45.0: 90.0}   # tube angle -> recorded servo setting


def h(s):
    print("\n== " + s)


def cvals(run, tube):
    return [t["delta_g_num"] for t in sel(RUNS[run], "C", "rotation", SERVO[tube])]


def taps(run, tube=22.5):
    return [t["delta_g_num"] for t in sel(RUNS[run], "E", "tap", SERVO[tube])]


def a_noise(run):
    d = np.array([t["delta_g_num"] for t in sel(RUNS[run], "A", "baseline")]) * 1000
    a = np.array([t["after_g_num"] for t in sel(RUNS[run], "A", "baseline")]) * 1000
    return d.std(ddof=1), d.max() - d.min(), a.max() - a.min()


h("Source of each representative run")
for p, r in REP.items():
    print(f"  {p:24s} {r:42s} {RUNS[r]['source']}")

h("Protocol C (mg/rev, mean +- SE, CV%) and protocol E tap at 22.5 deg (mean +- SE, SD); A noise")
C = {}
for p, r in REP.items():
    C[p] = {tube: stats(cvals(r, tube)) for tube in (0.0, 22.5, 45.0)}
    cells = []
    for tube in (0.0, 22.5, 45.0):
        s = C[p][tube]
        cells.append(f"{s['mean']:8.3f}+-{s['sem']:6.3f}{'' if s['resolved'] else ' n.r.'}")
    tp = stats(taps(TAP_RUN[p]))
    sd, rng, arng = a_noise(REP[p])
    print(f"  {p:24s} " + " | ".join(cells) + f" | CV22.5 {C[p][22.5]['cv']:6.2f} | tap "
          f"{tp['mean']:6.3f}+-{tp['sem']:5.3f} sd {tp['sd']:5.3f} {'res' if tp['resolved'] else 'n.r.'}"
          f" | A sd {sd:5.1f} spread {rng:5.1f} (readings spread {arng:5.1f})")

h("Salt: all screened round-1 runs")
for r in SALT_CANDIDATES:
    s = stats(cvals(r, 22.5)); tp = stats(taps(r)); sd, rng, _ = a_noise(r)
    print(f"  {r}: C22.5 {s['mean']:.1f}+-{s['sem']:.1f}  tap {tp['mean']:.2f}+-{tp['sem']:.2f} "
          f"({'res' if tp['resolved'] else 'n.r.'})  A sd {sd:.1f}")

h("Ranges and ratios")
m22 = {p: C[p][22.5]["mean"] for p in TEN}
print("  fold max/min at 22.5:", round(max(m22.values()) / min(m22.values()), 2), min(m22, key=m22.get),
      max(m22, key=m22.get))
nine = [p for p in REP if all(C[p][t]["resolved"] for t in (0.0, 22.5, 45.0))]
r1 = [C[p][22.5]["mean"] / C[p][0.0]["mean"] for p in nine]
r2 = [C[p][45.0]["mean"] / C[p][22.5]["mean"] for p in nine]
print("  resolved at all three tilts:", len(nine), nine)
print("  median 0->22.5 factor %.3f; median 22.5->45 factor %.3f" % (np.median(r1), np.median(r2)))
for p in ("sodium-alginate", "white-rice-flour", "calcium-lactate", "sodium-sulfate"):
    print(f"  45/0 ratio {p}: {C[p][45.0]['mean'] / C[p][0.0]['mean']:.2f}")
cv = {p: C[p][22.5]["cv"] for p in TEN}
print("  CV at 22.5 (ten):", {k: round(v, 1) for k, v in sorted(cv.items(), key=lambda x: x[1])})
tapres = {}
for p in REP:
    tp = stats(taps(TAP_RUN[p]))
    if tp["resolved"] and p != "fumed-silica":
        tapres[p] = tp["mean"]
print("  resolved taps (mg):", {k: round(v, 2) for k, v in tapres.items()})
print("  tap / rev (%):", {k: round(100 * v / C[k][22.5]["mean"], 2) for k, v in tapres.items()})
print("  NaCl tap/rev within the 12 Aug run: %.2f%%" % (
    100 * stats(taps("20260812T215154Z_salt"))["mean"] / stats(cvals("20260812T215154Z_salt", 22.5))["mean"]))

h("Variance decomposition of log10(mg/rev), protocol C")


def decomp(rows):
    import pandas as pd
    d = pd.DataFrame(rows, columns=["p", "t", "mg"])
    y = np.log10(d.mg.values)
    tot = ((y - y.mean()) ** 2).sum()

    def rss(X):
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        return ((y - X @ b) ** 2).sum()
    one = np.ones((len(d), 1))
    P = pd.get_dummies(d.p, drop_first=True).values.astype(float)
    T = pd.get_dummies(d.t, drop_first=True).values.astype(float)
    I = np.column_stack([P[:, [i]] * T[:, [j]] for i in range(P.shape[1]) for j in range(T.shape[1])])
    r1_, r2_, r3_ = rss(np.hstack([one, P])), rss(np.hstack([one, P, T])), rss(np.hstack([one, P, T, I]))
    return len(d), [100 * (tot - r1_) / tot, 100 * (r1_ - r2_) / tot, 100 * (r2_ - r3_) / tot, 100 * r3_ / tot]


allrows = [(p, tube, v * 1000) for p in REP for tube in (0.0, 22.5, 45.0) for v in cvals(REP[p], tube)]
for label, rows in [
        ("13 powders, readings > 0.05 mg kept (paper's rule)", [x for x in allrows if x[2] > 0.05]),
        ("ten conveying powders, readings > 0.05 mg", [x for x in allrows if x[0] in TEN and x[2] > 0.05]),
        ("13 powders, readings floored at 0.1 mg (nothing dropped)", [(a, b, max(c, 0.1)) for a, b, c in allrows]),
]:
    n, parts = decomp(rows)
    print(f"  {label:58s} n={n:3d}/{len(allrows)}  powder {parts[0]:.1f}  tilt {parts[1]:.1f}  "
          f"interaction {parts[2]:.1f}  residual {parts[3]:.1f}")

h("Protocol D (15/45/90 rpm at 22.5 deg)")
alphas, per_grid, per_parab = {}, {}, {}
for p in REP:
    r = RUNS[REP[p]]
    rpm, rate = [], []
    for t in sel(r, "D", "speed"):
        P = [q for q in r["polls"] if q["block"] == "D" and q["rpm"] == t["rpm_num"]]
        ts = np.array([q["t_ms"] for q in P]) / 1000
        el = len(P) * np.median(np.diff(ts))       # elapsed rotation time
        rpm.append(t["rpm_num"]); rate.append(t["delta_g_num"] / el)
    if all(x > 0 for x in rate):
        alphas[p] = np.polyfit(np.log(rpm), np.log(rate), 1)[0]
    P = [q for q in r["polls"] if q["block"] == "D" and q["rpm"] == 15.0]
    ts = np.array([q["t_ms"] for q in P]) / 1000; g = np.array([q["grams"] for q in P]) * 1000
    if g[-1] - g[0] >= 20:
        rate15 = np.diff(g) / np.diff(ts); x = rate15 - rate15.mean()
        ac = np.correlate(x, x, "full")[len(x) - 1:]; ac = ac / ac[0]
        dt = np.median(np.diff(ts)); lo, hi = int(2.0 / dt), int(6.5 / dt)
        k = lo + int(np.argmax(ac[lo:hi]))
        per_grid[p] = k * dt
        y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]
        per_parab[p] = (k + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)) * dt
print("  alpha per powder:", {k: round(v, 3) for k, v in alphas.items()})
print("  median alpha, ten conveying: %.3f; all with three positive rates (n=%d): %.3f" % (
    np.median([alphas[p] for p in TEN]), len(alphas), np.median(list(alphas.values()))))
print("  ACF period, grid peak:", {k: round(v, 3) for k, v in per_grid.items()},
      "median %.3f (n=%d)" % (np.median(list(per_grid.values())), len(per_grid)))
print("  ACF period, parabolic peak: median %.3f" % np.median(list(per_parab.values())))
iv = []
for name, r in RUNS.items():
    if name < "20260822":
        for rpm_ in (15.0, 45.0, 90.0):
            t_ = np.array([q["t_ms"] for q in r["polls"] if q["block"] == "D" and q["rpm"] == rpm_])
            if len(t_) > 1:
                iv += list(np.diff(t_))
iv = np.array(iv)
print("  poll interval ms: min %.0f median %.0f max %.0f" % (iv.min(), np.median(iv), iv.max()))
print("  over-rotation: 48 polls x 287 ms / 12 s = %.1f%%; 8 polls x 386 ms / 2 s = %.1f%%" % (
    100 * (48 * .2875 / 12 - 1), 100 * (8 * .386 / 2 - 1)))
fsi = sel(RUNS[REP["silicon-325"]], "D", "speed")
print("  fine silicon protocol D total: %.1f mg over %d x 3 commanded revolutions" % (
    sum(t["delta_g_num"] for t in fsi) * 1000, len(fsi)))
for p in ("alsi10mg", "salt"):
    r = RUNS[REP[p]]
    P = [q for q in r["polls"] if q["block"] == "D" and q["rpm"] == 15.0]
    ts = np.array([q["t_ms"] for q in P]) / 1000; g = np.array([q["grams"] for q in P]) * 1000
    # rise over each 4 s window aligned to the first surge onset
    inc = np.diff(g); onset = ts[np.argmax(inc > 10)]
    rises = [np.interp(onset + 4 * (i + 1) - 0.4, ts, g) - np.interp(onset + 4 * i - 0.4, ts, g) for i in range(4)
             if onset + 4 * (i + 1) - 0.4 <= ts[-1]]
    print(f"  {p} 15 rpm: rise per 4 s revolution window (mg): {np.round(rises, 0)}")

h("Protocol A and B on every round-1 run; vibration driver")
for name, r in sorted(RUNS.items()):
    if name > "20260822":
        continue
    sd, rng, arng = a_noise(name)
    B = [float(t["delta_g_num"]) * 1000 for t in sel(r, "B", "hold")]
    blocks = r["json"].get("parameters", {}).get("blocks", "")
    eio = any("EIO" in ln for ln in r["lines"]) if r["lines"] else None
    vib = r["json"].get("parameters", {}).get("vib")
    print(f"  {name:42s} A spread {rng:5.1f} sd {sd:5.1f} readings-spread {arng:5.1f} | B {np.round(B, 1)} "
          f"| blocks {blocks} vib={vib} EIO-in-log={eio}")

h("Other single facts")
fs = np.array(cvals(REP["fumed-silica"], 0.0) + cvals(REP["fumed-silica"], 22.5) + cvals(REP["fumed-silica"], 45.0)) * 1000
print("  fumed silica protocol C range: %.1f to %.1f mg" % (fs.min(), fs.max()))
li = RUNS[REP["fumed-silica"]]["json"]["preflight"]["long_integration"]
print("  fumed silica long integration (run JSON, summary only):", [(s["label"], s["delta_g"]) for s in li["stages"]],
      "net", li["net_delta_g"], "bound", li["mg_per_rev_upper_bound"])
print("  fine silicon C at 45 deg:", np.round(np.array(cvals(REP["silicon-325"], 45.0)) * 1000, 1))
for p in ("carboxymethyl-cellulose", "white-rice-flour", "brown-rice-flour", "silicon-325"):
    v = np.round(np.array(taps(REP[p])) * 1000, 1)
    print(f"  taps at 22.5 deg, {p}: {v}  in 0.0-0.1 mg: {int(((v >= 0) & (v <= 0.1)).sum())}/8")
for name in ("20260804T204316Z_brown-rice-flour", "20260804T224937Z_brown-rice-flour"):
    print("  brown rice auger 1", name, {t: round(stats(cvals(name, t))["mean"], 2) for t in (0.0, 22.5, 45.0)},
          "22.5 resolved:", stats(cvals(name, 22.5))["resolved"])
for p in REP:
    r = RUNS[REP[p]]
    Bl = sel(r, "B", "hold"); Cl = sel(r, "C", "rotation")
    print(f"  protocol C duration {p:24s} {(Cl[-1]['t_ms_num'] - Bl[-1]['t_ms_num']) / 1000:6.0f} s")

h("Auger geometry (tested auger STL)")


def load_stl(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3).astype(float)


V = load_stl(os.path.join(ROOT, "cad/full-assembly/components/fusion/threaded-auger-final.stl"))
r_ = np.hypot(V[:, 0], V[:, 1]); z = V[:, 2]
print("  length %.1f; outer r %.2f; gear tip r %.2f at z %.2f-%.2f; core (r=4) z %.2f-%.2f; thread crest r %.2f" % (
    z.max() - z.min(), r_[(z > 30) & (z < 70)].max(), r_.max(), z[r_ > 22].min(), z[r_ > 22].max(),
    z[(r_ > 3.8) & (r_ < 4.2)].min(), z[(r_ > 3.8) & (r_ < 4.2)].max(), r_[z > 230].max()))
Vc = load_stl(os.path.join(ROOT, "cad/full-assembly/components/fusion/cap-final.stl"))
print("  cap bbox", np.round(Vc.max(0) - Vc.min(0), 2))
