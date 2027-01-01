#!/usr/bin/env python
"""Check the pass/fail-versus-noise counts for the valid 50 and 200 mg doses
(main.tex line 385; si.tex lines 694-697).

Run from the repository root:
    python audit/numbers-check-2027-01-01/closed-loop/noise_margin_check.py

Noise of a run = robust SD (1.4826 x MAD) of the tap-phase per-cycle changes
('+X g this cycle' lines of phase 3) of every dose in the run, as the SI caption
defines it ("robust standard deviation of the change between consecutive tap-phase
readings").  Runs without a tap phase (fine silicon, barium chloride) use fine-phase
cycle changes, as the caption says.  Reads only the raw serial logs via
recompute_closed_loop.py; reads nothing under paper/.
"""
import os
import statistics as st
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recompute_closed_loop as rc  # noqa: E402


def mad_sd(x):
    m = st.median(x)
    return 1.4826 * st.median([abs(v - m) for v in x])


def main():
    rows = rc.load_all()
    for r in rows:
        r["target_mg"] = round(float(r["target_g"]) * 1000)
        r["err_mg"] = round(float(r["error_g"]) * 1000, 1)
    # validity as in recompute_closed_loop (qc-valid run, small target, defined end)
    defined = ("ok", "overshoot", "stalled", "cycle-budget", "timeout")
    valid = [r for r in rows if r["qc_valid"] and r["status"] in defined and r["target_mg"] in (50, 200)]
    by_run = defaultdict(list)
    for r in rows:
        if r["qc_valid"]:
            by_run[r["run"]].append(r)
    noise = {}
    for run, rs in by_run.items():
        tap = [c["inc"] * 1000 for r in rs for c in r.get("tap_cycles", [])]
        if len(tap) >= 5:
            noise[run] = (mad_sd(tap), "tap", len(tap))
        else:
            fine0 = [c["inc"] * 1000 for r in rs for c in r.get("fine_cycles", [])]
            noise[run] = (mad_sd(fine0) if fine0 else float("nan"), "fine", len(fine0))
    for run in sorted({r["run"] for r in valid}):
        n = noise[run]
        print(f"{run:45s} noise {n[0]:6.2f} mg ({n[1]}, n={n[2]})  /sqrt2 {n[0] / 2 ** 0.5:6.2f}")
    for scale, label in ((1.0, "robust SD of changes"), (2 ** -0.5, "robust SD of changes / sqrt(2)")):
        print(f"\n--- noise = {label} ---")
        for t in (50, 200):
            lim = 5.0 if t == 50 else 10.0
            v = [r for r in valid if r["target_mg"] == t]
            passes = [r for r in v if abs(r["err_mg"]) <= lim + 1e-9]
            fails = [r for r in v if abs(r["err_mg"]) > lim + 1e-9]
            s = lambda r: noise[r["run"]][0] * scale
            p2 = sum(1 for r in passes if lim - abs(r["err_mg"]) > 2 * s(r))
            p1 = sum(1 for r in passes if lim - abs(r["err_mg"]) <= s(r))
            f2 = sum(1 for r in fails if abs(r["err_mg"]) - lim > 2 * s(r))
            print(f"{t} mg: passes {len(passes)}: >2 noise inside {p2}; within 1 noise of limit {p1} | "
                  f"fails {len(fails)}: >2 noise outside {f2}")


if __name__ == "__main__":
    main()
