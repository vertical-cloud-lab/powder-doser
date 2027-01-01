"""Independent recomputation of SI Section "Composition error from dosing error"
and SI Table tbl:comperror (paper/figures/data/composition_error_table.tex).

Written from the definitions in paper/si.tex (lines 948-993) and the table caption,
BEFORE reading paper/figures/data/composition_error.py.

Inputs (all committed at c51837e):
  * measured dose errors: the raw DOSE lines of data/battery/<run>/raw_serial_*.log,
    with dose validity taken from the per-dose record paper/figures/data/doses_all.csv
    (dose_valid; the run-screening verdict is not in the raw logs).
  * blends: equimolar AlCoCrFeNi (main text); Al-5Mn-2Cr-2Zr-0.5Ti wt% with Zr from an
    Al-10Zr master alloy (table caption); Al-24Si-0.1Mg made from Al + Si + AlSi10Mg.
    The paper does not give the Al/Si/AlSi10Mg proportions or the AlSi10Mg chemistry;
    the proportions (38.164 / 20.304 / 41.547 g per 100 g) are taken from the
    `source` column of paper/figures/data/composition_error.csv, and the AlSi10Mg
    chemistry is varied over its specification range here (Si 9-11, Mg 0.20-0.45 wt%).

Run from the repository root:
    python audit/numbers-check-2027-01-01/alloy-composition/recompute_composition_error.py
Writes nothing; prints a report.
"""
import glob
import itertools
import math
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.getcwd()

# IUPAC standard atomic weights (abridged, 2021)
M = dict(Al=26.9815384, Si=28.085, Mg=24.305, Mn=54.938043, Cr=51.9961, Zr=91.224,
         Ti=47.867, Co=58.933194, Fe=55.845, Ni=58.6934)


# ----------------------------------------------------------------------------------
# 1. Measured RMS relative error of accepted doses, from the raw DOSE lines
# ----------------------------------------------------------------------------------
def measured_rms():
    d = pd.read_csv(os.path.join(ROOT, "paper/figures/data/doses_all.csv"))
    v = d[d.dose_valid == True].copy()  # noqa: E712
    rows = []
    for run in v.run_id.unique():
        logs = glob.glob(os.path.join(ROOT, f"data/battery/{run}/raw_serial_*.log"))
        if not logs:
            continue
        for line in open(logs[0], errors="replace"):
            if line.startswith("DOSE,"):
                p = line.strip().split(",")
                prot = p[11] if len(p) > 11 and p[11] in ("G", "H") else "G"
                rows.append(dict(run_id=run, dose_n=int(p[1]), prot=prot,
                                 raw_target_g=float(p[2]), raw_deliv_g=float(p[3])))
    raw = pd.DataFrame(rows)
    m = v.merge(raw, left_on=["run_id", "protocol", "dose_n"],
                right_on=["run_id", "prot", "dose_n"], how="left")
    # use the raw mass where there is one; otherwise the per-dose record
    m["deliv_mg"] = np.where(m.raw_deliv_g.notna(), m.raw_deliv_g * 1000, m.delivered_mg)
    m["err_pct"] = (m.deliv_mg - m.target_mg) / m.target_mg * 100
    m["limit"] = np.where(m.target_mg < 100, 10.0, 5.0)
    m["accepted"] = m.err_pct.abs() <= m.limit + 1e-9
    n_noraw = int(m.raw_deliv_g.isna().sum())
    n_noraw_acc = int((m.raw_deliv_g.isna() & m.accepted).sum())
    out = {}
    research = {"alsi10mg", "silicon-110-200", "sodium-sulfate"}
    for t, g in m.groupby("target_mg"):
        a = g[g.accepted]
        ar = a[a.powder_id.isin(research)]
        out[t] = dict(n_valid=len(g), n_acc=len(a),
                      rms=float(np.sqrt((a.err_pct ** 2).mean())),
                      n_acc_research=len(ar),
                      rms_research=float(np.sqrt((ar.err_pct ** 2).mean())) if len(ar) else float("nan"))
    maxdiff = float((m.dropna(subset=["raw_deliv_g"]).eval("raw_deliv_g*1000 - delivered_mg")).abs().max())
    return out, n_noraw, n_noraw_acc, maxdiff


# ----------------------------------------------------------------------------------
# 2. Composition model
# ----------------------------------------------------------------------------------
def composition(feeds, masses, eps, basis):
    """feeds: list of dict element->mass fraction; masses: list of g; eps: rel. errors.
    Returns dict element -> fraction (atomic or mass)."""
    els = sorted({e for f in feeds for e in f})
    tot = {e: 0.0 for e in els}
    for f, m, e_ in zip(feeds, masses, eps):
        for el, c in f.items():
            w = 1.0 if basis == "wt" else M[el]
            tot[el] += m * (1 + e_) * c / w
    s = sum(tot.values())
    return {e: tot[e] / s for e in els}


def sensitivity(feeds, masses, basis):
    """S[k][f] = d x_k / d eps_f  (Eq. comperror)."""
    els = sorted({e for f in feeds for e in f})
    w = {e: (1.0 if basis == "wt" else M[e]) for e in els}
    n = {e: sum(m * f.get(e, 0) / w[e] for f, m in zip(feeds, masses)) for e in els}
    N = sum(n.values())
    x = {e: n[e] / N for e in els}
    S = {}
    for k in els:
        S[k] = [m / N * (f.get(k, 0) / w[k] - x[k] * sum(f.get(j, 0) / w[j] for j in f))
                for f, m in zip(feeds, masses)]
    return els, x, S


def analyse(name, feeds, masses, rms_of_mass, us=(1e-4, 5e-3), mc=0, seed=1):
    limits = [0.10 if m < 0.1 else 0.05 for m in masses]
    res = {}
    for basis in ("at", "wt"):
        els, x0, S = sensitivity(feeds, masses, basis)
        # worst case, linear and exact over all sign combinations
        worst_lin = max(sum(abs(s) * L for s, L in zip(S[k], limits)) for k in els)
        worst_exact = 0.0
        arg = None
        for signs in itertools.product((-1, 1), repeat=len(feeds)):
            eps = [sg * L for sg, L in zip(signs, limits)]
            xc = composition(feeds, masses, eps, basis)
            for k in els:
                dv = abs(xc[k] - x0[k])
                if dv > worst_exact:
                    worst_exact, arg = dv, (k, signs)
        sd_unif = max(math.sqrt(sum((s * L / math.sqrt(3)) ** 2 for s, L in zip(S[k], limits))) for k in els)
        sd_meas = max(math.sqrt(sum((s * rms_of_mass(m)) ** 2 for s, m in zip(S[k], masses))) for k in els)
        sd_bal = [max(math.sqrt(sum((s * u / m) ** 2 for s, m in zip(S[k], masses))) for k in els) for u in us]
        res[basis] = dict(worst_lin=worst_lin * 100, worst_exact=worst_exact * 100, worst_arg=arg,
                          sd_unif=sd_unif * 100, sd_meas=sd_meas * 100,
                          sd_bal=[b * 100 for b in sd_bal], x0=x0)
    if mc:
        rng = np.random.default_rng(seed)
        els, x0, _ = sensitivity(feeds, masses, "at")
        L = np.array(limits)
        E = rng.uniform(-1, 1, size=(mc, len(feeds))) * L
        ms = np.array(masses)
        A = np.array([[f.get(e, 0) / M[e] for e in els] for f in feeds])  # F x K
        n = (ms * (1 + E)) @ A
        xx = n / n.sum(axis=1, keepdims=True)
        dx = np.abs(xx - np.array([x0[e] for e in els]))
        res["mc_all_within_1"] = float((dx.max(axis=1) <= 0.01).mean())
        res["mc_each_within_1"] = {e: float((dx[:, i] <= 0.01).mean()) for i, e in enumerate(els)}
    return res


def main():
    rms, n_noraw, n_noraw_acc, maxdiff = measured_rms()
    print("== Measured RMS error of accepted doses (raw DOSE lines; validity from doses_all.csv)")
    for t, r in rms.items():
        print(f"  {t:6.0f} mg: valid {r['n_valid']}, accepted {r['n_acc']}, RMS {r['rms']:.3f} %; "
              f"research-relevant accepted {r['n_acc_research']}, RMS {r['rms_research']:.3f} %")
    print(f"  valid doses without a raw DOSE line: {n_noraw} (accepted among them: {n_noraw_acc}); "
          f"max |raw - per-dose record| = {maxdiff:.3g} mg")

    def rms_map(rm, key="rms", rule="nearest_log"):
        r50, r200, r1000 = rm[50.0][key] / 100, rm[200.0][key] / 100, rm[1000.0][key] / 100

        def f(m):
            mg = m * 1000
            if rule == "limit_class":      # <100 mg -> 50 mg class, 100 mg-<1 g -> 200 mg, >=1 g -> 1 g
                return r50 if mg < 100 else (r200 if mg < 1000 else r1000)
            # nearest target on a log scale; above 1 g -> 1 g
            t = min((50, 200, 1000), key=lambda tt: abs(math.log(mg / tt)))
            return {50: r50, 200: r200, 1000: r1000}[t]
        return f

    pure = lambda e: {e: 1.0}  # noqa: E731
    blends = {}
    # equimolar AlCoCrFeNi: masses proportional to atomic weight
    els5 = ["Al", "Co", "Cr", "Fe", "Ni"]
    msum = sum(M[e] for e in els5)
    blends["Equimolar AlCoCrFeNi"] = ([pure(e) for e in els5], [M[e] / msum for e in els5])
    # Al-5Mn-2Cr-2Zr-0.5Ti wt%, Zr from Al-10Zr
    feeds = [pure("Al"), {"Al": 0.9, "Zr": 0.1}, pure("Mn"), pure("Cr"), pure("Ti")]
    fr = [1 - 0.20 - 0.05 - 0.02 - 0.005, 0.20, 0.05, 0.02, 0.005]
    blends["Al-5Mn-2Cr-2Zr-0.5Ti"] = (feeds, fr)

    print("\n== Smallest feedstock per batch and dosing columns (max over elements)")
    for rule in ("nearest_log", "limit_class"):
        print(f"\n-- measured-RMS mapping rule: {rule}")
        for name, (feeds, fr) in blends.items():
            for batch in (10, 100, 500):
                masses = [f * batch for f in fr]
                res = analyse(name, feeds, masses, rms_map(rms, rule=rule),
                              mc=(200000 if (name.startswith("Equi") and batch == 10 and rule == "nearest_log") else 0))
                i = int(np.argmin(masses))
                smallest = f"{masses[i]:.4g} ({list(feeds[i].keys())[0] if len(feeds[i]) == 1 else 'Al-10Zr'})"
                a, w = res["at"], res["wt"]
                print(f"  {name:22s} {batch:4d} g  smallest {smallest:14s} worst at% {a['worst_exact']:.3f} "
                      f"(lin {a['worst_lin']:.3f})  worst wt% {w['worst_exact']:.3f} (lin {w['worst_lin']:.3f})  "
                      f"SD unif {a['sd_unif']:.3f}  SD meas {a['sd_meas']:.3f}  "
                      f"bal 0.1mg {a['sd_bal'][0]:.4f}  5mg {a['sd_bal'][1]:.4f}")
                if "mc_all_within_1" in res:
                    print(f"      MC (uniform, 200k): all five within 1 at% in {res['mc_all_within_1']*100:.1f}% ; "
                          f"per element {', '.join(f'{k} {v*100:.1f}%' for k, v in res['mc_each_within_1'].items())}")
        # measured SD with research-relevant powders only
        feeds, fr = blends["Equimolar AlCoCrFeNi"]
        r = analyse("eq", feeds, [f * 10 for f in fr], rms_map(rms, key="rms_research", rule=rule))
        print(f"  Equimolar, measured SD with the 3 research-relevant powders' RMS: {r['at']['sd_meas']:.3f} at%")

    # closed forms quoted in the SI text
    x, L = 0.2, 0.05
    print("\n== Closed forms for the equimolar blend")
    print(f"  linear worst 2x(1-x)L = {2*x*(1-x)*L*100:.3f} at%;  exact = {(x*(1+L)/(x*(1+L)+(1-x)*(1-L)) - x)*100:.4f} at%")
    print(f"  uniform SD = x*sqrt((1-x)^2 + 4x^2)*L/sqrt3 = {x*math.sqrt((1-x)**2+4*x**2)*L/math.sqrt(3)*100:.4f} at%")

    # Al-24Si-0.1Mg from Al + Si + AlSi10Mg: 38.164 / 20.304 / 41.547 g per 100 g
    print("\n== Al-24Si-0.1Mg (Al + Si + AlSi10Mg = 38.164/20.304/41.547), AlSi10Mg chemistry varied")
    fr = np.array([38.164, 20.304, 41.547]); fr = fr / fr.sum()
    for si, mg in ((10.0, 0.35), (10.0, 0.30), (10.0, 0.25), (9.0, 0.20), (11.0, 0.45), (9.0, 0.45), (11.0, 0.20), (8.9, 0.24)):
        alsi = {"Al": 1 - si / 100 - mg / 100, "Si": si / 100, "Mg": mg / 100}
        feeds = [pure("Al"), pure("Si"), alsi]
        line = []
        for batch in (10, 100, 500):
            res = analyse("alsi", feeds, list(fr * batch), rms_map(rms))
            a, w = res["at"], res["wt"]
            line.append(f"{batch}g: worst at {a['worst_exact']:.3f} wt {w['worst_exact']:.3f} unif {a['sd_unif']:.3f} "
                        f"meas {a['sd_meas']:.3f} 5mg {a['sd_bal'][1]:.4f}")
        x0w = composition(feeds, list(fr * 100), [0, 0, 0], "wt")
        print(f"  AlSi10Mg Si {si:4.1f} Mg {mg:4.2f}: blend Si {x0w['Si']*100:.2f} wt%, Mg {x0w['Mg']*100:.3f} wt% | " + " | ".join(line))

    # feedstock-chemistry range of the 100 g Al-24Si blend
    print("\n== Si content of the 100 g blend for feedstock chemistry ranges")
    for p_si in (0.98, 0.99, 0.995, 1.0):
        for s in (0.09, 0.10, 0.11):
            tot_si = 20.304 * p_si + 41.547 * s
            print(f"  Si purity {p_si:.3f}, AlSi10Mg Si {s*100:.0f}%: {tot_si:.2f} wt% Si")


if __name__ == "__main__":
    sys.exit(main())
