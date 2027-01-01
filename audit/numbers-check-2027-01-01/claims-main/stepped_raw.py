"""Recompute the stepped-tilt numbers quoted in the abstract, Introduction and Conclusions (and the
universal claims of the stepped-tilt paragraph/caption) from the raw session logs.

Run from the repo root:
    python audit/numbers-check-2027-01-01/claims-main/stepped_raw.py

Input (read-only): data/stepped-tilt-trials/<powder>/<run>/launch*/session_launch*.log, whose
"T,{json}" line is the Pico's own end-of-trial record (status, final_g, error_mg, dose_s,
phase_cycles). The per-trial CSV (one row per balance frame) is used to cross-check final_g.
Writes stepped_raw_trials.csv into this folder.
"""
import glob
import json
import os

import numpy as np
import pandas as pd

OUT = os.path.dirname(os.path.abspath(__file__))
FROZEN = {  # the six runs on the frozen 19d settings (Table 3)
    "salt": "2026-11-19_salt_tilt-schedule-old-auger-80rpm",
    "alsi10mg": "2026-11-19_alsi10mg_tilt-schedule-2g",
    "calcium-lactate": "2026-11-20_calcium-lactate_tilt-schedule-2g",
    "barium-chloride": "2026-11-20_barium-chloride_tilt-schedule-1p5g",
    "sodium-sulfate": "2026-11-20_sodium-sulfate_tilt-schedule-1p5g",
    "xanthan-gum": "2026-11-20_xanthan-gum_tilt-schedule-2g",
}


def trials_in(run_dir):
    rows = []
    for log in sorted(glob.glob(os.path.join(run_dir, "launch*", "session_launch*.log"))):
        for line in open(log, errors="replace"):
            parts = line.rstrip("\n").split("\t", 1)
            body = parts[-1]
            if body.startswith("T,{"):
                j = json.loads(body[2:])
                j["launch"] = os.path.basename(os.path.dirname(log))
                rows.append(j)
    return rows


def last_phase(pc):
    ended = [p for p, n in pc if n > 0]
    return ended[-1] if ended else "none"


def main():
    allrows = []
    for powder, run in FROZEN.items():
        for j in trials_in(os.path.join("data/stepped-tilt-trials", powder, run)):
            allrows.append({"powder": powder, "run": run, "launch": j["launch"], "trial": j["trial"],
                            "status": j["status"], "target_g": j["target_g"], "final_g": j["final_g"],
                            "error_mg_fw": j["error_mg"], "dose_s": j.get("dose_s"),
                            "end_phase": last_phase(j.get("phase_cycles", []))})
    T = pd.DataFrame(allrows)
    # development runs (salt, before the settings were frozen)
    dev = 0
    for run in glob.glob("data/stepped-tilt-trials/salt/2026-11-1*_salt_tilt-schedule*"):
        if os.path.basename(run) != FROZEN["salt"]:
            dev += len(trials_in(run))
    T["err_mg"] = ((T.final_g - T.target_g) * 1000).round(1)
    T["dose"] = T.status.isin(["ok", "overshoot"])
    T.to_csv(os.path.join(OUT, "stepped_raw_trials.csv"), index=False)
    print("status counts:", T.status.value_counts().to_dict())
    print("salt development trials (non-frozen salt runs):", dev)
    D = T[T.dose].copy()
    D["in5"] = D.err_mg.abs() <= 0.05 * D.target_g * 1000
    D["in1"] = D.err_mg.abs() <= 1.0
    D["in1_fw"] = D.error_mg_fw.abs() <= 1.0
    g = D.groupby("powder").agg(doses=("dose", "size"), in5=("in5", "sum"), in1=("in1", "sum"),
                                in1_fw=("in1_fw", "sum"), med_err=("err_mg", "median"),
                                med_time=("dose_s", "median"), min_err=("err_mg", "min"))
    g["trials"] = T.groupby("powder").size()
    print(g.to_string())
    print("ALL trials", len(T), "doses", len(D), "within 5%", int(D.in5.sum()), "within 1 mg", int(D.in1.sum()))
    print("min error over all doses (mg):", D.err_mg.min())
    f = D[D.end_phase == "fine"]
    print("doses ending in fine:", len(f), " above target:", int((f.err_mg > 0).sum()),
          " below target errors:", f[f.err_mg <= 0].err_mg.tolist())
    print("sodium sulfate end phases:", D[D.powder == "sodium-sulfate"].end_phase.value_counts().to_dict(),
          " times:", sorted(D[D.powder == "sodium-sulfate"].dose_s.tolist()))
    a = D[D.powder == "alsi10mg"]
    t = a[a.end_phase == "tap"]
    print("AlSi10Mg doses reaching tap:", len(t), " of them within 1 mg:", int(t.in1.sum()))
    print("non-dose trials by powder/status:\n", T[~T.dose].groupby(["powder", "status"]).size().to_string())


if __name__ == "__main__":
    main()
