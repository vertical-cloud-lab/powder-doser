#!/usr/bin/env python
"""Independent recomputation of the balance-noise numbers (audit, 2027-01-01).

Run from the repository root:
    python audit/numbers-check-2027-01-01/balance-noise/recompute_noise.py

Reads only committed raw records:
  * data/battery/<run>/raw_serial_<id>.log  (verbatim serial stream)
  * data/battery/<run>/trials_<id>.csv      (written by the capture script; used
    only for the runs that have no raw serial log)
  * paper/figures/data/doses_all.csv        (ONLY for the dose_valid flag, which is
    a screening judgement; masses/errors are re-read from the raw DOSE lines)
Writes nothing into paper/ or data/; prints tables and writes CSVs next to this file.
"""
import csv
import glob
import os
import re
import statistics as st

import numpy as np
import pandas as pd

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "audit", "numbers-check-2027-01-01", "balance-noise")
BAT = os.path.join(ROOT, "data", "battery")


def robust_sd(x):
    x = np.asarray(x, float)
    if len(x) == 0:
        return np.nan
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def raw_log(run_dir):
    f = sorted(glob.glob(os.path.join(run_dir, "raw_serial_*.log")))
    return f[0] if f else None


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return [ln.rstrip("\r\n").rstrip("\r") for ln in fh]


# ---------------------------------------------------------------------------
# Part 1 -- protocol A (bench noise) and protocol B (static hold), round 1
# ---------------------------------------------------------------------------
def protocol_rows(run_dir, block):
    """Return list of dicts with before/after/delta for CSV,<block> rows."""
    f = raw_log(run_dir)
    rows = []
    if f:
        for ln in read_lines(f):
            if ln.startswith("CSV,{},".format(block)):
                p = ln.split(",")
                rows.append(dict(tilt=float(p[2]), trial=int(p[4]),
                                 before=float(p[7]), after=float(p[8]),
                                 delta=float(p[9]),
                                 quality=p[16] if len(p) > 16 else "",
                                 source=os.path.relpath(f, ROOT)))
        return rows
    t = sorted(glob.glob(os.path.join(run_dir, "trials_*.csv")))
    if t:
        df = pd.read_csv(t[0])
        df = df[df.block == block]
        for _, r in df.iterrows():
            rows.append(dict(tilt=float(r.tilt_deg), trial=int(r.trial),
                             before=float(r.before_g), after=float(r.after_g),
                             delta=float(r.delta_g),
                             quality=r.get("quality", ""),
                             source=os.path.relpath(t[0], ROOT) + " (no raw log)"))
    return rows


def part1():
    runs = sorted(d for d in glob.glob(os.path.join(BAT, "202608*")) if os.path.isdir(d))
    out = []
    for d in runs:
        rid = os.path.basename(d)
        a = protocol_rows(d, "A")
        b = protocol_rows(d, "B")
        rec = dict(run=rid, n_A=len(a))
        if a:
            after = np.array([r["after"] for r in a]) * 1000
            delta = np.array([r["delta"] for r in a]) * 1000
            nine = np.concatenate([[a[0]["before"] * 1000], after])
            rec.update(
                spread_8_after_mg=round(after.max() - after.min(), 1),
                spread_9_incl_first_mg=round(nine.max() - nine.min(), 1),
                range_deltas_mg=round(delta.max() - delta.min(), 1),
                max_abs_delta_mg=round(np.abs(delta).max(), 1),
                sd_deltas_mg=round(np.std(delta, ddof=1), 1),
                sd_8_after_mg=round(np.std(after, ddof=1), 1),
                source_A=a[0]["source"])
        rec["n_B"] = len(b)
        if b:
            rec["B_deltas_mg"] = ";".join("{:.1f}".format(r["delta"] * 1000) for r in b)
            rec["B_all_zero"] = all(abs(r["delta"]) < 1e-9 for r in b)
        out.append(rec)
    df = pd.DataFrame(out)
    df.to_csv(os.path.join(OUT, "bench_noise_protocolA_B.csv"), index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print("\n=== Part 1: protocol A / B, runs dated 4-21 Aug 2026 ===")
    print(df.drop(columns=["source_A"]).to_string())
    return df


# ---------------------------------------------------------------------------
# Part 2 -- closed-loop dose parsing (protocols G and H)
# ---------------------------------------------------------------------------
RE_DOSE_START = re.compile(r"^\[dose\] three-phase dose to (-?[\d.]+) g")
RE_TARED = re.compile(r"^\[dose\] tared: baseline ([-+]?[\d.]+) mg \(subtracted\), drift ([-+]?[\d.]+) mg/min, read noise ([-+]?[\d.]+) mg")
RE_P1 = re.compile(r"^=== phase 1/3 'bulk' (start: |skipped \()\s*(-?[\d.]+) g to go")
RE_CYC = re.compile(r"^\[phase (\d) (bulk|fine|tap)\] (?:cycle|poll) (\d+)(?: \(unstable\))?: mass (-?[\d.]+) / (-?[\d.]+) g")
RE_NUDGE = re.compile(r"^\[phase 3 tap\] lip empty; nudging")
RE_PH_START = re.compile(r"^=== phase (\d)/3 '(\w+)' start: (-?[\d.]+) g to go")
RE_PH_END = re.compile(r"^=== phase (\d)/3 '(\w+)' end \((\d+) cycles\): mass (-?[\d.]+) /")


def parse_doses(path):
    doses = []
    cur = None
    block = None
    for ln in read_lines(path):
        if ln.startswith("[battery] block "):
            block = ln.split()[-1]
        m = RE_DOSE_START.match(ln)
        if m:
            cur = dict(target_g=float(m.group(1)), block=block, tared=None,
                       first_to_go=None, fine=[], tap=[], tap_nudge_before=[],
                       fine_end=None, tap_start_to_go=None, dose_line=None)
            pending_nudge = False
            continue
        if cur is None:
            continue
        m = RE_TARED.match(ln)
        if m:
            cur["tared"] = tuple(float(x) for x in m.groups())
            continue
        m = RE_P1.match(ln)
        if m and cur["first_to_go"] is None:
            cur["first_to_go"] = float(m.group(2))
            continue
        if RE_NUDGE.match(ln):
            pending_nudge = True
            continue
        m = RE_CYC.match(ln)
        if m:
            ph = m.group(2)
            mass = float(m.group(4))
            if ph == "fine":
                cur["fine"].append(mass)
            elif ph == "tap":
                cur["tap"].append(mass)
                cur["tap_nudge_before"].append(pending_nudge)
                pending_nudge = False
            continue
        m = RE_PH_END.match(ln)
        if m and m.group(2) == "fine":
            cur["fine_end"] = float(m.group(4))
            continue
        m = RE_PH_START.match(ln)
        if m and m.group(2) == "tap":
            cur["tap_start_to_go"] = float(m.group(3))
            continue
        if ln.startswith("DOSE,"):
            p = ln.split(",")
            cur["dose_line"] = p
            cur["n"] = int(p[1])
            cur["target_g"] = float(p[2])
            cur["dispensed_g"] = float(p[3])
            cur["error_g"] = float(p[4])
            cur["status"] = p[5]
            cur["proto"] = p[11] if len(p) > 11 else "G"
            doses.append(cur)
            cur = None
    return doses


def tap_diffs(dose, skip_nudge=False):
    t = dose["tap"]
    out = []
    for i in range(1, len(t)):
        if skip_nudge and dose["tap_nudge_before"][i]:
            continue
        out.append((t[i] - t[i - 1]) * 1000)
    return out


def part2():
    valid = pd.read_csv(os.path.join(ROOT, "paper/figures/data/doses_all.csv"))
    runs = sorted(d for d in glob.glob(os.path.join(BAT, "2026*")) if os.path.isdir(d))
    rows = []
    per_dose = []
    for d in runs:
        rid = os.path.basename(d)
        f = raw_log(d)
        if not f:
            continue
        doses = parse_doses(f)
        if not doses:
            continue
        diffs = []
        diffs_nn = []
        fine_diffs = []
        first = []
        lower_shift = []
        n_tap_doses = 0
        for ds in doses:
            td = tap_diffs(ds)
            if ds["tap"]:
                n_tap_doses += 1
            diffs += td
            diffs_nn += tap_diffs(ds, skip_nudge=True)
            fd = [(ds["fine"][i] - ds["fine"][i - 1]) * 1000 for i in range(1, len(ds["fine"]))]
            fine_diffs += fd
            if ds["first_to_go"] is not None:
                first.append((ds["target_g"] - ds["first_to_go"]) * 1000)
            if ds["tap"] and ds["fine"]:
                lower_shift.append((ds["tap"][0] - ds["fine"][-1]) * 1000)
            per_dose.append(dict(run=rid, proto=ds.get("proto"), n=ds.get("n"),
                                 target_mg=round(ds["target_g"] * 1000, 1),
                                 delivered_mg=round(ds["dispensed_g"] * 1000, 1),
                                 error_mg=round(ds["error_g"] * 1000, 1),
                                 status=ds["status"],
                                 first_reading_mg=(round((ds["target_g"] - ds["first_to_go"]) * 1000, 1)
                                                   if ds["first_to_go"] is not None else None),
                                 n_tap_readings=len(ds["tap"]),
                                 n_fine_readings=len(ds["fine"]),
                                 tared=ds["tared"]))
        rnd = "1" if rid < "20260901" else "2"
        rows.append(dict(run=rid, round=rnd, n_doses=len(doses),
                         n_doses_with_tap=n_tap_doses,
                         n_tap_diffs=len(diffs),
                         tap_robust_sd_mg=round(robust_sd(diffs), 2) if diffs else None,
                         tap_robust_sd_no_nudge_mg=round(robust_sd(diffs_nn), 2) if diffs_nn else None,
                         tap_plain_sd_mg=round(np.std(diffs, ddof=1), 2) if len(diffs) > 1 else None,
                         tap_median_diff_mg=round(float(np.median(diffs)), 2) if diffs else None,
                         n_fine_diffs=len(fine_diffs),
                         fine_robust_sd_mg=round(robust_sd(fine_diffs), 2) if fine_diffs else None,
                         n_first=len(first),
                         first_reading_robust_sd_mg=round(robust_sd(first), 2) if first else None,
                         first_reading_max_abs_mg=round(max(abs(x) for x in first), 1) if first else None,
                         first_readings_mg=";".join("{:.1f}".format(x) for x in first),
                         n_lower=len(lower_shift),
                         median_abs_first_tap_minus_last_fine_mg=(round(float(np.median(np.abs(lower_shift))), 1)
                                                                   if lower_shift else None)))
    df = pd.DataFrame(rows)
    pdd = pd.DataFrame(per_dose)
    df.to_csv(os.path.join(OUT, "post_actuation_noise_recomputed.csv"), index=False)
    pdd.to_csv(os.path.join(OUT, "doses_parsed_from_raw.csv"), index=False)
    print("\n=== Part 2: post-actuation noise per run (raw serial logs) ===")
    print(df.drop(columns=["first_readings_mg"]).to_string())
    return df, pdd, valid


# ---------------------------------------------------------------------------
# Part 3 -- pass/fail calls of valid 50/200 mg doses vs their run's noise
# ---------------------------------------------------------------------------
def part3(noise_df, pdd, valid):
    v = valid[(valid.protocol == "H") & (valid.dose_valid == True)].copy()  # noqa: E712
    noise = noise_df.set_index("run")
    res = []
    for _, r in v.iterrows():
        run = r.run_id
        # raw error for this dose (match by run, target and dose_n)
        cand = pdd[(pdd.run == run) & (pdd.proto == "H") & (pdd.n == r.dose_n)
                   & (abs(pdd.target_mg - r.target_mg) < 0.5)]
        err_raw = float(cand.error_mg.iloc[0]) if len(cand) else np.nan
        err = err_raw if not np.isnan(err_raw) else float(r.error_mg)
        lim = 5.0 if r.target_mg < 100 else 10.0
        if run in noise.index:
            nz = noise.loc[run, "tap_robust_sd_mg"]
            if nz is None or (isinstance(nz, float) and np.isnan(nz)):
                nz = noise.loc[run, "fine_robust_sd_mg"]
        else:
            nz = np.nan
        margin = lim - abs(err)
        passed = abs(err) <= lim
        if abs(margin) > 2 * nz:
            call = "robust"
        elif abs(margin) > nz:
            call = "marginal"
        else:
            call = "not resolvable"
        res.append(dict(run=run, target_mg=r.target_mg, dose_n=r.dose_n,
                        error_mg_raw=err_raw, error_mg_csv=r.error_mg,
                        limit_mg=lim, passed=passed, noise_mg=nz,
                        margin_mg=round(margin, 2), call=call))
    rd = pd.DataFrame(res)
    rd.to_csv(os.path.join(OUT, "pass_fail_calls_recomputed.csv"), index=False)
    print("\n=== Part 3: pass/fail calls (valid H doses) ===")
    tab = rd.groupby(["target_mg", "passed", "call"]).size().unstack(fill_value=0)
    print(tab)
    print("n per group:\n", rd.groupby(["target_mg", "passed"]).size())
    mism = rd[np.abs(rd.error_mg_raw - rd.error_mg_csv) > 0.05]
    if len(mism):
        print("\nDoses whose raw DOSE-line error differs from doses_all.csv:")
        print(mism.to_string())
    return rd


if __name__ == "__main__":
    p1 = part1()
    nd, pdd, valid = part2()
    part3(nd, pdd, valid)
