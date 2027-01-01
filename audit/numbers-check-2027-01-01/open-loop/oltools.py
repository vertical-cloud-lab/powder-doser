"""Shared loaders for the open-loop audit (protocols A-F).

Reads the rawest committed record of each battery run:
  * raw_serial_<powder>.log  (CSV/POLL/META lines emitted by the Pico firmware), or,
    for the three runs with no raw log, the run_<powder>.json document
    (trials + polls arrays written by the capture script).
Tilts in the raw records are servo settings; tube tilt = servo / 2 (2:1 gear).
Nothing here reads paper/ or any analysis output.
"""
import glob
import json
import os

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
BATTERY = os.path.join(ROOT, "data", "battery")

V1 = ["block", "tilt_deg", "phase", "trial", "action", "rpm", "before_g",
      "after_g", "delta_g", "flag", "t_ms"]
V2X = ["sigma_g", "drift_g", "shock_g", "retries", "quality"]
POLLC = ["block", "tilt_deg", "rpm", "t_ms", "grams", "stable"]


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load_run(folder):
    """Return dict(name, powder, source, trials[list of dict], polls[list], lines[str])."""
    name = os.path.basename(folder)
    raws = glob.glob(os.path.join(folder, "raw_serial_*.log"))
    out = {"name": name, "folder": folder, "trials": [], "polls": [], "lines": []}
    js = glob.glob(os.path.join(folder, "run_*.json"))
    meta = json.load(open(js[0])) if js else {}
    out["json"] = meta
    out["powder"] = meta.get("powder_id") or name.split("_", 1)[1]
    if raws and any(l.startswith("CSV,") for l in open(raws[0], errors="replace")):
        out["source"] = os.path.relpath(raws[0], ROOT)
        lines = open(raws[0], errors="replace").read().splitlines()
        out["lines"] = lines
        for ln in lines:
            if ln.startswith("CSV,"):
                p = ln.split(",")[1:]
                cols = V1 + (V2X if len(p) > len(V1) else [])
                d = dict(zip(cols, p))
                for k in ("tilt_deg", "rpm", "before_g", "after_g", "delta_g", "t_ms", "action"):
                    d[k + "_num"] = _f(d.get(k))
                out["trials"].append(d)
            elif ln.startswith("POLL,"):
                p = ln.split(",")[1:]
                d = dict(zip(POLLC, p))
                out["polls"].append({"block": d["block"], "tilt_deg": float(d["tilt_deg"]),
                                     "rpm": float(d["rpm"]), "t_ms": float(d["t_ms"]),
                                     "grams": float(d["grams"]), "stable": d["stable"]})
    elif meta.get("trials"):
        out["source"] = os.path.relpath(js[0], ROOT) + " (trials/polls arrays; no raw serial log committed)"
        for t in meta["trials"]:
            d = {k: ("" if v is None else str(v)) for k, v in t.items()}
            for k in ("tilt_deg", "rpm", "before_g", "after_g", "delta_g", "t_ms", "action"):
                d[k + "_num"] = _f(t.get(k))
            out["trials"].append(d)
        for p in meta.get("polls", []):
            out["polls"].append({"block": p.get("block"), "tilt_deg": float(p.get("tilt_deg")),
                                 "rpm": float(p.get("rpm")), "t_ms": float(p.get("t_ms")),
                                 "grams": float(p.get("grams")), "stable": p.get("stable")})
    else:
        out["source"] = None
    return out


def all_runs():
    runs = []
    for f in sorted(glob.glob(os.path.join(BATTERY, "2026*"))):
        r = load_run(f)
        if r["source"]:
            runs.append(r)
    return runs


def sel(run, block, phase=None, servo_tilt=None):
    out = []
    for t in run["trials"]:
        if t["block"] != block:
            continue
        if phase is not None and t["phase"] != phase:
            continue
        if servo_tilt is not None and abs(t["tilt_deg_num"] - servo_tilt) > 1e-6:
            continue
        out.append(t)
    return out


def stats(vals_g):
    """mean, SD (ddof=1), SEM, CV% of a list of grams -> returned in mg."""
    v = np.asarray(vals_g, float) * 1000.0
    n = len(v)
    m = v.mean()
    sd = v.std(ddof=1) if n > 1 else float("nan")
    se = sd / np.sqrt(n) if n > 1 else float("nan")
    cv = 100 * sd / m if m != 0 else float("nan")
    return {"n": n, "mean": m, "sd": sd, "sem": se, "cv": cv,
            "min": v.min(), "max": v.max(), "resolved": bool(m > 2 * se)}


# Round-1 run per powder used for the open-loop comparison.  Chosen from the
# run JSON qc fields (valid_for_cross_powder_comparison) and the paper's
# stated rule ("the newest run that passed screening"); fumed silica is the
# paper's stated exception.  Salt is resolved empirically in recompute.py.
ROUND1 = {
    "alsi10mg": "20260821T151337Z_alsi10mg",
    "silicon-110-200": "20260820T214823Z_silicon-110-200",
    "sodium-sulfate": "20260820T192224Z_sodium-sulfate",
    "calcium-lactate": "20260805T200002Z_calcium-lactate",
    "barium-chloride": "20260821T170712Z_barium-chloride",
    "xanthan-gum": "20260806T140254Z_xanthan-gum",
    "salt": None,  # candidates below
    "carboxymethyl-cellulose": "20260805T215252Z_carboxymethyl-cellulose",
    "white-rice-flour": "20260804T211422Z_white-rice-flour",
    "sodium-alginate": "20260805T145725Z_sodium-alginate",
    "brown-rice-flour": "20260805T185305Z_brown-rice-flour",
    "silicon-325": "20260821T161838Z_silicon-325",
    "fumed-silica": "20260821T182705Z_fumed-silica",
}
SALT_CANDIDATES = ["20260806T145120Z_salt", "20260812T215154Z_salt", "20260821T192031Z_salt"]
