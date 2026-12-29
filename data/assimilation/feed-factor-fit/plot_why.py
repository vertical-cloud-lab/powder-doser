"""why_the_fit_is_off.png: one figure for the README (issue #210).

Run fit_feed_factor.py first; this reads its fits_per_trial.csv and one trial
from the same source (the pinned commit, or --data-dir).
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit_feed_factor as F  # noqa: E402

AUGER = "#257de0"      # slot 1: the auger term (feed factor)
TAPS = "#f47230"       # slot 2: the tap term
INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
POWDERS = ["salt", "alsi10mg", "calcium-lactate", "sodium-sulfate", "xanthan-gum"]
LABELS = ["salt", "AlSi10Mg", "calcium\nlactate", "sodium\nsulfate", "xanthan\ngum"]
EXAMPLE = ("calcium-lactate", "trial_02_2026-11-20_030643Z")


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.yaxis.label.set_color(INK)
    ax.xaxis.label.set_color(INK)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir")
    args = ap.parse_args()
    T = pd.read_csv(F.HERE / "fits_per_trial.csv")
    M = T[T.in_medians == 1]

    raw = F.load(args.data_dir, *EXAMPLE)
    df = raw.dropna(subset=["mass_g"]).reset_index(drop=True)
    row = T[(T.powder == EXAMPLE[0]) & (T.trial_file == EXAMPLE[1] + ".csv")].iloc[0]

    # notebook: its own inputs and fitted theta
    X, Y = F.notebook_design(raw)
    th_nb = np.array([row.nb_theta0, row.nb_theta1])
    t_nb = raw.t_s.to_numpy()[:-1]
    # corrected: lagged inputs at the fitted tau
    t, revs, sin_tilt, taps, stage = F.inputs(df)
    A = F.first_order_lag(np.r_[0, np.cumsum(revs * sin_tilt)], t, row.fixed_tau_s)
    B = F.first_order_lag(np.r_[0, np.cumsum(taps)], t, row.fixed_tau_s)
    th0, th1 = row.fixed_theta0_g_per_rev, row.fixed_theta1_g_per_tap

    fig, axes = plt.subplots(2, 2, figsize=(12.5, 9.2))
    fig.patch.set_facecolor("white")

    # A: how each fit splits the same dose between the auger and the taps
    ax = axes[0, 0]
    style(ax)
    end = t[-1]
    keep = t <= end
    ax.plot(t[keep], df.mass_g[keep], ".", ms=3.5, color=INK2, label="balance reading", zorder=1)
    ax.plot(t_nb, X[:, 0] * th_nb[0], "--", color=AUGER, lw=2, label="notebook: auger part")
    ax.plot(t_nb, X[:, 1] * th_nb[1], "--", color=TAPS, lw=2, label="notebook: tap part")
    ax.plot(t[keep], (A * th0)[keep], "-", color=AUGER, lw=2, label="corrected: auger part")
    ax.plot(t[keep], (B * th1)[keep], "-", color=TAPS, lw=2, label="corrected: tap part")
    ax.annotate(f"notebook: {th_nb[1] * 1000:.0f} mg per tap", (end, X[-1, 1] * th_nb[1]),
                xytext=(-4, 8), textcoords="offset points", ha="right", fontsize=9, color=INK)
    ax.annotate(f"notebook: {th_nb[0]:+.3f} g/rev", (end, X[-1, 0] * th_nb[0]),
                xytext=(-4, 8), textcoords="offset points", ha="right", fontsize=9, color=INK)
    ax.annotate(f"corrected: {th0:.3f} g/rev", (end, (A * th0)[keep][-1]),
                xytext=(-4, -14), textcoords="offset points", ha="right", fontsize=9, color=INK)
    ax.annotate(f"corrected: {th1 * 1000:.1f} mg per tap", (end, (B * th1)[keep][-1]),
                xytext=(-4, 6), textcoords="offset points", ha="right", fontsize=9, color=INK)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xlim(0, end + 1)
    ax.set_xlabel("time in the trial (s)")
    ax.set_ylabel("mass (g)")
    ax.set_title("A. One calcium lactate trial (trial 2): both fits\nadd up to the dose, but split it very differently",
                 loc="left", fontsize=10.5, color=INK)
    ax.legend(fontsize=8.5, frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.62))

    # B: the two inputs during the bulk, scaled to 1 at the end of the bulk
    ax = axes[0, 1]
    style(ax)
    bulk = np.where(stage == "bulk")[0]
    i0, i1 = bulk[0] - 1, bulk[-1]
    tb = t[i0:i1 + 1] - t[i0]
    ca = np.r_[0, np.cumsum(revs * sin_tilt)][i0:i1 + 1]
    cb = np.r_[0, np.cumsum(taps)][i0:i1 + 1]
    cm = df.mass_g.to_numpy()[i0:i1 + 1]
    ax.plot(tb, cm / cm[-1], ".", ms=3.5, color=INK2, label="balance reading")
    ax.plot(tb, ca / ca[-1], "-", color=AUGER, lw=2, label="auger revolutions × sin(tilt)")
    ax.plot(tb, cb / cb[-1], "-", color=TAPS, lw=2, label="taps")
    halt = df.events.fillna("").str.contains("auger halt").to_numpy()[i0:i1 + 1]
    if halt.any():
        th = tb[np.argmax(halt)]
        ax.axvline(th, color=INK2, lw=0.8, ls=":")
        ax.text(th + 0.15, 0.06, "auger stops", fontsize=8.5, color=INK2)
    ax.set_xlabel("time since the bulk started (s)")
    ax.set_ylabel("fraction of its value at the end of the bulk")
    ax.set_title(f"B. The fit's two inputs rise together in the bulk\n(correlation {row.nb_input_corr:.2f} over this trial)",
                 loc="left", fontsize=10.5, color=INK)
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")

    # C: grams per tap, per trial
    ax = axes[1, 0]
    style(ax)
    rng = np.random.default_rng(0)
    neg = 0
    for i, p in enumerate(POWDERS):
        d = M[M.powder == p]
        v = d.nb_theta1.to_numpy()
        neg += int((v <= 0).sum())
        v = v[v > 0]
        ax.scatter(i - 0.17 + rng.uniform(-0.07, 0.07, len(v)), v, s=22, facecolors="white", edgecolors=TAPS,
                   linewidths=1.3, label="notebook fit, each trial" if i == 0 else None, zorder=3)
        w = d.tap_g_per_tap.dropna().to_numpy()
        ax.scatter(i + 0.17 + rng.uniform(-0.07, 0.07, len(w)), w, s=22, color=TAPS,
                   label="tap stage: mass ÷ taps, each trial" if i == 0 else None, zorder=3)
        if len(w) == 0:
            ax.text(i + 0.17, 0.0016, "no tap\nstage", ha="center", va="bottom", fontsize=8, color=INK2)
    ax.set_yscale("log")
    ax.set_ylim(3e-4, 0.5)
    ax.set_xticks(range(len(POWDERS)), LABELS)
    ax.set_ylabel("grams per tap (log scale)")
    ax.set_title("C. Grams per tap: the notebook's fit is a median 5–23× what a tap\n"
                 "moves on its own (and about 1 when printed as exp)", loc="left", fontsize=10.5, color=INK)
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    ax.text(0.99, 0.02, f"{neg} trials with a negative fitted value not shown", transform=ax.transAxes,
            ha="right", fontsize=8, color=INK2)

    # D: feed factor, per trial
    ax = axes[1, 1]
    style(ax)
    for i, p in enumerate(POWDERS):
        d = M[M.powder == p]
        v = d.nb_theta0.to_numpy()
        ax.scatter(i - 0.17 + rng.uniform(-0.07, 0.07, len(v)), v, s=22, facecolors="white", edgecolors=AUGER,
                   linewidths=1.3, label="notebook fit, each trial" if i == 0 else None, zorder=3)
        w = d.fixed_theta0_g_per_rev.to_numpy()
        ax.scatter(i + 0.17 + rng.uniform(-0.07, 0.07, len(w)), w, s=22, color=AUGER,
                   label="corrected fit, each trial" if i == 0 else None, zorder=3)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(range(len(POWDERS)), LABELS)
    ax.set_ylabel("feed factor θ₀ (g per revolution ÷ sin(tilt))")
    ax.set_title("D. Feed factor: the notebook's fit is low, and below zero\nin 44 of the 105 normal trials",
                 loc="left", fontsize=10.5, color=INK)
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")

    fig.suptitle("Why doser.ipynb's two-parameter fit is off: stepped-tilt trials, PR #131", x=0.01, ha="left",
                 fontsize=12.5, color=INK, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.965), h_pad=2.2, w_pad=2.0)
    out = F.HERE / "why_the_fit_is_off.png"
    fig.savefig(out, dpi=130)
    print(out)


if __name__ == "__main__":
    main()
