#!/usr/bin/env python
"""Summarize the 15 Sep 2026 balance-disturbance tests straight from their raw logs.

Run from the repository root:
    python audit/numbers-check-2027-01-01/balance-noise/disturbance_tests.py

r2 = covered, powder-laden auger, before the balance 'drift fix';
r3 = clean empty auger, after the fix (same day).  Both logs hold
D,<t_ms>,<block>,<mass_g>,<flag>,<rpm>,<taps>,<servo_deg> frames.
For each block we report the peak-to-peak and SD of the mass (mg) and the
fraction of frames that read exactly the block's first value.
"""
import os
from collections import OrderedDict

import numpy as np

ROOT = os.getcwd()
LOGS = OrderedDict([
    ("r2 (pre-fix, covered auger)", "data/balance-noise/2026-09-15_blocked-auger-r2/balance_disturbance_r2.log"),
    ("r3 (post-fix, empty auger)", "data/balance-noise/2026-09-15_empty-auger/balance_disturbance_r3.log"),
])


def frames(path):
    out = OrderedDict()
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            p = ln.rstrip("\r\n").split(",")
            if p[0] != "D" or len(p) < 5:
                continue
            try:
                m = float(p[3])
            except ValueError:
                continue
            out.setdefault(p[2], []).append(m * 1000.0)
    return out


for label, path in LOGS.items():
    fr = frames(path)
    allm = np.concatenate([np.array(v) for v in fr.values()])
    print("\n== {}  ({} frames; {} read exactly 0.0000 g)".format(
        label, len(allm), int(np.sum(allm == 0.0))))
    print("{:<22s} {:>6s} {:>9s} {:>8s}".format("block", "n", "p2p_mg", "sd_mg"))
    for blk, v in fr.items():
        v = np.array(v)
        if any(k in blk for k in ("servo", "tap", "auger", "rot", "combined", "quiet")):
            print("{:<22s} {:>6d} {:>9.1f} {:>8.2f}".format(blk, len(v), v.max() - v.min(), v.std()))
