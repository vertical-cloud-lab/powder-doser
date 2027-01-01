#!/usr/bin/env python
"""Protocol-E taps (22.5 deg = tilt setting 45) and fumed-silica rotations vs the
protocol-A noise of the same run, from the raw serial logs (trials CSV where the
raw log is missing).  Run from the repo root:
    python audit/numbers-check-2027-01-01/balance-noise/taps_vs_noise.py
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recompute_noise import protocol_rows  # noqa: E402

BAT = os.path.join(os.getcwd(), "data", "battery")
rows = []
for d in sorted(glob.glob(os.path.join(BAT, "202608*"))):
    rid = os.path.basename(d)
    e = [r for r in protocol_rows(d, "E") if abs(r["tilt"] - 45.0) < 1e-6]
    # protocol E emits a re-feed row and a tap row per trial; keep tap rows only
    a = protocol_rows(d, "A")
    if not a:
        continue
    src = raw = [ln for ln in open(glob.glob(os.path.join(d, "raw_serial_*.log"))[0], errors="replace")] if glob.glob(os.path.join(d, "raw_serial_*.log")) else None
    taps = []
    if raw:
        for ln in raw:
            p = ln.rstrip("\r\n").split(",")
            if p[0] == "CSV" and p[1] == "E" and p[3] == "tap" and abs(float(p[2]) - 45.0) < 1e-6:
                taps.append(float(p[9]) * 1000)
    else:
        t = pd.read_csv(glob.glob(os.path.join(d, "trials_*.csv"))[0])
        t = t[(t.block == "E") & (t.phase == "tap") & (t.tilt_deg == 45.0)]
        taps = list(t.delta_g * 1000)
    ad = np.array([r["delta"] for r in a]) * 1000
    taps = np.array(taps)
    rec = dict(run=rid, A_sd_deltas_mg=round(ad.std(ddof=1), 1),
               A_range_deltas_mg=round(ad.max() - ad.min(), 1), n_tap=len(taps))
    if len(taps):
        se = taps.std(ddof=1) / np.sqrt(len(taps))
        rec.update(tap_mean_mg=round(taps.mean(), 2), tap_se_mg=round(se, 2),
                   tap_sd_mg=round(taps.std(ddof=1), 2),
                   resolved=bool(taps.mean() > 2 * se),
                   n_taps_0_to_0p1=int(np.sum((taps >= -1e-9) & (taps <= 0.1 + 1e-9))),
                   taps_mg=";".join("{:.1f}".format(x) for x in taps))
    rows.append(rec)
df = pd.DataFrame(rows)
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 60)
print(df.to_string())

# fumed silica, protocol C single revolutions, all tilts
fs = os.path.join(BAT, "20260821T182705Z_fumed-silica")
c = protocol_rows(fs, "C")
cd = np.array([r["delta"] for r in c]) * 1000
print("\nFumed silica protocol C: n={} min={:.1f} max={:.1f} mean={:.2f} sd={:.1f} mg".format(
    len(cd), cd.min(), cd.max(), cd.mean(), cd.std(ddof=1)))
print("  per tilt:", {t: [round(r["delta"] * 1000, 1) for r in c if r["tilt"] == t] for t in (0.0, 45.0, 90.0)})
