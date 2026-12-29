#!/usr/bin/env python3
"""Two augers, two regimes: El Kassem's vertical stirred micro-augers against our tilted auger (Sam's battery).

(a) Fill fraction: mass per revolution over (bulk density x the auger's swept volume per revolution), against angle
    of repose. El Kassem: auger C (conical, 67.33 mm3/rev), geometric mean over 400-800 rpm, AoR and bulk density
    measured on the same lots. Ours: 45 deg tilt, 30 rpm (protocol C), swept volume 2904 mm3/rev (run 24), handbook
    AoR and bulk density (#163); open squares are powders that barely flow (censored in run 32).
(b) Speed exponent a (mg/s ~ rpm^a): El Kassem 400 vs 800 rpm, median over augers; ours protocol D, 15-90 rpm.
Writes elkassem_vs_battery.png.
"""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
BATTERY = HERE.parents[1] / "runs" / "heldout-powders" / "data"
SWEPT_MM3 = 2904.0  # run 24: swept volume per pitch of our auger
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b", "#e6e6e6"

ek = json.loads((HERE / "result.json").read_text())["per_powder"]
lit = {r["powder_id"]: r for r in csv.DictReader(open(BATTERY / "literature_powder_properties.csv"))}
rates = {r["powder_id"]: r for r in csv.DictReader(open(BATTERY / "rate_summary.csv"))}

ours = []
for pid, r in rates.items():
    if pid not in lit or not lit[pid].get("angle_repose_deg") or not lit[pid].get("bulk_density_g_ml"):
        continue
    aor, bd = float(lit[pid]["angle_repose_deg"]), float(lit[pid]["bulk_density_g_ml"])
    mg = float(r["mg_rev_tilt45deg"])
    a = float(r["speed_exponent_alpha"]) if r["speed_exponent_alpha"] else None
    ours.append(dict(name=r["display"].replace(" (control)", ""), aor=aor, fill=mg / (bd * SWEPT_MM3),
                     cens=r["censored"] == "True", a=a))

plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "font.family": "DejaVu Sans"})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), constrained_layout=True)

for ax in (ax1, ax2):
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("Angle of repose (°)")

# (a) fill fraction
for d in ek.values():
    ax1.scatter(d["angle_of_repose_deg"], d["fill_fraction_C"], s=58, color=BLUE, marker="o", edgecolor="white", lw=1.5, zorder=3)
for d in ours:
    ax1.scatter(d["aor"], d["fill"], s=58, marker="s", zorder=3, edgecolor=ORANGE if d["cens"] else "white", lw=1.5,
                color="white" if d["cens"] else ORANGE)
ax1.set_yscale("log")
ax1.set_ylim(3e-5, 5)
ax1.set_ylabel("Fill fraction of the auger's swept volume")
ax1.set_title("(a) Delivered per revolution, relative to a full flight", loc="left", color=INK, fontsize=10.5)
lab_ek = {"Emcompress": (-4, -14), "Magnesium Stearate": (-30, -14)}
for n, (dx, dy) in lab_ek.items():
    d = ek[n]
    ax1.annotate(n.replace(" Stearate", " stearate"), (d["angle_of_repose_deg"], d["fill_fraction_C"]), xytext=(dx, dy),
                 textcoords="offset points", fontsize=8, color=INK)
lab_ours = {"NaCl": (6, -11), "AlSi10Mg": (-12, 8), "White rice flour": (6, 2), "Brown rice flour": (-40, 9),
            "Si (-325 mesh)": (6, -10), "Xanthan gum": (6, -9)}
for d in ours:
    if d["name"] in lab_ours:
        dx, dy = lab_ours[d["name"]]
        ax1.annotate(d["name"], (d["aor"], d["fill"]), xytext=(dx, dy), textcoords="offset points", fontsize=8, color=INK)
ax1.text(29.5, 2.4, "El Kassem: flights run full; rate ≈ bulk density × swept volume", fontsize=8, color=MUTED)
ax1.text(29.5, 1.3e-4, "Ours: the 1.07 mm exit annulus sets the rate,\nand cohesion (angle of repose) shuts it", fontsize=8, color=MUTED)

# (b) speed exponent
for d in ek.values():
    if d["speed_exponent_median"] is not None:
        ax2.scatter(d["angle_of_repose_deg"], d["speed_exponent_median"], s=58, color=BLUE, marker="o", edgecolor="white", lw=1.5, zorder=3)
for d in ours:
    if d["a"] is not None:
        ax2.scatter(d["aor"], d["a"], s=58, marker="s", zorder=3, edgecolor=ORANGE if d["cens"] else "white", lw=1.5,
                    color="white" if d["cens"] else ORANGE)
ax2.axhline(1.0, color=MUTED, lw=1, ls=(0, (4, 3)))
ax2.text(52.3, 1.012, "a = 1: same mass per\nrevolution at any speed", fontsize=8, color=MUTED, ha="right", va="bottom")
ax2.set_ylabel("Speed exponent a  (mg/s ∝ rpm^a)")
ax2.set_title("(b) How mass per revolution changes with speed", loc="left", color=INK, fontsize=10.5)
for n, (dx, dy) in {"Maize Starch extra white": (-34, -15)}.items():
    d = ek[n]
    ax2.annotate("Maize starch", (d["angle_of_repose_deg"], d["speed_exponent_median"]), xytext=(dx, dy),
                 textcoords="offset points", fontsize=8, color=INK)
for d in ours:
    if d["name"] in ("NaCl", "AlSi10Mg", "White rice flour", "CMC"):
        ax2.annotate(d["name"], (d["aor"], d["a"]), xytext=(6, 2), textcoords="offset points", fontsize=8, color=INK)

h = [plt.Line2D([], [], marker="o", ls="", color=BLUE, mec="white", ms=8,
                label="El Kassem 2021: vertical stirred micro-auger, 10 powders,\nAoR and bulk density measured on the same lots"),
     plt.Line2D([], [], marker="s", ls="", color=ORANGE, mec="white", ms=8,
                label="Ours: tilted auger, Sam's battery (45°, 30 rpm), handbook AoR\nand bulk density; open = barely flows"),]
fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=8.5)
fig.savefig(HERE / "elkassem_vs_battery.png", dpi=170, bbox_inches="tight", facecolor="white")
print("wrote", HERE / "elkassem_vs_battery.png", len(ours), "battery powders")
