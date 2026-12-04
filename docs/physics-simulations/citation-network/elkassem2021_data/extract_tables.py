#!/usr/bin/env python3
"""Transcribe the dosing runs and powder attributes from El Kassem's 2021 RWTH dissertation into CSV.

Source (open access, all rights reserved by the author; only the published numbers are copied here, with citation):
  B. El Kassem, Machine design for auger dosing of powders by utilizing DEM simulations and multivariate-regression-
  based experimental analysis, Dissertation, RWTH Aachen University (2021), doi:10.18154/RWTH-2021-02069,
  https://publications.rwth-aachen.de/record/814145  (Tables 2.2, 2.3, 3.1, 3.2 and 3.3; same data as
  El Kassem et al., J. Drug Deliv. Sci. Technol. 60 (2020) 101950).

Usage: pdftotext -layout 814145.pdf diss.txt && python extract_tables.py diss.txt
Two powder names in Tables 3.2/3.3 are typos in the source ("InhaLac 250" in run 27, "SpheroLac 101" in run 57);
they are mapped to InhaLac 251 and SpheroLac 100, the only powders of those names in Table 2.3.
"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
POWDERS = ["Arbocel P 290", "Ascorbic acid", "Emcompress", "Glucidex IT 19", "InhaLac 251", "Magnesium Stearate",
           "Maize Starch extra white", "SpheroLac 100", "Vivapur 12", "Vivapur 101"]
TYPOS = {"InhaLac 250": "InhaLac 251", "SpheroLac 101": "SpheroLac 100"}
AUGERS = {"25.52": ("A", 5.0, 3.1, 3.0, "straight"), "58.59": ("B", 5.9, 2.2, 3.5, "straight"),
          "67.33": ("C", 5.8, 3.0, 4.5, "conical")}  # Table 3.1: outer and inner diameter, pitch (mm), form


def main(txt: str) -> None:
    lines = Path(txt).read_text(errors="replace").splitlines()
    runs = []
    pat = re.compile(r"^\s*(\d{1,2})\s+(25\.52|58\.59|67\.33)\s+(400|600|800)\s+(.+?)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$")
    for ln in lines:
        m = pat.match(ln)
        if not m:
            continue
        run, vol, rpm, name, mdot, rsd, podm, dt = m.groups()
        name = TYPOS.get(name.strip(), name.strip())
        assert name in POWDERS, name
        a = AUGERS[vol]
        runs.append(dict(run=int(run), auger=a[0], fill_volume_mm3_per_rev=float(vol), outer_d_mm=a[1], inner_d_mm=a[2],
                         pitch_mm=a[3], form=a[4], rpm=int(rpm), powder=name, feed_rate_mg_s=float(mdot),
                         rsd_pct=float(rsd), dosed_mass_pct=float(podm), dosing_time_min=float(dt)))
    runs.sort(key=lambda r: r["run"])
    assert [r["run"] for r in runs] == list(range(1, 73)), [r["run"] for r in runs]
    # Table 2.2 (size, shape) and Table 2.3 (bulk, flow); "Maize Starch extra white" wraps onto two lines in 2.3
    t22, t23 = {}, {}
    num = r"([\d.]+)"
    for ln in lines:
        for p in POWDERS:
            if ln.strip().startswith(p) or (p.startswith("Maize") and ln.strip().startswith("Maize Starch extra")):
                vals = re.findall(r"(?<![\w.])\d+\.?\d*(?![\w.])", ln.strip()[len(p):] if ln.strip().startswith(p) else "")
                if len(vals) == 7 and p not in t22:
                    t22[p] = vals
                elif len(vals) == 9 and p not in t23:
                    t23[p] = vals
    # Table 2.3 wraps "Maize Starch extra white" over three lines, with the numbers on the middle one
    for i, ln in enumerate(lines):
        if ln.strip() == "Maize Starch extra" and lines[i + 2].strip() == "white":
            vals = re.findall(r"(?<![\w.])\d+\.?\d*(?![\w.])", lines[i + 1])
            if len(vals) == 9:
                t23["Maize Starch extra white"] = vals
    assert len(t22) == 10 and len(t23) == 10, (sorted(t22), sorted(t23))
    powders = []
    for p in POWDERS:
        d10, d50, d90, span, asr, ro, irr = map(float, t22[p])
        bd, td, rho, eps, cps, pr, mc, ci, aor = map(float, t23[p])
        powders.append(dict(powder=p, d10_um=d10, d50_um=d50, d90_um=d90, span=span, aspect_ratio=asr, roundness=ro,
                            irregularity=irr, bulk_density_g_cm3=bd, tapped_density_g_cm3=td, true_density_g_cm3=rho,
                            porosity_pct=eps, compressibility_15kPa_pct=cps, permeability_15kPa_cm2=pr,
                            moisture_pct=mc, carr_index_pct=ci, angle_of_repose_deg=aor))
    for name, rows in (("runs.csv", runs), ("powders.csv", powders)):
        with open(HERE / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(name, len(rows), "rows")


if __name__ == "__main__":
    main(sys.argv[1])
