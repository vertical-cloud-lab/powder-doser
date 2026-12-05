"""Feed factor per trial: the notebook's fit, the corrected fit and the endpoint slope (issue #210).

Draws endpoint_slope.png from fits_per_trial.csv (run fit_feed_factor.py first):

A. how many of the 111 trials each method leaves with a negative feed factor;
B-F. every trial's feed factor in run order, one panel per powder, three ways.

    python data/assimilation/feed-factor-fit/plot_endpoint.py      # needs matplotlib
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
import pandas as pd

HERE = Path(__file__).resolve().parent
POWDERS = ["salt", "alsi10mg", "calcium-lactate", "sodium-sulfate", "xanthan-gum"]
LABELS = {"salt": "salt", "alsi10mg": "AlSi10Mg", "calcium-lactate": "calcium lactate",
          "sodium-sulfate": "sodium sulfate", "xanthan-gum": "xanthan gum"}
EP = "#257de0"         # slot 1: endpoint slope
NB = "#f47230"         # slot 2: the notebook's least-squares fit
FIX = "#00b894"        # slot 3: the corrected least-squares fit (Dec 1)
INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
BASE = "#c2c2c2"


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(BASE)
    ax.tick_params(colors=INK2, labelsize=8.5)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def main():
    T = pd.read_csv(HERE / "fits_per_trial.csv")
    T["n"] = T.trial_file.str.slice(6, 8).astype(int)

    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.6))
    fig.patch.set_facecolor("white")
    axes = axes.ravel()

    # A: negative counts
    ax = axes[0]
    style(ax)
    ax.grid(False)
    rows = [("notebook least squares", "nb_theta0", NB, None),
            ("corrected least squares (Dec 1)", "fixed_theta0_g_per_rev", FIX, None),
            ("endpoint slope", "ep_theta0_g_per_rev", EP, None),
            ("endpoint slope, taps taken off", "ep_theta0_tapcorr_g_per_rev", EP, "////")]
    for i, (label, col, color, hatch) in enumerate(rows):
        k = int((T[col] < 0).sum())
        k_in = int((T.loc[T.in_medians == 1, col] < 0).sum())
        ax.barh(i, k, height=0.6, color="white" if hatch else color, edgecolor=color, hatch=hatch, lw=1.2)
        note = f"{k}" + (f"  ({k_in} with powder flowing)" if k != k_in else "")
        ax.text(k + 1, i, note, va="center", fontsize=9, color=INK)
        ax.text(0, i - 0.42, label, va="bottom", fontsize=8.5, color=INK2)
    ax.set_ylim(3.6, -0.8)
    ax.set_xlim(0, 75)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("trials with a negative feed factor (of 111)", fontsize=9, color=INK)
    ax.set_title("A. Negative feed factors, by method", loc="left", fontsize=10.5, color=INK)

    # B-F: per powder, run order
    for j, p in enumerate(POWDERS):
        ax = axes[j + 1]
        style(ax)
        d = T[T.powder == p].sort_values("n")
        out = d[d.in_medians == 0]
        for n in out.n:
            ax.axvspan(n - 0.5, n + 0.5, color="#f2f2f2", lw=0, zorder=0)
        tap = d[d.tap_taps >= 3]
        ax.axhline(0, color=INK2, lw=0.9, zorder=1)
        ax.plot(d.n, d.fixed_theta0_g_per_rev, "-", color=FIX, lw=1.6, zorder=2,
                label="corrected least squares (Dec 1)")
        ax.scatter(d.n, d.nb_theta0, s=26, facecolors="white", edgecolors=NB, lw=1.3, zorder=3,
                   label="notebook least squares")
        ax.scatter(d.n, d.ep_theta0_g_per_rev, s=26, color=EP, edgecolors="white", lw=0.8, zorder=4,
                   label="endpoint slope")
        lo = min(d.nb_theta0.min(), d.fixed_theta0_g_per_rev.min(), 0)
        hi = max(d.nb_theta0.max(), d.ep_theta0_g_per_rev.max(), d.fixed_theta0_g_per_rev.max())
        pad = 0.08 * (hi - lo)
        ax.set_ylim(lo - pad, hi + 2.2 * pad)
        ax.scatter(tap.n, np.full(len(tap), hi + 1.6 * pad), marker="v", s=14, color=INK2, lw=0, zorder=4,
                   label="reached the tap stage")
        k_nb = int((d.nb_theta0 < 0).sum())
        k_ep = int((d.ep_theta0_g_per_rev < 0).sum())
        letter = "BCDEF"[j]
        ax.set_title(f"{letter}. {LABELS[p]}\nnegative in {k_nb} of {len(d)} trials (notebook), {k_ep} (endpoint)",
                     loc="left", fontsize=9.5, color=INK)
        ax.set_xlim(0.3, d.n.max() + 0.7)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        if j + 1 >= 3:
            ax.set_xlabel("trial, in run order", fontsize=9, color=INK)
        if j + 1 in (1, 3):
            ax.set_ylabel("feed factor $\\theta_0$, g/rev at sin(tilt) = 1", fontsize=9, color=INK)
    h, lab = axes[1].get_legend_handles_labels()
    h.append(Patch(facecolor="#f2f2f2", edgecolor="none"))
    lab.append("no flow or over range (left out of the medians)")
    fig.legend(h, lab, loc="lower center", ncol=5, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.005))
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(HERE / "endpoint_slope.png", dpi=130)
    print(HERE / "endpoint_slope.png")


if __name__ == "__main__":
    main()
