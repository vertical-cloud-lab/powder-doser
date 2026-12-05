"""Feed factor and grams per tap from the stepped-tilt trials (issue #210).

Compares four things for every trial that doser.ipynb fits:

1. the notebook's two-parameter fit, exactly as its cell 4 is written
   (``stage3_model_2param``, the missing ``*`` before ``np.sin`` restored),
   with the values it prints (``np.exp(soln.x)``);
2. direct estimates from settled masses, one per stage: grams per auger
   revolution in the bulk, and grams per tap in the tap stage;
3. a corrected fit of the same model,
   ``dm = theta0 * revs * sin(tilt) + theta1 * taps``:
   the tap yield is learned in the tap stage only (the one stage where taps
   act alone), the feed factor is then fitted to every frame with the
   balance's lag modelled, and the inputs use the right interval;
4. the endpoint slope proposed in the 2026-12-04 meeting: once the bulk has
   stopped, the slope of the line between its two resting ends, with all of
   the bulk's mass credited to the auger (``ep_*``), and the same with the
   tap stage's yield per tap taken off for the bulk's taps (``ep_*_tapcorr``).

Usage (from anywhere in a checkout):

    git fetch origin claude/issue-130-20260721-1807
    python data/assimilation/feed-factor-fit/fit_feed_factor.py

or point it at the folder doser.ipynb reads (``stepped-tilt-trials/<powder>/trial_*.csv``):

    python fit_feed_factor.py --data-dir path/to/stepped-tilt-trials

It writes ``fits_per_trial.csv`` and ``fits_per_powder.csv`` next to itself.
"""
import argparse
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
# The stepped-tilt trials are on PR #131's branch, not main. Pinned to its tip on 2026-12-01.
SOURCE_COMMIT = "401815e"
SOURCE_ROOT = "data/stepped-tilt-trials"

# The trial lists in doser.ipynb (cell 5): salt is the old-auger 80 rpm run,
# AlSi10Mg skips trial 19, barium chloride isn't fitted.
TRIALS = {
    "salt": ["trial_01_2026-11-19_214326Z", "trial_02_2026-11-19_214406Z", "trial_03_2026-11-19_214446Z",
             "trial_04_2026-11-19_214524Z", "trial_05_2026-11-19_214644Z", "trial_06_2026-11-19_214731Z",
             "trial_07_2026-11-19_214814Z", "trial_08_2026-11-19_214901Z", "trial_09_2026-11-19_214944Z",
             "trial_10_2026-11-19_215022Z", "trial_11_2026-11-19_215106Z", "trial_12_2026-11-19_215145Z",
             "trial_13_2026-11-19_215223Z", "trial_14_2026-11-19_215302Z", "trial_15_2026-11-19_215340Z",
             "trial_16_2026-11-19_215440Z", "trial_17_2026-11-19_215517Z", "trial_18_2026-11-19_215554Z",
             "trial_19_2026-11-19_215647Z", "trial_20_2026-11-19_215751Z", "trial_21_2026-11-19_215839Z",
             "trial_22_2026-11-19_215943Z", "trial_23_2026-11-19_220020Z", "trial_24_2026-11-19_220120Z",
             "trial_25_2026-11-19_220224Z", "trial_26_2026-11-19_220308Z", "trial_27_2026-11-19_220337Z"],
    "alsi10mg": ["trial_01_2026-11-19_224348Z", "trial_02_2026-11-19_224418Z", "trial_03_2026-11-19_224509Z",
                 "trial_04_2026-11-19_224648Z", "trial_05_2026-11-19_224817Z", "trial_06_2026-11-19_225006Z",
                 "trial_07_2026-11-19_225056Z", "trial_08_2026-11-19_225256Z", "trial_09_2026-11-19_225418Z",
                 "trial_10_2026-11-19_225736Z", "trial_11_2026-11-19_225939Z", "trial_12_2026-11-19_230043Z",
                 "trial_13_2026-11-19_230412Z", "trial_14_2026-11-19_230457Z", "trial_15_2026-11-19_230540Z",
                 "trial_16_2026-11-19_230625Z", "trial_17_2026-11-19_230742Z", "trial_18_2026-11-19_230842Z",
                 "trial_20_2026-11-19_231041Z", "trial_21_2026-11-20_020849Z", "trial_22_2026-11-20_020919Z",
                 "trial_23_2026-11-20_021014Z", "trial_24_2026-11-20_021056Z", "trial_25_2026-11-20_021139Z",
                 "trial_26_2026-11-20_021223Z"],
    "calcium-lactate": ["trial_01_2026-11-20_030605Z", "trial_02_2026-11-20_030643Z", "trial_03_2026-11-20_030722Z",
                        "trial_04_2026-11-20_030800Z", "trial_05_2026-11-20_030840Z", "trial_06_2026-11-20_031025Z",
                        "trial_07_2026-11-20_031205Z", "trial_08_2026-11-20_031245Z", "trial_09_2026-11-20_031325Z",
                        "trial_10_2026-11-20_031404Z", "trial_11_2026-11-20_031601Z", "trial_12_2026-11-20_031803Z",
                        "trial_13_2026-11-20_031943Z", "trial_14_2026-11-20_032021Z", "trial_15_2026-11-20_032130Z",
                        "trial_16_2026-11-20_032210Z", "trial_17_2026-11-20_032249Z", "trial_18_2026-11-20_032328Z"],
    "sodium-sulfate": ["trial_%02d_2026-11-20_%s" % (i + 1, s) for i, s in enumerate(
        ["180417Z", "180446Z", "180514Z", "180542Z", "180610Z", "180638Z", "180706Z", "180734Z", "180802Z",
         "180830Z", "180858Z", "180926Z", "180954Z", "181022Z", "181049Z", "181117Z", "181145Z", "181213Z",
         "181241Z", "181308Z", "181335Z", "181403Z", "181431Z"])],
    "xanthan-gum": ["trial_%02d_2026-11-20_%s" % (i + 1, s) for i, s in enumerate(
        ["185921Z", "190058Z", "190248Z", "190336Z", "190503Z", "190621Z", "190742Z", "190919Z", "191037Z",
         "191215Z", "191303Z", "191351Z", "191518Z", "191633Z", "191719Z", "191805Z", "191851Z", "191939Z"])],
}

TAUS = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5)   # balance lag grid, seconds
ROTATE = re.compile(r"auger rotate ([\d.]+) deg")


# ---------------------------------------------------------------------------
# data
# ---------------------------------------------------------------------------
def load(data_dir, powder, name):
    """One trial CSV: from --data-dir if given, else from the pinned commit."""
    if data_dir is not None:
        return pd.read_csv(Path(data_dir) / powder / f"{name}.csv")
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True,
                         text=True, check=True).stdout.strip()
    paths = subprocess.run(["git", "ls-tree", "-r", "--name-only", SOURCE_COMMIT, f"{SOURCE_ROOT}/{powder}"],
                           cwd=top, capture_output=True, text=True, check=True).stdout.split()
    path = [p for p in paths if p.endswith(f"/{name}.csv")]
    if len(path) != 1:
        raise FileNotFoundError(f"{name}: {len(path)} matches under {SOURCE_ROOT}/{powder} at {SOURCE_COMMIT}")
    blob = subprocess.run(["git", "show", f"{SOURCE_COMMIT}:{path[0]}"], cwd=top, capture_output=True,
                          check=True).stdout
    from io import BytesIO
    return pd.read_csv(BytesIO(blob))


# ---------------------------------------------------------------------------
# 1. the notebook's fit, as written
# ---------------------------------------------------------------------------
def notebook_fit(df):
    """doser.ipynb cell 4 (learn_stage3 with stage3_model_2param).

    The model is linear in theta, so its least-squares optimum is solved
    exactly here; scipy.optimize.minimize from np.ones(2) or np.ones(3)
    lands on the same values (checked on every trial).
    """
    X, Y = notebook_design(df)
    theta, *_ = np.linalg.lstsq(X, Y, rcond=None)
    rms = np.sqrt(np.mean((X @ theta - Y) ** 2))
    corr = np.corrcoef(X[:, 0], X[:, 1])[0, 1] if X[:, 1].std() > 0 else np.nan
    return theta, rms, corr


def notebook_design(df):
    """The notebook's model as X @ theta: column 0 is theta0's cumulative input, column 1 theta1's."""
    U = df[["tilt_deg", "taps_cum", "auger_rpm", "t_s"]].copy()
    U.loc[1:, "taps_cum"] = U["taps_cum"].to_numpy()[1:] - U["taps_cum"].to_numpy()[:-1]
    U.loc[1:, "t_s"] = U["t_s"].to_numpy()[1:] - U["t_s"].to_numpy()[:-1]
    U.loc[:, "tilt_deg"] = np.deg2rad(df["tilt_deg"])
    U = U.to_numpy(dtype=float)[:-1, :].T
    Y = df["mass_g"].to_numpy()[:-1]
    a = U[2] / 60 * U[3] * np.sin(U[0])          # theta0's input on step i-1 -> i
    b = U[1]                                     # theta1's input
    X = np.column_stack([np.r_[0, np.cumsum(a[:-1])], np.r_[0, np.cumsum(b[:-1])]])
    return X, Y


# ---------------------------------------------------------------------------
# 2. direct estimates from settled masses
# ---------------------------------------------------------------------------
def inputs(df):
    """Per-interval inputs: interval k runs from row k to row k+1.

    revs: auger revolutions in the interval. In the bulk and fine stages the
    auger turns continuously, so auger_rpm * dt is right. In the tap stage the
    auger only turns 15 deg per cycle (5 deg nudges after dry cycles), but
    auger_rpm reads 25 for the ~2.5 s the controller waits after each turn,
    so the turns are counted from the 'auger rotate' events instead.
    """
    t = df.t_s.to_numpy(float)
    stage = df.stage.to_numpy()
    revs = df.auger_rpm.to_numpy(float)[:-1] / 60.0 * np.diff(t)
    tap_rows = np.where(stage[:-1] == "tap")[0]
    revs[tap_rows] = 0.0
    ev = df.events.fillna("").to_numpy()
    for k in tap_rows:
        revs[k] = sum(float(x) for x in ROTATE.findall(ev[k])) / 360.0
    sin_tilt = np.sin(np.deg2rad(df.tilt_deg.to_numpy(float)))[:-1]
    taps = np.diff(df.taps_cum.to_numpy(float))
    return t, revs, sin_tilt, taps, stage


def stage_estimates(df):
    t, revs, sin_tilt, taps, stage = inputs(df)
    m = df.mass_g.to_numpy(float)
    out = {}
    for s in ("bulk", "fine", "tap"):
        idx = np.where(stage == s)[0]
        if len(idx) == 0:
            out.update({f"{s}_mass_g": 0.0, f"{s}_revs": 0.0, f"{s}_revs_sin": 0.0, f"{s}_taps": 0})
            continue
        i0, i1 = idx[0], idx[-1]
        # mass the stage added: its last frame (the settle wait is part of the stage) minus the frame before it
        end = np.median(m[stage == "post"]) if (s == "tap" and (stage == "post").any()) else m[i1]
        out[f"{s}_mass_g"] = end - m[i0 - 1]
        k = slice(i0 - 1, i1)                    # intervals that end inside the stage
        out[f"{s}_revs"] = revs[k].sum()
        out[f"{s}_revs_sin"] = (revs[k] * sin_tilt[k]).sum()
        out[f"{s}_taps"] = int(taps[k].sum())
    out["final_mass_g"] = np.median(m[stage == "post"]) if (stage == "post").any() else m[-1]
    return out


# ---------------------------------------------------------------------------
# 4. endpoint slope (2026-12-04 meeting)
# ---------------------------------------------------------------------------
def endpoint_slope(df):
    """The bulk's two resting ends, for the slope between them.

    Start: the last frame before the bulk, with the cup at rest. End: once the bulk has stopped.
    When a fine stage follows, that is the bulk's last frame, which closes the bulk's settle wait
    about 2.3 s after the auger halted. When the bulk ended the trial (a stall, or a sodium sulfate
    dose that reached its target in the bulk), it is the median of the post-roll, and the last
    frame if there is no post-roll (AlSi10Mg trial 26, cut short by the balance's range).

    Both ends are at rest, so the balance's lag drops out, and nothing is split between the taps
    and the auger. The revolutions, revolutions x sin(tilt) and taps between the two ends are the
    bulk's (``bulk_revs``, ``bulk_revs_sin``, ``bulk_taps`` from ``stage_estimates``).
    """
    stage = df.stage.to_numpy()
    m = df.mass_g.to_numpy(float)
    idx = np.where(stage == "bulk")[0]
    i0, i1 = idx[0], idx[-1]
    nxt = stage[i1 + 1] if i1 + 1 < len(stage) else None
    if nxt == "post":
        end, src = np.median(m[stage == "post"]), "post-roll median (the bulk ended the trial)"
    elif nxt is None:
        end, src = m[i1], "last frame (the trial ended in the bulk)"
    else:
        end, src = m[i1], "last bulk frame (after its settle wait)"
    return {"ep_end_from": src, "ep_start_g": m[i0 - 1], "ep_end_g": end, "ep_mass_g": end - m[i0 - 1]}


# ---------------------------------------------------------------------------
# 3. corrected fit of the same model
# ---------------------------------------------------------------------------
def first_order_lag(x, t, tau):
    """What the balance shows when the cup holds x(t): a first-order lag, time constant tau."""
    y = np.zeros_like(x)
    alpha = 1.0 - np.exp(-np.diff(t) / tau)
    for k in range(1, len(x)):
        y[k] = y[k - 1] + alpha[k - 1] * (x[k] - y[k - 1])
    return y


def corrected_fit(df, theta1):
    """theta0 and the lag tau, with the tap yield theta1 held at its tap-stage value.

    Delivered mass up to row k: theta0 * cumsum(revs * sin(tilt)) + theta1 * taps_cum.
    The balance sees it through a first-order lag (powder in flight, balance filter).
    """
    t, revs, sin_tilt, taps, _ = inputs(df)
    A = np.r_[0, np.cumsum(revs * sin_tilt)]
    B = np.r_[0, np.cumsum(taps)]
    Y = df.mass_g.to_numpy(float)
    best = None
    for tau in TAUS:
        a, b = first_order_lag(A, t, tau), first_order_lag(B, t, tau)
        r = Y - theta1 * b
        theta0 = (a @ r) / (a @ a) if a @ a > 0 else np.nan
        rms = np.sqrt(np.mean((theta0 * a + theta1 * b - Y) ** 2))
        if best is None or rms < best[2]:
            best = (theta0, tau, rms)
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", help="folder with <powder>/trial_*.csv, as doser.ipynb reads them")
    args = ap.parse_args()

    rows = []
    frames = {}
    for powder, names in TRIALS.items():
        for name in names:
            raw = load(args.data_dir, powder, name)
            theta, rms, corr = notebook_fit(raw)      # as the notebook does it, every row but the last
            # The rest skips frames without a reading: AlSi10Mg trial 26 ends on an over-range (OL) frame.
            df = raw.dropna(subset=["mass_g"]).reset_index(drop=True)
            frames[(powder, name)] = df
            row = {"powder": powder, "trial_file": f"{name}.csv",
                   "nb_theta0": theta[0], "nb_theta1": theta[1],
                   "nb_printed0": np.exp(theta[0]), "nb_printed1": np.exp(theta[1]),
                   "nb_rms_g": rms, "nb_input_corr": corr}
            row.update(stage_estimates(df))
            row.update(endpoint_slope(df))
            rows.append(row)
    T = pd.DataFrame(rows)
    T["bulk_g_per_rev"] = T.bulk_mass_g / T.bulk_revs
    T["bulk_g_per_rev_sin"] = T.bulk_mass_g / T.bulk_revs_sin
    T["bulk_g_per_bulk_tap"] = T.bulk_mass_g / T.bulk_taps.replace(0, np.nan)
    has_tap = T.tap_taps >= 3
    # Left out of the per-powder medians (kept in fits_per_trial.csv): trials with no flow, whose
    # feed factor is 0 by construction, and the one the balance's range cut short.
    T["note"] = ""
    T.loc[T.bulk_mass_g < 0.010, "note"] = "no flow: the bulk delivered under 10 mg"
    T.loc[(T.powder == "alsi10mg") & T.trial_file.str.startswith("trial_26_"), "note"] = \
        "stopped in the bulk: the balance went over range (run README)"
    T["in_medians"] = (T.note == "").astype(int)
    T["tap_g_per_tap"] = np.where(has_tap, T.tap_mass_g / T.tap_taps.replace(0, np.nan), np.nan)

    # tap yield per powder: median over the trials that reached the tap stage
    theta1 = T.groupby("powder").tap_g_per_tap.median()
    fixed = []
    for i, r in T.iterrows():
        th1 = theta1.get(r.powder, np.nan)
        th1_used = 0.0 if np.isnan(th1) else th1
        theta0, tau, rms = corrected_fit(frames[(r.powder, r.trial_file[:-4])], th1_used)
        fixed.append({"fixed_theta1_g_per_tap": th1, "fixed_theta0_g_per_rev": theta0,
                      "fixed_tau_s": tau, "fixed_rms_g": rms})
    T = pd.concat([T, pd.DataFrame(fixed)], axis=1)

    # 4. endpoint slope: the bulk's mass between its two resting ends over its revolutions
    # (x sin(tilt), as theta0 is defined), and the same with the bulk's taps credited theta1 each
    T["ep_g_per_rev"] = T.ep_mass_g / T.bulk_revs
    T["ep_theta0_g_per_rev"] = T.ep_mass_g / T.bulk_revs_sin
    T["ep_theta0_tapcorr_g_per_rev"] = (T.ep_mass_g - T.fixed_theta1_g_per_tap * T.bulk_taps) / T.bulk_revs_sin

    order = ["powder", "trial_file", "in_medians", "note", "final_mass_g",
             # the feed factor four ways, side by side
             "nb_theta0", "fixed_theta0_g_per_rev", "ep_theta0_g_per_rev", "ep_theta0_tapcorr_g_per_rev",
             "ep_g_per_rev", "ep_end_from", "ep_start_g", "ep_end_g", "ep_mass_g",
             "nb_theta1", "nb_printed0", "nb_printed1", "nb_rms_g", "nb_input_corr",
             "bulk_mass_g", "bulk_revs", "bulk_revs_sin", "bulk_taps", "bulk_g_per_rev", "bulk_g_per_rev_sin",
             "bulk_g_per_bulk_tap", "fine_mass_g", "fine_revs", "fine_revs_sin", "fine_taps",
             "tap_mass_g", "tap_revs", "tap_taps", "tap_g_per_tap",
             "fixed_theta1_g_per_tap", "fixed_tau_s", "fixed_rms_g"]
    T = T[order]
    T.to_csv(HERE / "fits_per_trial.csv", index=False, float_format="%.6g")

    # trials with a negative feed factor, per method: every trial, and the ones in the medians
    methods = {"nb": "nb_theta0", "fixed": "fixed_theta0_g_per_rev", "ep": "ep_theta0_g_per_rev",
               "ep_tapcorr": "ep_theta0_tapcorr_g_per_rev"}
    neg = pd.DataFrame({f"{k}_negative": T.groupby("powder", sort=False)[c].apply(lambda v: int((v < 0).sum()))
                        for k, c in methods.items()})
    neg_in = pd.DataFrame({f"{k}_negative_in_medians": T[T.in_medians == 1].groupby("powder", sort=False)[c]
                           .apply(lambda v: int((v < 0).sum())) for k, c in methods.items()})

    g = T[T.in_medians == 1].groupby("powder", sort=False)
    E = pd.DataFrame({
        "ep_theta0_median": g.ep_theta0_g_per_rev.median(),
        "ep_theta0_iqr_lo": g.ep_theta0_g_per_rev.quantile(0.25),
        "ep_theta0_iqr_hi": g.ep_theta0_g_per_rev.quantile(0.75),
        "ep_theta0_min": g.ep_theta0_g_per_rev.min(),
        "ep_theta0_max": g.ep_theta0_g_per_rev.max(),
        "ep_theta0_mean": g.ep_theta0_g_per_rev.mean(),
        "ep_theta0_sd": g.ep_theta0_g_per_rev.std(),
        "ep_theta0_cv_pct": 100 * g.ep_theta0_g_per_rev.std() / g.ep_theta0_g_per_rev.mean(),
        # all of a powder's trials as one line: total bulk mass over total revs x sin(tilt)
        "ep_theta0_pooled": g.ep_mass_g.sum() / g.bulk_revs_sin.sum(),
        "ep_theta0_tapcorr_median": g.ep_theta0_tapcorr_g_per_rev.median(),
        "ep_g_per_rev_median": g.ep_g_per_rev.median(),
        "ep_over_fixed_median": (T.ep_theta0_g_per_rev / T.fixed_theta0_g_per_rev)[T.in_medians == 1]
        .groupby(T.powder[T.in_medians == 1], sort=False).median(),
    })

    P = pd.DataFrame({
        "trials": T.groupby("powder", sort=False).size(),
        "trials_in_medians": g.size(),
        "trials_with_tap_stage": g.apply(lambda d: int((d.tap_taps >= 3).sum())),
        "nb_theta0_median": g.nb_theta0.median(),
        "nb_theta0_min": g.nb_theta0.min(),
        "nb_theta0_max": g.nb_theta0.max(),
        "nb_theta1_median": g.nb_theta1.median(),
        "nb_theta1_min": g.nb_theta1.min(),
        "nb_theta1_max": g.nb_theta1.max(),
        "nb_printed1_median": g.nb_printed1.median(),
        "nb_input_corr_median": g.nb_input_corr.median(),
        "bulk_taps_median": g.bulk_taps.median(),
        "bulk_g_per_bulk_tap_median": g.bulk_g_per_bulk_tap.median(),
        "bulk_g_per_rev_median": g.bulk_g_per_rev.median(),
        "bulk_g_per_rev_sin_median": g.bulk_g_per_rev_sin.median(),
        "tap_g_per_tap_median": g.tap_g_per_tap.median(),
        "fixed_theta0_median": g.fixed_theta0_g_per_rev.median(),
        "fixed_theta0_iqr_lo": g.fixed_theta0_g_per_rev.quantile(0.25),
        "fixed_theta0_iqr_hi": g.fixed_theta0_g_per_rev.quantile(0.75),
        "fixed_theta1": g.fixed_theta1_g_per_tap.first(),
        "fixed_tau_median_s": g.fixed_tau_s.median(),
        "nb_rms_median_g": g.nb_rms_g.median(),
        "fixed_rms_median_g": g.fixed_rms_g.median(),
    })
    P = pd.concat([P, E, neg, neg_in], axis=1)
    total = P[["trials", "trials_in_medians", "trials_with_tap_stage"] + list(neg) + list(neg_in)].sum().to_frame("all").T
    P = pd.concat([P, total])
    P.index.name = "powder"
    P.to_csv(HERE / "fits_per_powder.csv", float_format="%.6g")
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(P.T.round(4).to_string())


if __name__ == "__main__":
    main()
