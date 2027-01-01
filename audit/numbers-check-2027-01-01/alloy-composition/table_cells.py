"""Cell-by-cell check of SI Table tbl:comperror (paper/figures/data/composition_error_table.tex)
against the independent recomputation in recompute_composition_error.py.

Prints CSV rows (numbers.csv format) to stdout. Run from the repository root:
    python audit/numbers-check-2027-01-01/alloy-composition/table_cells.py
"""
import csv
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recompute_composition_error as rc  # noqa: E402

TEX = "paper/figures/data/composition_error_table.tex"


def fmt(v):
    if v < 0.001:
        return "<0.001"
    if v < 0.01:
        return f"{v:.3f}"
    return f"{v:.2f}"


def fmt_g(g):
    if g < 1:
        return f"{g:.3f}"
    if g < 10:
        return f"{g:.2f}"
    if g < 100:
        return f"{g:.1f}"
    return f"{g:.0f}"


def published():
    rows, blend = [], None
    with open(TEX) as fh:
        lines = fh.read().splitlines()
    for i, line in enumerate(lines, 1):
        if not re.match(r"^(Equimolar|Al-|\s*&\s*\d)", line) or "\\\\" not in line:
            continue
        cells = [c.strip().replace("$<$", "<") for c in line.rstrip("\\ ").split("&")]
        if cells[0]:
            blend = cells[0]
        rows.append((i, blend, cells[1:]))
    return rows


def main():
    rms, *_ = rc.measured_rms()
    r50, r200, r1000 = (rms[t]["rms"] / 100 for t in (50.0, 200.0, 1000.0))

    def rms_of_mass(m):  # tested target nearest on a log scale; above 1 g -> 1 g
        t = min((50, 200, 1000), key=lambda tt: abs(math.log(m * 1000 / tt)))
        return {50: r50, 200: r200, 1000: r1000}[t]

    pure = lambda e: {e: 1.0}  # noqa: E731
    els5 = ["Al", "Co", "Cr", "Fe", "Ni"]
    s5 = sum(rc.M[e] for e in els5)
    fr_si = [38.164, 20.304, 41.547]
    fr_si = [x / sum(fr_si) for x in fr_si]
    blends = {
        "Equimolar AlCoCrFeNi": ([pure(e) for e in els5], [rc.M[e] / s5 for e in els5], els5),
        "Al-5Mn-2Cr-2Zr-0.5Ti": ([pure("Al"), {"Al": 0.9, "Zr": 0.1}, pure("Mn"), pure("Cr"), pure("Ti")],
                                 [0.725, 0.20, 0.05, 0.02, 0.005], ["Al", "Al-10Zr", "Mn", "Cr", "Ti"]),
        # AlSi10Mg taken as Al-10Si-0.35Mg here (the paper does not state it); the rounded
        # cells are the same anywhere in Si 9-11 / Mg 0.20-0.45 wt% except worst at% (1.54-1.56)
        "Al-24Si-0.1Mg": ([pure("Al"), pure("Si"), {"Al": 0.8965, "Si": 0.10, "Mg": 0.0035}], fr_si,
                          ["Al", "Si", "AlSi10Mg"]),
    }
    cols = ["Smallest feedstock (g)", "Worst (at%)", "Worst (wt%)", "SD uniform (at%)",
            "SD measured (at%)", "Recorded masses 0.1 mg (at%)", "Recorded masses 5 mg (at%)"]
    w = csv.writer(sys.stdout)
    for n, (line, blend, cells) in enumerate(published(), 1):
        batch = float(cells[0])
        feeds, fr, names = blends[blend]
        masses = [f * batch for f in fr]
        res = rc.analyse(blend, feeds, masses, rms_of_mass)
        i = masses.index(min(masses))
        mine = [f"{fmt_g(masses[i])} ({names[i]})", fmt(res["at"]["worst_exact"]), fmt(res["wt"]["worst_exact"]),
                fmt(res["at"]["sd_unif"]), fmt(res["at"]["sd_meas"]), fmt(res["at"]["sd_bal"][0]), fmt(res["at"]["sd_bal"][1])]
        raw = [f"{masses[i]:.4f}", f"{res['at']['worst_exact']:.4f}", f"{res['wt']['worst_exact']:.4f}",
               f"{res['at']['sd_unif']:.4f}", f"{res['at']['sd_meas']:.4f}", f"{res['at']['sd_bal'][0]:.5f}",
               f"{res['at']['sd_bal'][1]:.5f}"]
        for c, (label, paper_v, my_v, rv) in enumerate(zip(cols, cells[1:], mine, raw)):
            status = "match" if paper_v.replace(" ", "") == my_v.replace(" ", "") else "mismatch"
            w.writerow([f"T-comp-{n}-{c+1}", TEX, line, f"{blend} {batch:g} g", label, paper_v,
                        f"{my_v} (unrounded {rv})", status,
                        "data/battery/*/raw_serial_*.log DOSE lines (measured RMS); blend recipes from the SI "
                        "caption and composition_error.csv source column",
                        "recompute_composition_error.py (Eq. comperror; exact worst case over all sign patterns; "
                        "measured RMS mapped to the nearest tested target)",
                        "AlSi10Mg assumed Al-10Si-0.35Mg" if blend.startswith("Al-24") else ""])


if __name__ == "__main__":
    main()
