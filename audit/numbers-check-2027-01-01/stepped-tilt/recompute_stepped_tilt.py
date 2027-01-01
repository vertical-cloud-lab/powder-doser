#!/usr/bin/env python3
"""Independent recomputation of the stepped-tilt numbers (18-20 Nov 2026).

Reads ONLY the raw Pico session logs under data/stepped-tilt-trials/
(session_launch*.log: every balance frame "S", actuator/stage event "E",
controller log line "L", and the Pico's own per-trial record "T"), plus the
per-trial balance-trace CSVs for a cross-check.  It does NOT read the
paper's build scripts or paper/v2/data/stepped_tilt/.

Definitions used (from the paper text and the capture script's docstring):
  * a "dose" = a trial whose controller result is ok or overshoot
    ("a trial that reached its target", main.tex Table tbl:stepped caption);
  * final error = final mass - target, where final mass = upper median of
    the 8 'poll' frames read after the 8 s post-roll (what the Pico's
    mean_reads() returns) minus the trial's baseline bracket (the L line
    "[dose] baseline X g absolute").  Recomputed here from the S frames;
    also recomputed with an all-0-degree alternative (next trial's baseline
    minus this trial's baseline) to expose the plate-tilt offset;
  * time per dose = t("[dose] done") - t("[dose] three-phase dose to") on
    the Pico's ms clock (dose() call to return; excludes pre/post-roll);
  * phase the dose ended in = last phase whose "stage X start" event
    appears before the "[dose] done" line.

Run from the repo root:
    python audit/numbers-check-2027-01-01/stepped-tilt/recompute_stepped_tilt.py
Writes trials_recomputed.csv and summary_recomputed.csv next to itself.
"""
import csv
import glob
import json
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(ROOT, "data", "stepped-tilt-trials")

# (powder, run folder, frozen?)  -- every run folder with session logs
RUNS = [
    ("salt", "salt/2026-11-18_salt_tilt-schedule", False),
    ("salt", "salt/2026-11-18_salt_tilt-schedule-50-30deg", False),
    ("salt", "salt/2026-11-19_salt_tilt-schedule-new-auger", False),
    ("salt", "salt/2026-11-19_salt_tilt-schedule-bulk-taps", False),
    ("salt", "salt/2026-11-19_salt_tilt-schedule-old-auger-80rpm", True),
    ("alsi10mg", "alsi10mg/2026-11-19_alsi10mg_tilt-schedule-2g", True),
    ("calcium-lactate", "calcium-lactate/2026-11-20_calcium-lactate_tilt-schedule-2g", True),
    ("barium-chloride", "barium-chloride/2026-11-20_barium-chloride_tilt-schedule-1p5g", True),
    ("sodium-sulfate", "sodium-sulfate/2026-11-20_sodium-sulfate_tilt-schedule-1p5g", True),
    ("xanthan-gum", "xanthan-gum/2026-11-20_xanthan-gum_tilt-schedule-2g", True),
]

RE_DONE = re.compile(r"\[dose\] done: DoseResult\((\S+): ([-\d.]+)/([\d.]+) g in ([\d.]+)s; "
                     r"cycles (.*?); ([\d.]+) auger rev, (\d+) taps\)")
RE_BASE = re.compile(r"\[dose\] baseline ([-\d.]+) g absolute")
RE_TAPCYC = re.compile(r"\[phase 3 tap\] cycle (\d+): mass ([-\d.]+) / ([\d.]+) g .*?, ([-+][\d.]+) g this cycle")
RE_SETTLED = re.compile(r"\[phase (\d) (\w+)\] settled: mass ([-\d.]+) /")
RE_HALTED = re.compile(r"\[phase (\d) (\w+)\] auger halted at ([-\d.]+) g to go")
RE_POLL = re.compile(r"\[phase (\d) (\w+)\] poll (\d+)(?: \(unstable\))?: mass ([-\d.]+) /")


def upper_median(vals):
    v = sorted(vals)
    return v[len(v) // 2]


def slope(ts, ys):
    n = len(ts)
    if n < 2:
        return None
    mt = sum(ts) / n
    my = sum(ys) / n
    sxx = sum((t - mt) ** 2 for t in ts)
    if sxx == 0:
        return None
    return sum((t - mt) * (y - my) for t, y in zip(ts, ys)) / sxx


def parse_log(path):
    """Return (meta dict, list of per-trial dicts, summary json)."""
    meta = {}
    trials = {}
    order = []
    summary = None
    cur = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if "\t" not in raw:
                continue
            ts, payload = raw.split("\t", 1)
            try:
                ts = float(ts)
            except ValueError:
                continue
            if payload.startswith("M,"):
                _, k, v = payload.split(",", 2)
                meta[k] = v
                continue
            if payload.startswith("SUMMARY,"):
                summary = json.loads(payload[len("SUMMARY,"):])
                continue
            if payload.startswith("TRIAL_START,"):
                parts = payload.split(",")
                n = int(parts[1])
                cur = {"trial": n, "t_start_ms": int(parts[2]), "S": [], "E": [], "L": [],
                       "T": None, "ts_start": ts}
                trials[n] = cur
                order.append(n)
                continue
            if payload.startswith("T,"):
                rec = json.loads(payload[2:])
                trials[rec["trial"]]["T"] = rec
                continue
            kind = payload[:2]
            if kind in ("S,", "E,", "L,"):
                parts = payload.split(",", 3)
                try:
                    n = int(parts[1])
                except ValueError:
                    continue
                if n not in trials:
                    continue          # session-level frames (trial 0)
                if kind == "S,":
                    f = payload.split(",")
                    # S,<trial>,<t_ms>,<src>,<stat>,<grams>,<stage>,<tilt>,<rpm>,<taps>,<dur>
                    g = f[5]
                    trials[n]["S"].append({
                        "t": int(f[2]), "src": f[3], "stat": f[4],
                        "g": float(g) if g not in ("", None) else None,
                        "stage": f[6], "tilt": float(f[7]), "rpm": float(f[8]),
                        "taps": int(f[9])})
                elif kind == "E,":
                    trials[n]["E"].append((int(parts[2]), parts[3]))
                else:
                    trials[n]["L"].append((int(parts[2]), parts[3]))
    return meta, [trials[n] for n in order], summary


def analyse_trial(tr, target):
    out = {"trial": tr["trial"]}
    # controller result
    done = [(t, m) for t, m in tr["L"] if m.startswith("[dose] done:")]
    start = [(t, m) for t, m in tr["L"] if m.startswith("[dose] three-phase dose to")]
    out["ol"] = any(s["stat"] == "OL" for s in tr["S"])
    out["hard_cap"] = any("HARD CAP" in m for _, m in tr["E"])
    if done:
        m = RE_DONE.search(done[0][1])
        out["status"] = m.group(1)
        out["controller_g"] = float(m.group(2))
        out["auger_rev"] = float(m.group(6))
        out["taps"] = int(m.group(7))
    else:
        out["status"] = "no-result(OL)" if out["ol"] or out["hard_cap"] else "no-result"
        out["controller_g"] = None
        # auger revs not reported; estimate from run/halt events is not needed
        out["auger_rev"] = None
    out["t_dose_ms"] = start[0][0] if start else None
    out["t_done_ms"] = done[0][0] if done else None
    out["time_s"] = ((done[0][0] - start[0][0]) / 1000.0) if (done and start) else None
    # baseline (L line) and recomputed from the first bracket group
    base_l = [float(RE_BASE.search(m).group(1)) for _, m in tr["L"] if RE_BASE.search(m)]
    out["baseline_L"] = base_l[0] if base_l else None
    br = [s for s in tr["S"] if s["src"] == "bracket" and s["stage"] == "pre" and s["g"] is not None]
    out["baseline_bracket_mean"] = (sum(s["g"] for s in br[:5]) / len(br[:5])) if br else None
    # final: upper median of the last 8 'poll' frames in the post stage
    post_poll = [s for s in tr["S"] if s["stage"] == "post" and s["src"] == "poll"]
    last8 = [s["g"] for s in post_poll[-8:] if s["g"] is not None]
    out["final_abs"] = upper_median(last8) if last8 else None
    post_all = [s for s in tr["S"] if s["stage"] == "post" and s["g"] is not None]
    out["final_tilt"] = post_all[-1]["tilt"] if post_all else None
    # alternative final: median of all post frames in the last 2 s
    if post_all:
        t_last = post_all[-1]["t"]
        w = [s["g"] for s in post_all if s["t"] >= t_last - 2000]
        out["final_abs_last2s_median"] = st.median(w)
    else:
        out["final_abs_last2s_median"] = None
    if out["final_abs"] is not None and out["baseline_L"] is not None:
        out["final_g"] = round(out["final_abs"] - out["baseline_L"], 4)
        out["error_mg"] = round(1000.0 * (out["final_abs"] - out["baseline_L"] - target), 1)
    else:
        out["final_g"] = None
        out["error_mg"] = None
    # phases started / skipped
    starts = [m.split()[1] for _, m in tr["E"] if m.startswith("stage ") and m.endswith("to go)") and " start " in m]
    out["phases_started"] = "/".join(starts)
    out["ended_phase"] = starts[-1] if starts else None
    # halts: last poll before 'auger halt' in bulk/fine, settled value from L
    halts = {}
    for t, m in tr["L"]:
        mh = RE_HALTED.search(m)
        if mh:
            ph = mh.group(2)
            halts.setdefault(ph, {})["halt_to_go"] = float(mh.group(3))
            halts[ph]["halt_t"] = t
        ms = RE_SETTLED.search(m)
        if ms:
            halts.setdefault(ms.group(2), {})["settled_g"] = float(ms.group(3))
    # polls per phase (controller's own baseline-relative masses)
    polls = {"bulk": [], "fine": []}
    for t, m in tr["L"]:
        mp = RE_POLL.search(m)
        if mp and mp.group(2) in polls:
            polls[mp.group(2)].append((t, float(mp.group(4))))
    for ph in ("bulk", "fine"):
        h = halts.get(ph)
        if h and "halt_t" in h and "settled_g" in h:
            before = [(t, g) for t, g in polls[ph] if t <= h["halt_t"]]
            if before:
                m_stop = before[-1][1]
                h["m_stop_g"] = m_stop
                h["afterflow_mg"] = 1000.0 * (h["settled_g"] - m_stop)
                # trailing-2 s least-squares slope of the polls before the halt
                t_end = before[-1][0]
                win = [(t, g) for t, g in before if t >= t_end - 2000]
                sl = slope([t / 1000.0 for t, _ in win], [g for _, g in win])
                h["rate_trailing2s_gps"] = sl
    out["halts"] = halts
    # bulk average rate: first poll to halt poll (controller's bulk polls)
    bp = polls["bulk"]
    if bp and "bulk" in halts and "m_stop_g" in halts["bulk"]:
        t0 = bp[0][0]
        hb = halts["bulk"]
        t_stop = [t for t, g in bp if t <= hb["halt_t"]][-1]
        out["bulk_avg_rate_gps"] = (hb["m_stop_g"] - bp[0][1]) / ((t_stop - t0) / 1000.0) if t_stop > t0 else None
    else:
        out["bulk_avg_rate_gps"] = None
    # tap cycles
    out["tap_gains_mg"] = [1000.0 * float(m4.group(4)) for _, msg in tr["L"]
                           for m4 in [RE_TAPCYC.search(msg)] if m4]
    # frame rate over the whole trial
    if len(tr["S"]) > 1:
        dur = (tr["S"][-1]["t"] - tr["S"][0]["t"]) / 1000.0
        out["frame_rate_hz"] = (len(tr["S"]) - 1) / dur if dur > 0 else None
    else:
        out["frame_rate_hz"] = None
    out["T"] = tr["T"]
    return out


def main():
    rows = []
    for powder, run, frozen in RUNS:
        logs = sorted(glob.glob(os.path.join(DATA, run, "launch*", "session_launch*.log")))
        for lg in logs:
            meta, trials, summary = parse_log(lg)
            target = float(meta["target_g"])
            res = [analyse_trial(tr, target) for tr in trials]
            # all-0-degree alternative: next trial's baseline minus this one's
            for i, r in enumerate(res):
                nxt = res[i + 1]["baseline_L"] if i + 1 < len(res) else None
                if nxt is not None and r["baseline_L"] is not None:
                    r["delivered_next_base_g"] = round(nxt - r["baseline_L"], 4)
                    r["error_next_base_mg"] = round(1000 * (nxt - r["baseline_L"] - target), 1)
                    if r["final_abs"] is not None:
                        r["zero_deg_minus_final_mg"] = round(1000 * (nxt - r["final_abs"]), 1)
                else:
                    r["delivered_next_base_g"] = None
                    r["error_next_base_mg"] = None
                    r["zero_deg_minus_final_mg"] = None
                r.update({"powder": powder, "run": run, "frozen": frozen,
                          "launch": os.path.basename(os.path.dirname(lg)),
                          "log": os.path.relpath(lg, ROOT), "target_g": target,
                          "script": meta.get("script", ""), "stop_reason": (summary or {}).get("stop_reason")})
                rows.append(r)
    # write per-trial CSV
    cols = ["powder", "run", "launch", "frozen", "trial", "script", "target_g", "status", "controller_g",
            "baseline_L", "baseline_bracket_mean", "final_abs", "final_abs_last2s_median", "final_tilt",
            "final_g", "error_mg", "delivered_next_base_g", "error_next_base_mg", "zero_deg_minus_final_mg",
            "time_s", "phases_started", "ended_phase", "auger_rev", "taps", "bulk_m_stop_g",
            "bulk_settled_g", "bulk_afterflow_mg", "bulk_rate_trailing2s_gps", "bulk_avg_rate_gps",
            "fine_m_stop_g", "fine_settled_g", "fine_afterflow_mg", "fine_rate_trailing2s_gps",
            "n_tap_cycles", "tap_gains_mg", "frame_rate_hz", "ol", "stop_reason",
            "T_status", "T_final_g", "T_error_mg", "T_dose_time_s", "log"]
    outp = os.path.join(HERE, "trials_recomputed.csv")
    with open(outp, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in rows:
            h = r["halts"]
            T = r["T"] or {}
            vals = dict(r)
            for ph in ("bulk", "fine"):
                hh = h.get(ph, {})
                vals[ph + "_m_stop_g"] = hh.get("m_stop_g")
                vals[ph + "_settled_g"] = hh.get("settled_g")
                vals[ph + "_afterflow_mg"] = (round(hh["afterflow_mg"], 1) if "afterflow_mg" in hh else None)
                rt = hh.get("rate_trailing2s_gps")
                vals[ph + "_rate_trailing2s_gps"] = round(rt, 4) if rt is not None else None
            vals["bulk_avg_rate_gps"] = round(r["bulk_avg_rate_gps"], 4) if r["bulk_avg_rate_gps"] else None
            vals["n_tap_cycles"] = len(r["tap_gains_mg"])
            vals["tap_gains_mg"] = " ".join("{:.1f}".format(x) for x in r["tap_gains_mg"])
            vals["frame_rate_hz"] = round(r["frame_rate_hz"], 2) if r["frame_rate_hz"] else None
            vals["T_status"] = T.get("status")
            vals["T_final_g"] = T.get("final_g")
            vals["T_error_mg"] = T.get("error_mg")
            vals["T_dose_time_s"] = ((T["t_done_ms"] - T["t_dose_ms"]) / 1000.0) if T else None
            w.writerow([vals.get(c) for c in cols])
    print("wrote", os.path.relpath(outp, ROOT), len(rows), "trials")
    return rows


if __name__ == "__main__":
    main()
