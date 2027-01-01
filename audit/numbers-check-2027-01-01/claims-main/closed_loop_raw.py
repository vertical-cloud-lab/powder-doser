"""Recompute the closed-loop (protocols G/H) numbers quoted in the abstract, the
Limits section and the Conclusions directly from the raw serial logs.

Run from the repo root:
    python audit/numbers-check-2027-01-01/claims-main/closed_loop_raw.py

Inputs (read-only):
  data/battery/*/raw_serial_*.log   DOSE lines, per-cycle "[phase N ...] cycle k: mass ..." lines,
                                    "=== phase 1/3 'bulk' ... X g to go" (first reading at rest),
                                    CSV,C,... protocol-C single-revolution records
  data/battery/*/run_*.json         doses of the runs that have no raw serial log
  paper/figures/data/doses_all.csv  ONLY for the run/dose screening flag (dose_valid, round);
                                    every outcome number is taken from the raw logs.
Writes only into this folder: closed_loop_raw_doses.csv, closed_loop_raw_noise.csv,
protocolC_raw.csv and prints a report.
"""
import glob
import json
import os
import re

import numpy as np
import pandas as pd

OUT = os.path.dirname(os.path.abspath(__file__))
DOSE_RE = re.compile(r"^DOSE,")
START_RE = re.compile(r"\[dose\] three-phase dose to ([\d.]+) g")
P1_RE = re.compile(r"=== phase 1/3 'bulk' (?:skipped|start)\s*\(?:?\s*(-?[\d.]+) g to go")
CYC_RE = re.compile(r"\[phase (\d) (\w+)\] cycle (\d+): mass (-?[\d.]+) / ([\d.]+) g \((-?[\d.]+) g to go, ([+-][\d.]+) g this cycle\)")


def parse_log(path):
    run_id = os.path.basename(os.path.dirname(path))
    doses, cur = [], None
    protoC, orphans = [], []
    with open(path, errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            m = START_RE.search(line)
            if m:
                if cur is not None:  # a dose whose DOSE line was lost: keep its trace for the noise stats
                    orphans.append(cur)
                cur = {"target_g": float(m.group(1)), "first_to_go": None, "cycles": []}
                continue
            if cur is not None and cur["first_to_go"] is None:
                m = P1_RE.search(line)
                if m:
                    cur["first_to_go"] = float(m.group(1))
                    continue
            m = CYC_RE.search(line)
            if m and cur is not None:
                cur["cycles"].append((int(m.group(1)), m.group(2), int(m.group(3)), float(m.group(4)), float(m.group(7))))
                continue
            if DOSE_RE.match(line):
                f = line.split(",")
                rec = {
                    "run_id": run_id, "dose_n": int(f[1]), "target_mg": round(float(f[2]) * 1000, 3),
                    "delivered_mg": round(float(f[3]) * 1000, 1), "status": f[5], "time_s": float(f[6]),
                    "block_field": f[11] if len(f) > 11 else "",
                }
                if cur is not None:
                    rec["first_reading_mg"] = (None if cur["first_to_go"] is None
                                               else round((cur["target_g"] - cur["first_to_go"]) * 1000, 1))
                    rec["cycles"] = cur["cycles"]
                else:
                    rec["first_reading_mg"], rec["cycles"] = None, []
                doses.append(rec)
                cur = None
                continue
            if line.startswith("CSV,C,"):
                f = line.split(",")
                protoC.append({"run_id": run_id, "servo_tilt": float(f[2]), "trial": int(f[4]),
                               "delta_mg": float(f[9]) * 1000})
    if cur is not None:
        orphans.append(cur)
    for o in orphans:
        doses.append({"run_id": run_id, "dose_n": -1, "target_mg": round(o["target_g"] * 1000, 3),
                      "delivered_mg": np.nan, "status": "NO-DOSE-LINE", "time_s": np.nan, "block_field": "",
                      "first_reading_mg": (None if o["first_to_go"] is None
                                           else round((o["target_g"] - o["first_to_go"]) * 1000, 1)),
                      "cycles": o["cycles"]})
    return doses, protoC


def main():
    doses, protoC = [], []
    for p in sorted(glob.glob("data/battery/*/raw_serial_*.log")):
        d, c = parse_log(p)
        doses += d
        protoC += c
    have = {d["run_id"] for d in doses}
    for p in sorted(glob.glob("data/battery/*/run_*.json")):
        run_id = os.path.basename(os.path.dirname(p))
        if run_id in have:
            continue
        j = json.load(open(p))
        for x in j.get("doses") or []:
            doses.append({"run_id": run_id, "dose_n": int(x["n"]), "target_mg": round(x["target_g"] * 1000, 3),
                          "delivered_mg": round(x["dispensed_g"] * 1000, 1), "status": x["status"],
                          "time_s": x["elapsed_s"], "block_field": "", "first_reading_mg": None, "cycles": [],
                          "source": "run JSON"})
    D = pd.DataFrame(doses)
    D["source"] = D.get("source").fillna("raw serial log") if "source" in D else "raw serial log"
    D["powder"] = D.run_id.str.split("_", n=1).str[1]
    D["error_mg"] = (D.delivered_mg - D.target_mg).round(1)
    D["limit_mg"] = np.where(D.target_mg < 100, 0.10, 0.05) * D.target_mg
    D["pass"] = D.error_mg.abs() <= D.limit_mg + 1e-9

    # screening flag only
    S = pd.read_csv("paper/figures/data/doses_all.csv")
    S = S[["run_id", "target_mg", "dose_n", "dose_valid", "round", "invalid_reason", "delivered_mg", "reconstructed"]]
    M = D.merge(S.rename(columns={"delivered_mg": "summary_delivered_mg"}), on=["run_id", "target_mg", "dose_n"],
                how="outer", indicator=True)
    M.drop(columns=["cycles"]).to_csv(os.path.join(OUT, "closed_loop_raw_doses.csv"), index=False)

    print("== raw vs summary agreement")
    both = M[M._merge == "both"]
    dd = (both.delivered_mg - both.summary_delivered_mg).abs()
    print("doses in both:", len(both), " max |raw - doses_all| delivered mg:", dd.max())
    print("only in raw:", M[M._merge == "left_only"][["run_id", "target_mg", "dose_n"]].values.tolist())
    print("only in doses_all:", M[M._merge == "right_only"][["run_id", "target_mg", "dose_n", "summary_delivered_mg",
                                                                "reconstructed", "dose_valid"]].values.tolist())

    V = M[(M.dose_valid == True)].copy()  # noqa: E712
    # the reconstructed calcium-lactate dose has no raw DOSE line; use its summary value, flagged
    miss = V.delivered_mg.isna()
    V.loc[miss, "delivered_mg"] = V.loc[miss, "summary_delivered_mg"]
    V["error_mg"] = (V.delivered_mg - V.target_mg).round(1)
    V["limit_mg"] = np.where(V.target_mg < 100, 0.10, 0.05) * V.target_mg
    V["pass"] = V.error_mg.abs() <= V.limit_mg + 1e-9
    V["powder"] = V.run_id.str.split("_", n=1).str[1]
    print("\n== valid doses by target (pass = |error| <= 5% (>=100 mg) or 10% (<100 mg))")
    for t, g in V.groupby("target_mg"):
        print(f"target {t:g} mg: valid {len(g)}, pass {int(g['pass'].sum())}, over {int((g.error_mg > g.limit_mg).sum())},"
              f" under {int((g.error_mg < -g.limit_mg).sum())}")
    g1 = V[V.target_mg == 1000]
    per = g1.groupby("powder").agg(n=("pass", "size"), npass=("pass", "sum"),
                                   max_abs_err=("error_mg", lambda s: s.abs().max()),
                                   median_time=("time_s", "median")).reset_index()
    print("\n1 g doses per powder:\n", per.to_string(index=False))
    allpass = per[per.n == per.npass].powder.tolist()
    print("powders with every valid 1 g dose within 5%:", len(allpass), allpass)
    res = g1[g1.powder.isin(["alsi10mg", "silicon-110-200", "sodium-sulfate"])]
    print("research-relevant passers at 1 g: n", len(res), " max |err| mg", res.error_mg.abs().max(),
          " median time s", res.time_s.median())
    fails = g1[~g1.powder.isin(allpass)]
    for pw in ["white-rice-flour", "sodium-alginate"]:
        x = fails[fails.powder == pw]
        print(pw, "1 g errors %:", (x.error_mg / 10).round(1).tolist(), " times s:", x.time_s.tolist())
    for t in (50, 200, 1000):
        x = V[(V.target_mg == t) & V["pass"]]
        print(f"median time of passing doses at {t} mg: {x.time_s.median()} s (n={len(x)})")

    # ---- noise after actuation (SI definition: robust SD = 1.4826*MAD of the change between
    # consecutive tap-phase readings, per run) and the first-reading-at-rest statistic
    rows = []
    for run_id, g in M[M._merge != "right_only"].groupby("run_id"):
        tap_all, tap_excl, fine_all, rest = [], [], [], []
        for _, r in g.iterrows():
            cyc = r["cycles"] if isinstance(r["cycles"], list) else []
            for (ph, name, k, mass, delta) in cyc:
                if ph == 3:
                    tap_all.append(delta * 1000)
                    if k > 1:
                        tap_excl.append(delta * 1000)
                elif ph == 2:
                    fine_all.append(delta * 1000)
            if r.first_reading_mg is not None and not pd.isna(r.first_reading_mg):
                rest.append(r.first_reading_mg)
        rsd = lambda a: float(1.4826 * np.median(np.abs(np.array(a) - np.median(a)))) if len(a) else np.nan
        rows.append({"run_id": run_id, "tap_n": len(tap_all), "tap_rsd_incl_first": rsd(tap_all),
                     "tap_rsd_excl_first": rsd(tap_excl), "fine_n": len(fine_all), "fine_rsd": rsd(fine_all),
                     "rest_n": len(rest), "rest_rsd": rsd(rest),
                     "rest_max_abs": float(np.max(np.abs(rest))) if rest else np.nan})
    N = pd.DataFrame(rows)
    N.to_csv(os.path.join(OUT, "closed_loop_raw_noise.csv"), index=False)
    small_runs = V[V.target_mg < 1000].run_id.unique()
    Ns = N[N.run_id.isin(small_runs)]
    print("\n== noise after actuation on runs with valid small doses (mg)")
    print(Ns.round(2).to_string(index=False))
    for col in ("tap_rsd_incl_first", "tap_rsd_excl_first"):
        noise = Ns.set_index("run_id")[col].copy()
        # fine silicon never reached the tap phase: SI uses fine-phase steps there
        for rid in noise.index:
            if pd.isna(noise[rid]):
                noise[rid] = Ns.set_index("run_id").loc[rid, "fine_rsd"]
        noise = noise.clip(lower=0.1)
        n5 = int(((noise >= 5) & (noise <= 20)).sum())
        print(f"[{col}] runs with small doses: {len(noise)}; runs with noise 5-20 mg: {n5};"
              f" range of those: {noise[noise >= 5].min():.1f}-{noise[noise >= 5].max():.1f}")
        s50 = V[(V.target_mg == 50)].copy()
        s50["noise"] = s50.run_id.map(noise)
        s50["margin"] = s50.limit_mg - s50.error_mg.abs()
        p = s50[s50["pass"]]
        print(f"   50 mg passes: {len(p)}; margin > 2*noise: {int((p.margin > 2 * p.noise).sum())};"
              f" margin < 1*noise: {int((p.margin < p.noise).sum())}")
    print("rest scatter (robust SD) max over those runs:", Ns.rest_rsd.max(), " | max |first reading|:",
          Ns.rest_max_abs.max())

    C = pd.DataFrame(protoC)
    C.to_csv(os.path.join(OUT, "protocolC_raw.csv"), index=False)


if __name__ == "__main__":
    main()
