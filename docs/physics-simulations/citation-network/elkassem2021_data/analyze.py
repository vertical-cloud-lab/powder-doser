#!/usr/bin/env python3
"""Read El Kassem's 10-powder auger-dosing data (runs.csv, powders.csv) the way runs 32-34 read Sam's battery.

Per run: mass per revolution, and the fill fraction of the auger's swept volume at the measured bulk density.
Per powder and auger: the speed exponent a in mg/s ~ rpm^a between 400 and 800 rpm (a = 1: same mass per rev).
Across powders: Spearman correlations of the same-lot attributes (angle of repose, Carr index, d50, densities)
with fill fraction, feed-rate RSD and speed exponent, and a leave-one-powder-out test of predicting log mass per
revolution from the measured angle of repose (as run 33 did with handbook values).
Writes result.json and tables.md.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
runs = list(csv.DictReader(open(HERE / "runs.csv")))
pw = {r["powder"]: {k: (float(v) if k != "powder" else v) for k, v in r.items()} for r in csv.DictReader(open(HERE / "powders.csv"))}
names = list(pw)

for r in runs:
    r["rpm"] = int(r["rpm"])
    for k in ("fill_volume_mm3_per_rev", "feed_rate_mg_s", "rsd_pct", "dosed_mass_pct", "dosing_time_min"):
        r[k] = float(r[k])
    r["mg_per_rev"] = r["feed_rate_mg_s"] * 60.0 / r["rpm"]
    bd = pw[r["powder"]]["bulk_density_g_cm3"]  # g/cm3 = mg/mm3
    r["fill_fraction"] = r["mg_per_rev"] / (bd * r["fill_volume_mm3_per_rev"])

# replicate runs at the same powder, auger and speed: geometric mean of the feed rate
cell = defaultdict(list)
for r in runs:
    cell[(r["powder"], r["auger"], r["rpm"])].append(r)


def gmean(xs):
    return float(math.exp(sum(math.log(x) for x in xs) / len(xs)))


speed_exp = {}
for p in names:
    for a in "ABC":
        if (p, a, 400) in cell and (p, a, 800) in cell:
            m4 = gmean([r["feed_rate_mg_s"] for r in cell[(p, a, 400)]])
            m8 = gmean([r["feed_rate_mg_s"] for r in cell[(p, a, 800)]])
            speed_exp[(p, a)] = math.log(m8 / m4) / math.log(2.0)

per_powder = {}
for p in names:
    rs = [r for r in runs if r["powder"] == p]
    d = dict(powder=p, n_runs=len(rs))
    for a in "ABC":
        ra = [r for r in rs if r["auger"] == a]
        d[f"fill_fraction_{a}"] = gmean([r["fill_fraction"] for r in ra]) if ra else None
        d[f"mg_per_rev_{a}"] = gmean([r["mg_per_rev"] for r in ra]) if ra else None
        d[f"speed_exponent_{a}"] = speed_exp.get((p, a))
    d["fill_fraction_all"] = gmean([r["fill_fraction"] for r in rs])
    d["rsd_median_pct"] = float(np.median([r["rsd_pct"] for r in rs]))
    d["dosed_mass_median_pct"] = float(np.median([r["dosed_mass_pct"] for r in rs]))
    se = [speed_exp[(p, a)] for a in "ABC" if (p, a) in speed_exp]
    d["speed_exponent_median"] = float(np.median(se)) if se else None
    d.update({k: pw[p][k] for k in ("angle_of_repose_deg", "carr_index_pct", "d50_um", "bulk_density_g_cm3",
                                    "true_density_g_cm3", "compressibility_15kPa_pct", "moisture_pct")})
    per_powder[p] = d

attrs = ["angle_of_repose_deg", "carr_index_pct", "d50_um", "bulk_density_g_cm3", "compressibility_15kPa_pct", "moisture_pct"]
resp = ["fill_fraction_C", "fill_fraction_all", "rsd_median_pct", "dosed_mass_median_pct", "speed_exponent_median"]
corr = {}
for a in attrs:
    for y in resp:
        xs = [per_powder[p][a] for p in names if per_powder[p][y] is not None]
        ys = [per_powder[p][y] for p in names if per_powder[p][y] is not None]
        rho, pval = stats.spearmanr(xs, ys)
        corr[f"{a} vs {y}"] = dict(rho=round(float(rho), 3), p=round(float(pval), 4), n=len(xs))

# leave one powder out: log10 mass per rev of auger C at 400 rpm (every powder has it) from measured AoR
target = {p: math.log10(gmean([r["mg_per_rev"] for r in cell[(p, "C", 400)]])) for p in names}
target_fill = {p: math.log10(gmean([r["fill_fraction"] for r in cell[(p, "C", 400)]])) for p in names}


def loo(y: dict, xkey: str | None):
    err = []
    for p in names:
        tr = [q for q in names if q != p]
        if xkey is None:
            pred = float(np.mean([y[q] for q in tr]))
        else:
            b = np.polyfit([pw[q][xkey] for q in tr], [y[q] for q in tr], 1)
            pred = float(np.polyval(b, pw[p][xkey]))
        err.append(pred - y[p])
    e = np.array(err)
    return dict(rmse_decades=round(float(np.sqrt(np.mean(e ** 2))), 3), median_abs_factor=round(float(10 ** np.median(np.abs(e))), 2))


loo_res = {}
for lab, y in (("log10 mg/rev, auger C, 400 rpm", target), ("log10 fill fraction, auger C, 400 rpm", target_fill)):
    loo_res[lab] = {"training mean": loo(y, None)}
    for xk in ("angle_of_repose_deg", "carr_index_pct", "bulk_density_g_cm3", "d50_um"):
        loo_res[lab][f"line on {xk}"] = loo(y, xk)
    rho, pval = stats.spearmanr([pw[p]["angle_of_repose_deg"] for p in names], [y[p] for p in names])
    loo_res[lab]["spearman_aor"] = dict(rho=round(float(rho), 3), p=round(float(pval), 4))

out = dict(source="El Kassem (2021) RWTH dissertation, doi:10.18154/RWTH-2021-02069, Tables 2.2, 2.3, 3.1-3.3",
           per_powder=per_powder, speed_exponents={f"{p} | auger {a}": round(v, 3) for (p, a), v in speed_exp.items()},
           spearman=corr, leave_one_powder_out=loo_res,
           fill_fraction_range=[round(min(r["fill_fraction"] for r in runs), 3), round(max(r["fill_fraction"] for r in runs), 3)])
(HERE / "result.json").write_text(json.dumps(out, indent=1) + "\n")

L = ["# El Kassem (2021): 10 powders, 3 augers, 3 speeds, read like Sam's battery", "",
     "Generated by `analyze.py` from `runs.csv` and `powders.csv` (transcribed from the open-access dissertation, "
     "doi:10.18154/RWTH-2021-02069). Fill fraction = mass per revolution / (measured bulk density × the auger's "
     "swept volume per revolution). Speed exponent a: mg/s ∝ rpm^a between 400 and 800 rpm.", "",
     "| powder | AoR (°) | Carr (%) | d50 (µm) | bulk density (g/cm³) | fill fraction, auger C | fill fraction, all runs | speed exponent (median over augers) | feed-rate RSD, median (%) |",
     "|---|---|---|---|---|---|---|---|---|"]
for p in sorted(names, key=lambda q: pw[q]["angle_of_repose_deg"]):
    d = per_powder[p]
    L.append(f"| {p} | {d['angle_of_repose_deg']:.1f} | {d['carr_index_pct']:.1f} | {d['d50_um']:.0f} | {d['bulk_density_g_cm3']:.3f} | "
             f"{d['fill_fraction_C']:.2f} | {d['fill_fraction_all']:.2f} | "
             f"{'' if d['speed_exponent_median'] is None else f'{d['speed_exponent_median']:.2f}'} | {d['rsd_median_pct']:.1f} |")
L += ["", "Spearman correlations across the 10 powders:", "", "| attribute vs response | ρ | p | n |", "|---|---|---|---|"]
for k, v in corr.items():
    L.append(f"| {k} | {v['rho']:+.2f} | {v['p']:.3f} | {v['n']} |")
L += ["", "Leave one powder out (10 folds):", "", "| target | model | RMSE (decades) | median miss (×) |", "|---|---|---|---|"]
for lab, d in loo_res.items():
    for m, v in d.items():
        if m == "spearman_aor":
            continue
        L.append(f"| {lab} | {m} | {v['rmse_decades']:.3f} | {v['median_abs_factor']:.2f} |")
(HERE / "tables.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
