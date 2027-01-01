#!/usr/bin/env python3
"""Measure the tested auger directly from its committed mesh.

Reads cad/full-assembly/components/fusion/threaded-auger-final.stl (the team's
Fusion 360 auger, committed in PR #170) with numpy only, and prints the
dimensions that main.tex gives in "The doser" (line 189) and "Fabrication and
build files" (line 398): length, outer diameter, bore, core, flight extent and
pitch, gear teeth / tip diameter / position, and the exit hole.

Lengths along the tube are measured from the outlet (z = 0).

Run from the repo root:
    python audit/numbers-check-2027-01-01/cost-build/measure_auger_stl.py
"""
from __future__ import annotations

import pathlib
import struct

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
STL = ROOT / "cad/full-assembly/components/fusion/threaded-auger-final.stl"


def read_binary_stl(path: pathlib.Path) -> np.ndarray:
    raw = path.read_bytes()
    (n,) = struct.unpack("<I", raw[80:84])
    rec = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    tri = np.frombuffer(raw[84:84 + 50 * n], dtype=rec, count=n)
    return tri["v"].astype(float)  # (n, 3, 3)


def main() -> dict:
    tri = read_binary_stl(STL)
    v = tri.reshape(-1, 3)
    lo, hi = v.min(0), v.max(0)
    ext = hi - lo
    ax = int(np.argmax(ext))                 # tube axis = longest extent
    others = [i for i in range(3) if i != ax]
    centre = (lo[others] + hi[others]) / 2   # gear is symmetric about the axis
    z = v[:, ax] - lo[ax]
    x = v[:, others[0]] - centre[0]
    y = v[:, others[1]] - centre[1]
    r = np.hypot(x, y)
    L = ext[ax]
    # outlet = the end whose last 2 mm has the smaller maximum radius
    if r[z < 2].max() > r[z > L - 2].max():
        z = L - z
    out = {"length_mm": L}

    plain = (z > 120) & (z < 200)            # plain reservoir section
    out["od_mm"] = 2 * r[plain].max()
    out["bore_mm"] = 2 * r[plain].min()

    gear = r > 14.0                          # beyond the tube (12.5 mm) and cap thread (13 mm)
    out["gear_z_from_outlet_mm"] = (z[gear].min(), z[gear].max())
    out["gear_tip_diameter_mm"] = 2 * r[gear].max()
    rtip = r[gear].max()
    tips = gear & (r > rtip - 0.3)
    ang = np.degrees(np.arctan2(y[tips], x[tips])) % 360
    # cluster tip vertices by angle: a new tooth starts after a gap > 3 deg
    a = np.sort(ang)
    gaps = np.diff(np.concatenate([a, [a[0] + 360]]))
    runs = int(np.sum(gaps > 3.0))
    out["gear_teeth_counted"] = runs
    out["gear_module_from_tip"] = out["gear_tip_diameter_mm"] / (runs + 2)

    flight = (r > 4.6) & (r < 10.0)          # blade surfaces between core and bore
    out["flight_z_from_outlet_mm"] = (z[flight].min(), z[flight].max())
    # core: material at radius ~4 mm within the flighted section
    corezone = (z > 15) & (z < 75) & (r < 4.6)
    out["core_diameter_mm"] = 2 * r[corezone].max() if corezone.any() else float("nan")

    # pitch: phase (theta/2pi - z/p) is concentrated for the true pitch
    band = flight & (r > 6.5) & (r < 8.5) & (z > 15) & (z < 75)
    th = np.arctan2(y[band], x[band]) / (2 * np.pi)
    zz = z[band]
    best = None
    for p in np.arange(8.0, 13.0, 0.01):
        for sgn in (1, -1):
            ph = 2 * np.pi * ((sgn * th - zz / p) % 1.0)
            R = np.hypot(np.cos(ph).mean(), np.sin(ph).mean())
            if best is None or R > best[0]:
                best = (R, p, sgn)
    out["flight_pitch_mm"] = round(best[1], 2)
    out["flight_pitch_concentration"] = round(best[0], 3)
    # blade thickness along the axis: spread of the phase about its mean
    R, p, sgn = best
    ph = ((sgn * th - zz / p) % 1.0)
    mean = np.angle(np.exp(2j * np.pi * ph).mean()) / (2 * np.pi)
    d = ((ph - mean + 0.5) % 1.0) - 0.5
    out["flight_axial_thickness_mm"] = round((np.percentile(d, 99) - np.percentile(d, 1)) * p, 2)

    # exit hole: smallest radius of the rim at the outlet face, ignoring the core tip
    face = (z < 0.05) & (r > 1.0)
    out["exit_hole_diameter_mm"] = 2 * r[face].min() if face.any() else float("nan")
    return out


if __name__ == "__main__":
    res = main()
    for k, val in res.items():
        if isinstance(val, tuple):
            val = tuple(round(float(x), 2) for x in val)
        elif isinstance(val, float):
            val = round(val, 2)
        print(f"{k},{val}")
