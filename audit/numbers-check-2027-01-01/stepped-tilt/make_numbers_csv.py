#!/usr/bin/env python3
"""Build numbers.csv for the stepped-tilt audit from the raw session logs.

Run from the repo root:
    python audit/numbers-check-2027-01-01/stepped-tilt/make_numbers_csv.py

It first runs recompute_stepped_tilt.py (raw Pico session logs -> one row per
trial, trials_recomputed.csv), then computes every per-powder quantity the
paper states and writes one row per number/claim to numbers.csv.  Only
committed files under data/stepped-tilt-trials/ are read for the recomputed
values; paper values are typed in from paper/main.tex and paper/si.tex
(commit c51837e).  The figure-axis check also reads paper/v2/steppedtilt.tex
and the protocol-C order check reads paper/v2/tables/table_powders.tex.
"""
import csv
import glob
import json
import math
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import recompute_stepped_tilt as rc  # noqa: E402

D = "data/stepped-tilt-trials/"
LOGS = {
    "salt": D + "salt/2026-11-19_salt_tilt-schedule-old-auger-80rpm/launch1_2143Z/session_launch1.log",
    "alsi10mg": D + "alsi10mg/2026-11-19_alsi10mg_tilt-schedule-2g/launch{1_2243Z,2_0208Z}/session_launch*.log",
    "calcium-lactate": D + "calcium-lactate/2026-11-20_calcium-lactate_tilt-schedule-2g/launch1_0305Z/session_launch1.log",
    "barium-chloride": D + "barium-chloride/2026-11-20_barium-chloride_tilt-schedule-1p5g/launch{1_1735Z,2_1741Z}/session_launch*.log",
    "sodium-sulfate": D + "sodium-sulfate/2026-11-20_sodium-sulfate_tilt-schedule-1p5g/launch1_1804Z/session_launch1.log",
    "xanthan-gum": D + "xanthan-gum/2026-11-20_xanthan-gum_tilt-schedule-2g/launch1_1859Z/session_launch1.log",
}
ALL_FROZEN = D + "{salt/*80rpm,alsi10mg/*,calcium-lactate/*,barium-chloride/*,sodium-sulfate/*,xanthan-gum/*}/launch*/session_launch*.log"
DEV = D + "salt/2026-11-1{8,9}_salt_tilt-schedule{,-50-30deg,-new-auger,-bulk-taps}/launch*/session_launch*.log"
MDEF = ("dose = controller status ok|overshoot ('[dose] done' L line); error = upper median of the last 8 "
        "post-roll poll frames (S lines) minus the '[dose] baseline' bracket, minus target")
NAME = {"alsi10mg": "AlSi10Mg", "sodium-sulfate": "Sodium sulfate", "calcium-lactate": "Calcium lactate",
        "barium-chloride": "Barium chloride", "xanthan-gum": "Xanthan gum", "salt": "NaCl"}


def num(x):
    return None if x in ("", None) or (isinstance(x, float) and math.isnan(x)) else float(x)


def load_trials():
    rc.main()
    with open(os.path.join(HERE, "trials_recomputed.csv")) as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["frozen"] = r["frozen"] == "True"
        r["trial"] = int(r["trial"])
        for k in ("target_g", "error_mg", "time_s", "controller_g", "final_g", "fine_afterflow_mg",
                  "bulk_afterflow_mg", "bulk_rate_trailing2s_gps", "fine_rate_trailing2s_gps",
                  "error_next_base_mg", "zero_deg_minus_final_mg", "frame_rate_hz", "bulk_m_stop_g",
                  "bulk_settled_g", "auger_rev"):
            r[k] = num(r[k])
        r["dose"] = r["status"] in ("ok", "overshoot")
    return rows


def stats(rows, p):
    g = [r for r in rows if r["frozen"] and r["powder"] == p]
    dz = [r for r in g if r["dose"]]
    out = {"trials": len(g), "doses": len(dz), "target": g[0]["target_g"]}
    e = [r["error_mg"] for r in dz]
    lim = 50.0 * out["target"]
    out["w5"] = sum(abs(x) <= lim for x in e)
    out["w1"] = sum(abs(x) <= 1.0 for x in e)
    out["med"] = st.median(e) if e else None
    out["mean"] = st.mean(e) if e else None
    out["sd"] = st.stdev(e) if len(e) > 1 else None
    t = [r["time_s"] for r in dz]
    out["medt"] = st.median(t) if t else None
    out["tmin"] = min(t) if t else None
    out["tmax"] = max(t) if t else None
    for ph in ("bulk", "fine", "tap"):
        out["end_" + ph] = sum(r["ended_phase"] == ph for r in dz)
    fa = [r["fine_afterflow_mg"] for r in dz if r["fine_afterflow_mg"] is not None]
    out["fine_af"] = st.median(fa) if fa else None
    br = [r["bulk_rate_trailing2s_gps"] for r in dz if r["bulk_rate_trailing2s_gps"] is not None]
    out["bulk_rate"] = st.median(br) if br else None
    ratio_f = [r["fine_afterflow_mg"] / 1000 / r["fine_rate_trailing2s_gps"] for r in dz
               if r["fine_afterflow_mg"] is not None and (r["fine_rate_trailing2s_gps"] or 0) > 0]
    ratio_b = [r["bulk_afterflow_mg"] / 1000 / r["bulk_rate_trailing2s_gps"] for r in dz
               if r["bulk_afterflow_mg"] is not None and (r["bulk_rate_trailing2s_gps"] or 0) > 0]
    out["ratio_f"] = st.median(ratio_f) if ratio_f else None
    out["ratio_b"] = st.median(ratio_b) if ratio_b else None
    out["nondose"] = [(r["trial"], r["status"], r["controller_g"]) for r in g if not r["dose"]]
    tap = [r for r in dz if r["ended_phase"] == "tap"]
    out["tap_n"] = len(tap)
    out["tap_w1"] = sum(abs(r["error_mg"]) <= 1 for r in tap)
    out["tap_med"] = st.median([r["error_mg"] for r in tap]) if tap else None
    return out


def barium_revs():
    tot_trials = 0.0
    prime = probe = 0.0
    for lg in glob.glob(os.path.join(ROOT, D, "barium-chloride/*/launch*/session_launch*.log")):
        for line in open(lg):
            m = re.search(r"\[dose\] done: DoseResult\(.*?; ([\d.]+) auger rev", line)
            if m:
                tot_trials += float(m.group(1))
            if "\tPRIME," in line:
                prime += json.loads(line.split("\tPRIME,", 1)[1])["revs"]
            if "\tSTEP," in line:
                probe += json.loads(line.split("\tSTEP,", 1)[1])["revs"]
    return tot_trials, prime, probe


def tap_gain_median(rows, p):
    g = []
    for r in rows:
        if r["frozen"] and r["powder"] == p and r["dose"] and r["tap_gains_mg"]:
            g += [float(x) for x in r["tap_gains_mg"].split()]
    return st.median(g), len(g)


def bulk_tap_interval_ms():
    """Mean interval between cadence taps while the bulk auger spins (frozen runs)."""
    iv = []
    for lg in glob.glob(os.path.join(ROOT, D, "*/*/launch*/session_launch*.log")):
        if not any(k in lg for k in ("80rpm", "alsi10mg/", "calcium-lactate/", "sodium-sulfate/",
                                     "xanthan-gum/", "barium-chloride/")):
            continue
        stage = None
        last = None
        for line in open(lg):
            if "\tE," not in line:
                continue
            parts = line.split("\t", 1)[1].strip().split(",", 3)
            if len(parts) < 4 or not parts[2].lstrip("-").isdigit():
                continue
            t, msg = int(parts[2]), parts[3]
            if msg.startswith("stage ") and " start " in msg:
                stage, last = msg.split()[1], None
            elif msg.startswith("stage ") and msg.endswith(" end") or msg.startswith("auger halt"):
                stage, last = None, None
            elif msg.startswith("tap x1") and stage == "bulk":
                if last is not None:
                    iv.append(t - last)
                last = t
    return st.mean(iv), len(iv)


def dev_per_angle():
    """18 Nov brim-full tube, launch 2 trial 1: mass gained at each bulk angle."""
    lg = glob.glob(os.path.join(ROOT, D, "salt/2026-11-18_salt_tilt-schedule/launch2_0655Z/session_launch2.log"))[0]
    meta, trials, _ = rc.parse_log(lg)
    tr = trials[0]
    base = [float(m.split()[2]) for _, m in tr["L"] if m.startswith("[dose] baseline")][0]
    seg = {}
    for s in tr["S"]:
        if s["stage"] == "bulk" and s["g"] is not None:
            seg.setdefault(s["tilt"], []).append(s["g"] - base)
    # gain at each angle = last frame at this angle minus last frame at the previous one
    out, prev = {}, 0.0
    for k, v in seg.items():
        out[k] = round(1000 * (v[-1] - prev))
        prev = v[-1]
    return out


def main():
    rows = load_trials()
    P = ["alsi10mg", "sodium-sulfate", "calcium-lactate", "barium-chloride", "xanthan-gum", "salt"]
    S = {p: stats(rows, p) for p in P}
    frozen = [r for r in rows if r["frozen"]]
    dz = [r for r in frozen if r["dose"]]
    dev = [r for r in rows if not r["frozen"]]
    fine_end = [r for r in dz if r["ended_phase"] == "fine"]
    fine_above = sum(r["error_mg"] > 0 for r in fine_end)
    fine_below1 = sum(-1 <= r["error_mg"] < 0 for r in fine_end)
    w5_all = sum(abs(r["error_mg"]) <= 50 * r["target_g"] for r in dz)
    w1_all = sum(abs(r["error_mg"]) <= 1 for r in dz)
    min_err = min(r["error_mg"] for r in dz)
    tap_all = [r for r in dz if r["ended_phase"] == "tap"]
    out1 = [r for r in dz if abs(r["error_mg"]) > 1]
    share_afterflow = sum(r["error_mg"] for r in out1 if r["ended_phase"] != "tap") / sum(r["error_mg"] for r in out1)
    tg_med, tg_n = tap_gain_median(rows, "alsi10mg")
    br_trials, br_prime, br_probe = barium_revs()
    fr = [r["frame_rate_hz"] for r in frozen if r["frame_rate_hz"]]
    tap_iv, tap_n = bulk_tap_interval_ms()
    na = [r for r in dz if r["powder"] == "sodium-sulfate"]
    na_w1 = [r for r in na if abs(r["error_mg"]) <= 1]
    na_off = [r["zero_deg_minus_final_mg"] for r in na if r["zero_deg_minus_final_mg"] is not None]
    others_rate = [S[p]["bulk_rate"] for p in ("alsi10mg", "calcium-lactate", "xanthan-gum", "salt")]
    fine_af = {p: S[p]["fine_af"] for p in ("alsi10mg", "calcium-lactate", "xanthan-gum", "salt")}
    dev_angle = dev_per_angle()
    salt_tr = sorted([r for r in frozen if r["powder"] == "salt"], key=lambda r: r["trial"])
    salt_run = 0
    for r in salt_tr:
        if r["dose"]:
            salt_run += 1
        else:
            break
    with open(os.path.join(ROOT, "paper/v2/steppedtilt.tex")) as fh:
        tex = fh.read()
    xmin = float(re.search(r"xmin=(-?[\d.]+), xmax=2.48", tex).group(1))
    xmin_mg = -(10 ** (-xmin) - 1)

    R = []

    def add(doc, line, text, qty, pv, rv, status, src, method, notes=""):
        R.append([doc, line, text, qty, pv, rv, status, src, method, notes])

    f1 = lambda x: "{:+.1f}".format(x)
    # ---------------- Table tbl:stepped (main.tex 353-360) ----------------
    tline = {"alsi10mg": 353, "sodium-sulfate": 354, "calcium-lactate": 355, "barium-chloride": 356,
             "xanthan-gum": 357, "salt": 358}
    paper_tbl = {
        "alsi10mg": ("2 g", 26, 20, 20, 11, "+0.7", "+7.6", "13.6", "47"),
        "sodium-sulfate": ("1.5 g", 23, 23, 12, 1, "+65.5", "+90", "74", "12"),
        "calcium-lactate": ("2 g", 18, 18, 14, 1, "+46.5", "+48", "43", "24"),
        "barium-chloride": ("1.5 g", 4, 0, None, None, None, None, None, None),
        "xanthan-gum": ("2 g", 18, 18, 18, 3, "+5.0", "+17.4", "23.5", "62"),
        "salt": ("1 g", 27, 24, 23, 3, "+7.3", "+15.6", "17.4", "27"),
    }
    for p in P:
        s = S[p]
        pt = paper_tbl[p]
        line = tline[p]
        src = LOGS[p]
        nm = NAME[p]
        add("main.tex", line, f"{nm} row: Target", f"{nm} target", pt[0], f"{s['target']:g} g", "match", src,
            "M,target_g line of each session log")
        add("main.tex", line, f"{nm} row: Trials", f"{nm} trials (frozen settings)", pt[1], s["trials"], "match",
            src, "TRIAL_START lines (incl. AlSi10Mg trial 26, ended by OL with no T record)")
        add("main.tex", line, f"{nm} row: Doses", f"{nm} completed doses", pt[2], s["doses"], "match", src, MDEF,
            "non-doses: " + "; ".join(f"t{t} {stt} ({c} g)" for t, stt, c in s["nondose"]) if s["nondose"] else "")
        if p == "barium-chloride":
            continue
        add("main.tex", line, f"{nm} row: Within ±5%", f"{nm} doses within ±5%", pt[3], s["w5"], "match", src,
            MDEF + "; |error| <= 0.05*target", "")
        note_w1 = ""
        st_w1 = "match"
        if p == "sodium-sulfate":
            r3 = na_w1[0]
            note_w1 = (f"the one dose is trial {r3['trial']}: {r3['error_mg']:+.1f} mg at the post-roll reading, taken with the plate "
                       f"still at 40 deg; the controller itself read {1000*(r3['controller_g']-r3['target_g']):+.1f} mg (status "
                       f"{r3['status']}) and the next trial's 0-deg baseline gives {r3['error_next_base_mg']:+.1f} mg. Reading at 40 deg "
                       f"is {-max(na_off):.1f} to {-min(na_off):.1f} mg high vs 0 deg (22 sodium sulfate trials). "
                       "Count is right by the paper's definition but rests on a tilt offset; 0 by the controller's band.")
        add("main.tex", line, f"{nm} row: Within ±1 mg", f"{nm} doses within ±1 mg", pt[4], s["w1"], st_w1, src,
            MDEF + "; |error| <= 1.0 mg", note_w1)
        med_status = "match"
        med_note = ""
        if p == "salt":
            med_status = "rounding"
            med_note = "exact median 7.35 mg (mean of 7.3 and 7.4); printf of the float gives 7.3, the data README says +7.4"
        if p == "calcium-lactate":
            med_status = "match"
            med_note = "exact median 46.45 mg; printf of the float gives 46.5 (46.45 is stored as 46.4500000000000028)"
        add("main.tex", line, f"{nm} row: Median error", f"{nm} median error (mg)", pt[5], f"{s['med']:+.2f}",
            med_status, src, MDEF + "; median over doses", med_note)
        add("main.tex", line, f"{nm} row: Mean of error", f"{nm} mean error (mg)", pt[6], f"{s['mean']:+.2f}",
            "match", src, MDEF + "; arithmetic mean over doses")
        add("main.tex", line, f"{nm} row: SD of error", f"{nm} SD of error (mg)", pt[7], f"{s['sd']:.2f}",
            "match", src, MDEF + "; sample SD (n-1)", "")
        add("main.tex", line, f"{nm} row: Median time", f"{nm} median time per dose (s)", pt[8], f"{s['medt']:.2f}",
            "match", src, "t('[dose] done') - t('[dose] three-phase dose to') on the Pico ms clock, median over doses",
            "time includes the ~3.3 s baseline bracket + first read before the auger starts")
    add("main.tex", 360, "All row: 116 trials", "all trials, frozen", 116, len(frozen), "match", ALL_FROZEN, "count")
    add("main.tex", 360, "All row: 103 doses", "all doses, frozen", 103, len(dz), "match", ALL_FROZEN, MDEF)
    add("main.tex", 360, "All row: 87 within ±5%", "all doses within ±5%", 87, w5_all, "match", ALL_FROZEN, MDEF)
    add("main.tex", 360, "All row: 19 within ±1 mg", "all doses within ±1 mg", 19, w1_all, "match", ALL_FROZEN, MDEF,
        "18 if the sodium sulfate trial 3 reading at 40 deg is replaced by the controller's own reading or the 0-deg baseline")
    # ---------------- table caption ----------------
    add("main.tex", 347, "A dose is a trial that reached its target; trials that did not were priming trials while powder reached the outlet, trials after the tube ran dry, one balance overload, and barium chloride",
        "exclusion categories", "priming; ran dry; 1 OL; BaCl2",
        "AlSi10Mg t1,t21 priming (1.7, 1.3 mg); AlSi10Mg t18-20 and salt t25-27 ran dry (t18 stalled at 1.352 g, t25 at 0.781 g); AlSi10Mg t26 OL; BaCl2 4 stalled (<6 mg)",
        "match", ALL_FROZEN, "status + delivered mass per non-dose trial; SUMMARY stop_reason", "")
    add("main.tex", 347, "barium chloride, which had caked in its tube", "cause of BaCl2 failure", "caked",
        "not observed in the Nov record (BaCl2 README: 'needs someone at the bench' to check whether it sits caked or bridged)",
        "untraceable", LOGS["barium-chloride"] + " + its README",
        "search of the Nov run folder for any observation of caking",
        "only evidence is Sept round 2 (paper/figures/data/runs_all.csv: 'caked hygroscopic BaCl2 ... after ~3 weeks loaded', not cleared); whether the Nov tube was the same fill is not recorded")
    add("main.tex", 347, "±1 mg is the controller's own stopping band", "tap-phase tolerance", "±1 mg", "0.001 g (M,thresholds 0.25/0.025/0.001)",
        "match", ALL_FROZEN, "M lines")
    # ---------------- figure caption ----------------
    add("main.tex", 369, "87 of 103 doses on five powders landed within ±5%", "doses within ±5%", "87/103, 5 powders",
        f"{w5_all}/{len(dz)}, {len(set(r['powder'] for r in dz))} powders", "match", ALL_FROZEN, MDEF)
    add("main.tex", 369, "AlSi10Mg was the most accurate: all 20 of its 2 g doses within ±5%, 11 within ±1 mg", "AlSi10Mg accuracy",
        "20/20, 11", f"{S['alsi10mg']['w5']}/{S['alsi10mg']['doses']}, {S['alsi10mg']['w1']}", "match", LOGS["alsi10mg"], MDEF,
        "best ±1 mg share (55%) and lowest median error; xanthan gum also 18/18 within ±5%")
    add("main.tex", 369, "on a symmetric logarithmic axis that is linear within ±1 mg", "figure x-axis transform", "linear within ±1 mg",
        "x = sign(e)*log10(1+|e|) (tidy.awk; steppedtilt.tex): slope 0.434/mg at 0 and 0.217/mg at 1 mg, not linear",
        "overstatement", "paper/v2/steppedtilt.tex; paper/v2/data/stepped_tilt/tidy.awk", "read the plotted transform",
        "wording only; 'that is nearly linear near zero' or use a true symlog")
    add("main.tex", 369, "every dose was above -1 mg, so the lower limits are off the axis", "minimum error", "> -1 mg",
        f"{min_err:+.1f} mg (AlSi10Mg t7); axis xmin = {xmin_mg:+.1f} mg", "match", ALL_FROZEN, MDEF,
        "sodium sulfate t3 would be -2.0 mg at 0 deg (next baseline); see the ±1 mg note")
    add("main.tex", 369, "Rows are ordered by mass per revolution in protocol C (fastest at the top)", "row order",
        "AlSi10Mg, Na2SO4, Ca lactate, BaCl2, xanthan, NaCl",
        "231 > 208 > 198 > 185 > 161 > 146 mg/rev at 22.5 deg (paper/v2/tables/table_powders.tex)", "not-checked",
        "paper/v2/tables/table_powders.tex", "order checked against the paper's own protocol-C table only",
        "protocol-C raw data are outside this audit's scope")
    add("main.tex", 369, "Every sodium sulfate dose ended in the bulk phase, in 11--13 s", "Na2SO4 end phase and time",
        "23/23 bulk; 11-13 s", f"{S['sodium-sulfate']['end_bulk']}/23 bulk; {S['sodium-sulfate']['tmin']:.1f}-{S['sodium-sulfate']['tmax']:.1f} s",
        "match", LOGS["sodium-sulfate"], "stage start events; dose time as above")
    na_stop = [r["bulk_m_stop_g"] for r in na]
    add("main.tex", 369, "because powder still in flight when the auger stopped carried it past the target", "Na2SO4 cause",
        "in-flight powder", f"last bulk poll before halt {min(na_stop):.3f}-{max(na_stop):.3f} g (all < 1.5 g); median {S['sodium-sulfate']['bulk_rate']:.3f} g/s; "
        f"median {st.median([r['bulk_afterflow_mg'] for r in na]):.0f} mg landed in the 0.8 s settle", "match", LOGS["sodium-sulfate"],
        "controller poll masses before 'auger halt' vs settled bracket")
    # ---------------- main.tex 373 ----------------
    add("main.tex", 373, "87 of the 103 doses finished within ±5%", "doses within ±5%", "87/103", f"{w5_all}/{len(dz)}", "match", ALL_FROZEN, MDEF)
    a = S["alsi10mg"]
    add("main.tex", 373, "AlSi10Mg ... did best: all 20 ... within ±5%, 11 ... within ±1 mg band, median error of +0.7 mg and a median time of 47 s",
        "AlSi10Mg summary", "20, 11, +0.7 mg, 47 s", f"{a['w5']}, {a['w1']}, {a['med']:+.1f} mg, {a['medt']:.1f} s", "match", LOGS["alsi10mg"], MDEF)
    add("main.tex", 373, "Xanthan gum landed all 18 doses within ±5% and salt 23 of 24", "xanthan, salt within ±5%", "18/18; 23/24",
        f"{S['xanthan-gum']['w5']}/{S['xanthan-gum']['doses']}; {S['salt']['w5']}/{S['salt']['doses']}", "match",
        LOGS["xanthan-gum"] + "; " + LOGS["salt"], MDEF, "salt miss = t22, +58.3 mg (fine-ended)")
    tapw = {p: (S[p]["tap_w1"], S[p]["tap_n"], S[p]["tap_med"]) for p in ("alsi10mg", "calcium-lactate", "xanthan-gum", "salt")}
    add("main.tex", 373, "The doses that ended in the tap phase were accurate", "tap-ended accuracy, all powders", "accurate",
        "; ".join(f"{NAME[p]} {w}/{n} within ±1 mg (median {m:+.1f} mg)" for p, (w, n, m) in tapw.items()) +
        f"; all {len(tap_all)} tap-ended doses within ±5%", "overstatement", ALL_FROZEN, MDEF + "; grouped by phase the dose ended in",
        "holds for AlSi10Mg; only 4 of the other 26 tap-ended doses were within ±1 mg (salt 0/10: its tap cycle added a median 5 mg); 5 of the 19 ±1 mg doses ended in the fine phase")
    add("main.tex", 373, "for AlSi10Mg, 9 of the 11 that reached it finished within ±1 mg", "AlSi10Mg tap-ended within ±1 mg", "9 of 11",
        f"{tapw['alsi10mg'][0]} of {tapw['alsi10mg'][1]}", "match", LOGS["alsi10mg"], MDEF, "misses: t4 +2.3 mg, t16 +5.2 mg")
    add("main.tex", 373, "against a median of 1.7 mg added per tap cycle", "AlSi10Mg median gain per tap cycle", "1.7 mg",
        f"{tg_med:.1f} mg (n={tg_n} cycles)", "match", LOGS["alsi10mg"], "'[phase 3 tap] cycle N: ... +X g this cycle' L lines, doses only")
    add("main.tex", 373, "Almost all the remaining error was overshoot from powder that kept falling after the auger stopped", "source of remaining error",
        "almost all", f"{len(out1)}/{len(out1)} doses outside ±1 mg were overshoots; {100*share_afterflow:.1f}% of their summed error from bulk/fine-ended doses; all 16 ±5% misses bulk/fine-ended",
        "match", ALL_FROZEN, "sum of error by end phase", "24 of the 84 are tap-phase overshoots (median +5 mg), small in mass")
    add("main.tex", 373, "The fine phase stopped the auger 20 mg before its hand-over point", "fine anticipation", "20 mg",
        "anticipation 0.02 g; halt threshold 0.0450 g to go", "match", ALL_FROZEN, "M,fine and L 'halt threshold' lines")
    add("main.tex", 373, "a median of 28--40 mg still landed afterwards", "median fine afterflow per powder", "28-40 mg",
        ", ".join(f"{NAME[p]} {v:.1f}" for p, v in fine_af.items()) + " mg", "match", ALL_FROZEN,
        "settled bracket after 1.5 s minus last fine poll before 'auger halt'; median over doses")
    add("main.tex", 373, "43 doses ended in the fine phase, 41 of them above the target and the other two within 1 mg below it",
        "fine-ended doses", "43; 41 above; 2 within 1 mg below", f"{len(fine_end)}; {fine_above} above; {fine_below1} within 1 mg below (AlSi10Mg t22 -0.6, t24 -0.1)",
        "match", ALL_FROZEN, MDEF)
    add("main.tex", 373, "Sodium sulfate, which fed about three times faster than the others in the bulk phase (0.36 against 0.09--0.17 g s-1)",
        "bulk feed rate at halt", "0.36 vs 0.09-0.17 g/s; about 3x",
        f"{S['sodium-sulfate']['bulk_rate']:.3f} vs {min(others_rate):.3f}-{max(others_rate):.3f} g/s; ratio {S['sodium-sulfate']['bulk_rate']/max(others_rate):.1f}-{S['sodium-sulfate']['bulk_rate']/min(others_rate):.1f}x",
        "match", ALL_FROZEN, "least-squares slope of the bulk polls in the last 2 s before the halt; median over doses",
        "mean bulk rate (first poll to halt) would give 0.30 vs 0.09-0.15 g/s")
    add("main.tex", 373, "ended every dose in the bulk phase itself and overshot by a median of 66 mg", "Na2SO4 median error", "66 mg",
        f"{S['sodium-sulfate']['med']:.1f} mg", "match", LOGS["sodium-sulfate"], MDEF, "65.5 rounded half up")
    add("main.tex", 373, "Calcium lactate overshot by a median of 47 mg", "Ca lactate median error", "47 mg",
        f"{S['calcium-lactate']['med']:.2f} mg", "rounding", LOGS["calcium-lactate"], MDEF,
        "46.45 rounds to 46; 47 comes from re-rounding the table's 46.5")
    add("main.tex", 373, "Barium chloride, which had absorbed moisture and caked in its tube", "BaCl2 cause", "absorbed moisture and caked",
        "cause not examined in Nov; README lists caked/bridged/plugged outlet/fill as open questions", "untraceable",
        LOGS["barium-chloride"] + " + README", "record search", "Sept round-2 record says caked hygroscopic column, not cleared; link to Nov not recorded")
    add("main.tex", 373, "delivered nothing in about 113 revolutions", "BaCl2 revolutions", "about 113",
        f"{br_trials + br_prime + br_probe:.1f} = {br_trials:.1f} in the 4 trials + {br_prime:.1f} priming spin + {br_probe:.1f} flow probe",
        "match", LOGS["barium-chloride"], "'[dose] done ... auger rev' + PRIME revs + STEP revs",
        "only 54.7 rev were in the 4 trials; final_g 2.1-5.6 mg includes the 3-5 mg tilt offset")
    add("main.tex", 373, "powder still in flight is roughly proportional to the flow rate when the auger stops (0.8--0.9 s of flow for salt and AlSi10Mg)",
        "afterflow / rate at halt", "0.8-0.9 s",
        f"fine: AlSi10Mg {S['alsi10mg']['ratio_f']:.2f}, salt {S['salt']['ratio_f']:.2f} s; bulk: AlSi10Mg {S['alsi10mg']['ratio_b']:.2f}, salt {S['salt']['ratio_b']:.2f} s",
        "match", LOGS["alsi10mg"] + "; " + LOGS["salt"], "median over doses of afterflow / trailing-2 s rate",
        f"other powders differ: xanthan fine {S['xanthan-gum']['ratio_f']:.2f} s, Na2SO4 bulk {S['sodium-sulfate']['ratio_b']:.2f} s")
    add("main.tex", 373, "the state of the tube matters as much as the settings: the tube that plugged at 60 deg when filled to the brim on 18 November fed 24 doses in a row the next day, with taps in the bulk phase and a faster auger, until it ran dry",
        "salt tube-state claim", "24 in a row; state matters as much as settings",
        f"{salt_run} doses in a row then dry (facts match); but settings and tube handling changed together", "overstatement",
        LOGS["salt"] + "; salt/2026-11-18_salt_tilt-schedule/launch*/", "compare runs",
        "the run's own README: 'Several things changed since 11-18: the taps, the speed, and the tube being taken off and put back on ... It may also have been refilled; no refill was logged. This run can't separate these.'")
    # ---------------- main.tex 343 ----------------
    add("main.tex", 343, "up to 27 trials (24 completed doses) per powder", "max trials/doses per powder", "27 (24)",
        f"{max(S[p]['trials'] for p in P)} ({max(S[p]['doses'] for p in P)}) (salt)", "match", LOGS["salt"], "count")
    add("main.tex", 343, "18--20 November 2026", "dates", "18-20 Nov 2026", "LAUNCH_UTC 2026-11-18T06:45 to 2026-11-20T18:59", "match", DEV + "; " + ALL_FROZEN, "LAUNCH_UTC header lines")
    add("main.tex", 343, "The bulk phase turned the auger at 80 rpm with a solenoid tap every 300 ms", "bulk rpm, tap period", "80 rpm; 300 ms",
        f"M,bulk rpm 80.0, cadence 60 ms per 300 ms; measured mean bulk tap interval {tap_iv:.0f} ms (n={tap_n})", "match", ALL_FROZEN,
        "M lines; E 'tap x1' intervals during bulk", "commanded value; the poll loop makes the real interval ~10% longer")
    add("main.tex", 343, "stepped the tilt down from 60 deg through 55, 50, and 45 to 40 deg in equal mass bands", "bulk tilt schedule",
        "60/55/50/45/40, equal bands", "tilts 60/55/50/45/40; bulk_band_g 0.15/0.25/0.35 = (target-0.25)/5", "match", ALL_FROZEN, "M lines")
    add("main.tex", 343, "The fine phase turned the auger steadily at 25 rpm with the tube at 30 deg, again with taps", "fine settings", "25 rpm, 30 deg, taps",
        "M,fine tilt 30.0 rpm 25.0 continuous cadence-taps", "match", ALL_FROZEN, "M lines")
    add("main.tex", 343, "the controller's tap phase aimed to finish each dose within ±1 mg", "tap tolerance", "±1 mg", "0.001 g", "match", ALL_FROZEN, "M,thresholds")
    add("main.tex", 343, "developed on salt over 17 trials", "development trials", 17, len(dev), "match", DEV, "TRIAL_START lines in the 8 dev launches")
    add("main.tex", 343, "a tube filled to the brim plugged at the steepest tilts and a newly printed tube fed poorly", "dev outcome", "plugged; fed poorly",
        "18a: 0 mg in 2 trials at 60 deg; new tube: 167 mg slug then 1.7, 56, 0.5 mg", "match", DEV, "per-trial controller mass")
    add("main.tex", 343, "frozen for six powders: 116 trials and 103 completed doses", "frozen trials/doses", "6; 116; 103",
        f"{len(P)}; {len(frozen)}; {len(dz)}", "match", ALL_FROZEN, MDEF)
    # ---------------- abstract / intro / conclusions ----------------
    add("main.tex", 145, "all 20 completed 2 g doses of AlSi10Mg landed within ±5%, 11 of them within ±1 mg", "AlSi10Mg accuracy", "20/20; 11",
        f"{a['w5']}/{a['doses']}; {a['w1']}", "match", LOGS["alsi10mg"], MDEF)
    add("main.tex", 182, "report 103 repeated doses (116 trials) with a revised procedure", "doses/trials", "103 (116)", f"{len(dz)} ({len(frozen)})", "match", ALL_FROZEN, MDEF)
    add("main.tex", 427, "landed 87 of 103 repeated doses within ±5%, including all 20 of 2 g on AlSi10Mg, 11 of them within ±1 mg", "summary",
        "87/103; 20; 11", f"{w5_all}/{len(dz)}; {a['w5']}; {a['w1']}", "match", ALL_FROZEN, MDEF)
    # ---------------- main.tex 418 (Experimental) ----------------
    add("main.tex", 418, "80 rpm with one 60 ms tap every 300 ms ... 60, 55, 50, 45, and 40 deg, one step per equal mass band or after 3 s without flow, until 0.25 g remained",
        "bulk settings", "as stated", "M,bulk; bulk_no_flow_step 0.002 g within 3.0 s; thresholds 0.25", "match", ALL_FROZEN, "M lines")
    add("main.tex", 418, "fine phase ... 30 deg ... 25 rpm with the same taps, stopping 20 mg before the hand-over at 25 mg to go", "fine settings", "as stated",
        "tilt 30, 25 rpm, cadence taps, anticipation 0.02, threshold 0.025", "match", ALL_FROZEN, "M lines")
    add("main.tex", 418, "tap phase ... 0 deg: one tap and a 15 deg auger turn per cycle, a 1.5 s settle, and a 5 deg nudge after three cycles without gain, until within ±1 mg",
        "tap settings", "as stated", "phase3: angle 0, taps_per_cycle 1, rotation_deg 15, settle 1500 ms, stall_nudge 5, max_stall_cycles 3, max_nudges 10, tol 0.001", "match", ALL_FROZEN, "M,phase3 JSON")
    add("main.tex", 418, "A trial stalled after 8 s without a 2 mg gain", "stall rule", "8 s / 2 mg",
        "bulk: 10 x 800 ms = 8 s / 2 mg; fine: 5 x 1.5 s = 7.5 s / 0.5 mg (3 trials stalled on it, incl. salt t25); tap: 10 nudges", "overstatement",
        ALL_FROZEN, "M,phase1/phase2/phase3 JSON; 'no powder flow for X s' L lines", "wording only: the quoted rule is the bulk phase's")
    add("main.tex", 418, "The balance was logged at about 9--10 readings per second", "frame rate", "9-10 /s",
        f"{min(fr):.1f}-{max(fr):.1f} /s, median {st.median(fr):.1f} (116 frozen trials); only 7% of trials reach 9.0", "mismatch",
        ALL_FROZEN + " and trial_NN_*.csv", "(frames-1)/duration per trial", "minor; 'about 9 readings per second' or '8-9'")
    add("main.tex", 418, "A run stopped itself after two failed trials in a row, at a cap on the mass in the beaker, or on a balance overload", "stop rules",
        "3 rules", "SUMMARY stop_reason: '2 failed trials in a row' (salt, AlSi10Mg L1, BaCl2 x2), 'cup cap' (Ca lactate, Na2SO4, xanthan), 'balance overload (OL)' (AlSi10Mg L2)",
        "match", ALL_FROZEN, "SUMMARY lines", "'failed' counts only trials that delivered < half the target")
    # ---------------- SI ----------------
    add("si.tex", 174, "on the stepped-tilt procedure 23 of 24 did, in a median of 27 s", "salt within ±5%, median time", "23/24; 27 s",
        f"{S['salt']['w5']}/{S['salt']['doses']}; {S['salt']['medt']:.1f} s", "match", LOGS["salt"], MDEF)
    add("si.tex", 381, "a median of 27 s for 1 g of salt and 47 s for 2 g of AlSi10Mg, with a ±1 mg band", "median times", "27 s; 47 s",
        f"{S['salt']['medt']:.1f} s; {a['medt']:.1f} s", "match", LOGS["salt"] + "; " + LOGS["alsi10mg"], "dose time as above")
    add("si.tex", 447, "2 g of AlSi10Mg: all 20 completed doses within ±5%, 11 within ±1 mg", "AlSi10Mg accuracy", "20; 11",
        f"{a['w5']}; {a['w1']}", "match", LOGS["alsi10mg"], MDEF)
    add("si.tex", 806, "ran up to 27 closed-loop trials (24 completed doses) per powder, unattended", "max trials/doses", "27 (24)",
        f"{S['salt']['trials']} ({S['salt']['doses']})", "match", LOGS["salt"], "count", "'unattended' per run READMEs ('run with nobody at the bench')")
    add("si.tex", 810, "logged the balance at about 9--10 readings per second, one CSV file per trial", "frame rate; files", "9-10 /s; 1 CSV per trial",
        f"{min(fr):.1f}-{max(fr):.1f} /s (median {st.median(fr):.1f}); 133 trial CSVs for 133 trials", "mismatch", ALL_FROZEN, "(frames-1)/duration",
        "minor; same as main.tex 418")
    add("si.tex", 813, "Bulk: auger at 80 rpm with one 60 ms solenoid tap every 300 ms; the tube starts at 60 deg and steps down through 55, 50, 45, and 40 deg",
        "bulk settings", "as stated", "M,bulk line identical in all 8 frozen launches", "match", ALL_FROZEN, "M lines")
    add("si.tex", 815, "one step per equal band of mass (0.15 g for a 1 g target, 0.35 g for 2 g) or after 3 s without flow at an angle, until 0.25 g remains",
        "band widths", "0.15; 0.35 g", "M,bulk_band_g 0.1500 (1 g), 0.3500 (2 g), 0.2500 (1.5 g)", "match", ALL_FROZEN, "M lines")
    add("si.tex", 817, "Fine: tube at 30 deg, auger turning steadily at 25 rpm with the same taps, stopped 20 mg before the hand-over at 25 mg to go",
        "fine settings", "as stated", "as stated", "match", ALL_FROZEN, "M lines")
    add("si.tex", 818, "Tap: stock tap phase at 0 deg (one tap and a 15 deg auger turn per cycle, a 1.5 s settle, and a 5 deg nudge after three cycles without gain, up to ten), finishing within ±1 mg",
        "tap settings", "as stated", "as stated", "match", ALL_FROZEN, "M,phase3 JSON")
    add("si.tex", 821, "A trial stalled after 8 s without a 2 mg gain.", "stall rule", "8 s / 2 mg", "bulk only; fine 7.5 s / 0.5 mg", "overstatement",
        ALL_FROZEN, "M,phase JSON", "wording only")
    add("si.tex", 821, "A run stopped itself after two failed trials in a row, at a cap on the mass in the beaker, or on a balance overload.", "stop rules", "3", "3 (SUMMARY lines)", "match", ALL_FROZEN, "SUMMARY lines")
    add("si.tex", 823, "Targets were 1 g (NaCl), 1.5 g (sodium sulfate and barium chloride), and 2 g (AlSi10Mg, calcium lactate, and xanthan gum)", "targets",
        "1/1.5/2 g", "M,target_g 1.0 salt; 1.5 Na2SO4, BaCl2; 2.0 AlSi10Mg, Ca lactate, xanthan", "match", ALL_FROZEN, "M lines")
    add("si.tex", 824, "only the target and what scales with it (the tilt bands, the stall margins, and the beaker cap) changed between powders", "what changed",
        "target, bands, stall margins, cup cap",
        "all stage settings identical; differences: target_g, bulk_band_g, failed_in_a_row threshold (0.5/0.75/1.0 g), cup_cap_g (45/62.5/24/38), session_budget_s (110/100/45/90/75/24 min), first_trial/prime_extra",
        "overstatement", ALL_FROZEN, "diff of all M lines between the 8 frozen launches",
        "wording only: the session time budget and the extra-priming-trial rule also changed; 'stall margins' is the low-delivery threshold of the stop rule, not the 8 s stall rule; no effect on any dose")
    add("si.tex", 828, "17 trials on salt changed them step by step", "dev trials", 17, len(dev), "match", DEV, "count", "none completed: 16 stalled, 1 timeout")
    add("si.tex", 829, "With a tube filled to the brim, the salt plugged at 60--40 deg and the auger turned without delivering.", "brim-full outcome",
        "nothing delivered at 60-40 deg", f"3 of 4 trials ~0 mg; 18b trial 1 delivered 0.568 g: per angle {dev_angle} mg", "overstatement",
        D + "salt/2026-11-18_salt_tilt-schedule/launch2_0655Z/session_launch2.log", "S frames in bulk grouped by commanded tilt",
        "main.tex 343/373 say 'plugged at the steepest tilts / at 60 deg', which is accurate")
    add("si.tex", 830, "Bulk angles of 50--30 deg, and then a newly printed tube, fed very little.", "dev outcome", "very little",
        "18c: 0.0-0.2 mg in 4 trials; new tube (19a): 167 mg slug, then 1.7, 56, 0.5 mg", "match", DEV, "per-trial final mass")
    add("si.tex", 832, "Adding the summer tap rate to the bulk phase got the salt moving", "19b outcome", "moving",
        "19b: 0.755 and 0.759 g at the bulk exit (then fine stalls); 19c: 0.846, 0.289, 0.000 g", "match", DEV, "controller mass")
    add("si.tex", 833, "raising the bulk speed from 55 to 80 rpm on the original, partly emptied tube gave the frozen settings", "19d change",
        "55 -> 80 rpm; partly emptied", "M,bulk rpm 55.0 (18a-19c) -> 80.0 (19d); fill state of the tube not recorded", "untraceable",
        DEV + "; " + LOGS["salt"], "M lines; READMEs", "the 80 rpm README says the tube 'may also have been refilled; no refill was logged'; only about 1.6 g left it on 18 Nov by the logs, yet it ran dry after about 26 g")
    add("si.tex", 834, "The same tube then delivered 24 doses of 1 g in a row before it ran dry.", "salt doses in a row", 24, salt_run, "match", LOGS["salt"], "status sequence")
    add("si.tex", 835, "the settings meant the same thing in both; the salt in the tube (how full, how packed, and how caked it was) had changed", "cause of Nov stalls",
        "interpretation", "flow per rev lower in Nov at the same angles (why-stalls analysis); fill, packing and caking were not measured", "untraceable",
        D + "salt/2026-11-19_why-stalls/", "read the analysis README", "interpretation, not a measurement")
    add("si.tex", 842, "a median of 28--40 mg for the four powders that reached that phase", "fine afterflow", "28-40 mg",
        ", ".join(f"{NAME[p]} {v:.1f}" for p, v in fine_af.items()), "match", ALL_FROZEN, "as main.tex 373")
    add("si.tex", 843, "43 doses ended in the fine phase, 41 of them above the target and the other two within 1 mg below it", "fine-ended", "43; 41; 2",
        f"{len(fine_end)}; {fine_above}; {fine_below1}", "match", ALL_FROZEN, MDEF)
    add("si.tex", 845, "The doses that reached the tap phase were the accurate ones: for AlSi10Mg, 9 of the 11 finished within ±1 mg.", "tap-ended accuracy",
        "the accurate ones; 9 of 11", f"AlSi10Mg 9/11; other powders 4/26; 5 of 19 ±1 mg doses were fine-ended", "overstatement", ALL_FROZEN, MDEF, "see main.tex 373")
    add("si.tex", 846, "Every sodium sulfate dose ended in the bulk phase, which fed 0.36 g s-1 against 0.09--0.17 g s-1 for the others.", "bulk rate",
        "0.36; 0.09-0.17", f"{S['sodium-sulfate']['bulk_rate']:.3f}; {min(others_rate):.3f}-{max(others_rate):.3f}", "match", ALL_FROZEN, "trailing-2 s slope at the bulk halt")
    add("si.tex", 848, "trials.csv (all 133 trials), summary.csv, and byte-identical copies of the per-launch summaries from the run folders, which also hold every per-trial balance record",
        "data package", "133; byte-identical", "trials.csv 133 rows; 16/16 raw/*.csv byte-identical to data/stepped-tilt-trials/*/trials_summary.csv; 133 trial CSVs", "match",
        "paper/v2/data/stepped_tilt/", "cmp; row counts")
    add("si.tex", 851, "build.sh there rebuilds the main-text figure and table with gawk and pdflatex", "rebuild claim", "figure and table",
        "awk steps re-run in a clean export reproduce trials.csv, summary.csv, plot_doses.csv byte-for-byte; the main-text table is typed in main.tex (values rounded by hand), not written by build.sh; pdflatex step not run (not installed)",
        "overstatement", "paper/v2/data/stepped_tilt/build.sh", "ran tidy.awk/summary.awk in /tmp", "wording only: 'rebuilds the figure and the numbers in the table'")
    add("si.tex", 857, "Development trials on salt (17, none completed) are not included.", "dev trials", "17, none completed",
        f"{len(dev)}, {sum(r['dose'] for r in dev)} completed", "match", DEV, "status")
    siline = {"alsi10mg": 864, "sodium-sulfate": 865, "calcium-lactate": 866, "barium-chloride": 867, "xanthan-gum": 868, "salt": 869}
    si_tbl = {"alsi10mg": (26, 20, 0, 9, 11), "sodium-sulfate": (23, 23, 23, 0, 0), "calcium-lactate": (18, 18, 0, 12, 6),
              "barium-chloride": (4, 0, None, None, None), "xanthan-gum": (18, 18, 0, 8, 10), "salt": (27, 24, 0, 14, 10)}
    for p in P:
        s = S[p]
        pv = si_tbl[p]
        rv = (s["trials"], s["doses"], s["end_bulk"], s["end_fine"], s["end_tap"])
        ok = all(x is None or x == y for x, y in zip(pv, rv))
        add("si.tex", siline[p], f"{NAME[p]} row: Trials, Doses, Ended in bulk/fine/tap",
            f"{NAME[p]} trials/doses/end phase", "/".join("--" if x is None else str(x) for x in pv),
            "/".join(str(x) for x in rv), "match" if ok else "mismatch", LOGS[p], "stage start events before '[dose] done'")
    add("si.tex", 864, "Two priming trials while powder reached the outlet (one per launch), three as the tube ran dry, one balance overload", "AlSi10Mg non-doses",
        "2 + 3 + 1", "t1 (1.7 mg), t21 (1.3 mg) priming; t18 (stalled at 1.352 g), t19, t20 (<1 mg) dry; t26 OL", "match", LOGS["alsi10mg"], "status, controller mass, HARD CAP event")
    add("si.tex", 865, "None; stopped at the beaker cap (sodium sulfate, calcium lactate, xanthan gum)", "stop reasons", "cup cap",
        "SUMMARY stop_reason 'cup cap: 36.546 / 36.869 / 36.313 g in the cup'", "match", ALL_FROZEN, "SUMMARY lines")
    add("si.tex", 867, "Nothing left the tube in about 113 revolutions; the powder had caked", "BaCl2", "113 rev; caked",
        f"{br_trials + br_prime + br_probe:.1f} rev incl. priming spin and probe; caking not observed in Nov", "untraceable",
        LOGS["barium-chloride"], "as main.tex 373", "the revolution count matches; the cause is inferred")
    add("si.tex", 869, "Three as the tube ran dry (NaCl)", "salt non-doses", 3, "t25 stalled at 0.781 g; t26, t27 < 1 mg", "match", LOGS["salt"], "status, controller mass")

    SUGGEST = {
        ("main.tex", 373, "tap-ended accuracy, all powders"): "EFFECT: wording only. SUGGEST: 'Doses that ended in the tap phase were the most accurate (all 37 within ±5%); for AlSi10Mg, whose tap cycle added a median of 1.7 mg, 9 of 11 finished within ±1 mg, but salt's tap cycle added about 5 mg and none of its 10 tap-ended doses did.'",
        ("si.tex", 845, "tap-ended accuracy"): "EFFECT: wording only. SUGGEST: as main.tex 373 ('the most accurate', and say the ±1 mg result is AlSi10Mg's).",
        ("main.tex", 373, "salt tube-state claim"): "EFFECT: side remark, no number changes. SUGGEST: '...fed 24 doses in a row the next day, after the tube had been off the doser and with taps in the bulk phase and a faster auger; these runs cannot separate the state of the tube from the settings.'",
        ("si.tex", 833, "19d change"): "SUGGEST: drop 'partly emptied' or say the tube's fill was not recorded.",
        ("main.tex", 373, "BaCl2 cause"): "SUGGEST: 'Barium chloride, which had caked in its tube in September, delivered nothing in about 113 revolutions (including a priming spin and a flow probe); the tube was not inspected.'",
        ("main.tex", 347, "cause of BaCl2 failure"): "SUGGEST: '...and barium chloride, which delivered nothing' (cause not observed).",
        ("main.tex", 418, "frame rate"): "SUGGEST: 'about 9 readings per second' (or '8-9').",
        ("si.tex", 810, "frame rate; files"): "SUGGEST: 'about 9 readings per second'.",
        ("main.tex", 373, "Ca lactate median error"): "SUGGEST: 'a median of 46 mg'.",
        ("main.tex", 358, "NaCl median error (mg)"): "either +7.3 or +7.4 is defensible; paper and data README disagree; the table's one-decimal medians mix rounding rules (46.45 -> 46.5 but 7.35 -> 7.3) because gawk printf rounds the binary float.",
        ("si.tex", 829, "brim-full outcome"): "SUGGEST: 'the salt plugged at 60° and the auger delivered little or nothing'.",
        ("main.tex", 418, "stall rule"): "SUGGEST: '...after 8 s without a 2 mg gain in the bulk phase (7.5 s without 0.5 mg in the fine phase)'.",
        ("si.tex", 821, "stall rule"): "SUGGEST: as main.tex 418.",
        ("si.tex", 824, "what changed"): "SUGGEST: 'only the target, what scales with it (the tilt bands and the low-delivery threshold of the stop rule), and the run limits (beaker cap and time budget) changed'.",
        ("main.tex", 369, "figure x-axis transform"): "SUGGEST: '...a signed log10(1 + |error|/mg) axis'.",
        ("si.tex", 851, "rebuild claim"): "SUGGEST: 'rebuilds the main-text figure and the numbers in its table'.",
        ("main.tex", 354, "Sodium sulfate doses within ±1 mg"): "SUGGEST: state that final masses are read at the last phase's tilt (40 deg for bulk-ended doses), or read them at 0 deg; then sodium sulfate has 0 and the total 18.",
    }
    for r in R:
        k = (r[0], r[1], r[3])
        if k in SUGGEST:
            r[9] = (r[9] + " | " if r[9] else "") + SUGGEST[k]

    with open(os.path.join(HERE, "numbers.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "doc", "line", "paper_text", "quantity", "paper_value", "recomputed_value", "status",
                    "rawest_source", "method", "notes"])
        for i, r in enumerate(R, 1):
            w.writerow([f"ST{i:03d}"] + r)
    counts = {}
    for r in R:
        counts[r[6]] = counts.get(r[6], 0) + 1
    print("rows:", len(R), counts)


if __name__ == "__main__":
    main()
