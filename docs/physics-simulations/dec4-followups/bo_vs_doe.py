"""How many simulations does a calibration need? KONA's 20-run D-optimal design against sequential Bayesian optimization.

Toy benchmark on the cheap stand-in doser model of runs 28-29 (../runs/bayes-gp-emulator-mcmc/doser_standin.py), NOT
on the DEM. It only compares the two ways of spending simulations; the counts transfer to the DEM as rough guides.

Each "simulation" is one run of the model at one parameter set and one tilt, as each of KONA's 20 runs was one
parameter set at one auger speed. Every simulated value carries 8 % lognormal scatter, like a DEM run of under one
revolution (#180: per-revolution means carry 5-20 %). For each of 12 synthetic "powders" (true parameter sets), the
"measured" fingerprint is mg/rev at 0, 22.5 and 45 deg with 5 % noise, and sigma = max(10 %, 3 mg) as in run 29.

Parameters: sliding friction mu_s in [0.1, 1.0], rolling friction mu_r in [0.02, 0.6], Bond number Bo in [0, 1.5].

    doe20      KONA's method: one 20-run D-optimal design for a full quadratic model in (mu_s, mu_r, Bo, tilt) on
               3 levels each, a quadratic regression of log mg/rev, then the parameter set that best matches all three
               tilts at once (KONA instead picked one set per speed from overlaid contours).
    sobol      the same number of runs, space-filling (Sobol parameter sets x 3 tilts), with a GP per tilt.
    bo         sequential: 4 Sobol parameter sets x 3 tilts, then one new parameter set (x 3 tilts) per step,
               chosen by a lower confidence bound on the misfit to the measured fingerprint (a GP per tilt).

Scored without noise at the recommended parameter set: the RMS error of log mg/rev over the three tilts (how well
the fit reproduces the fingerprint) and the error of a held-out angle of repose (the stand-in's Zhou-type relation).

usage: python bo_vs_doe.py      # -> bo_vs_doe.json, bo_vs_doe.png  (about 7 min on a busy core)
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import warnings

import numpy as np
from scipy.stats import qmc
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "runs", "bayes-gp-emulator-mcmc"))
import doser_standin as S  # noqa: E402

warnings.filterwarnings("ignore", category=ConvergenceWarning)
LO = np.array([0.1, 0.02, 0.0])
HI = np.array([1.0, 0.6, 1.5])
TILTS = np.array([0.0, 22.5, 45.0])
SIM_SCATTER = 0.08
N_TRUTH = 12
BUDGETS = [12, 21, 30, 45, 60]
rng_global = np.random.default_rng(20261205)


def model(theta, tilt):
    return S.mg_per_rev(tilt, theta[..., 0], theta[..., 1], theta[..., 2])


def simulate(theta, tilt, rng):
    m = model(theta, tilt)
    return m * np.exp(rng.normal(0, SIM_SCATTER, np.shape(m)))   # independent scatter for every run


def to_unit(theta):
    return (theta - LO) / (HI - LO)


def from_unit(u):
    return LO + u * (HI - LO)


def ylog(m):
    return np.log(np.asarray(m) + 1.0)


# ---------- KONA-style D-optimal quadratic design ----------
def quad_features(Z):
    Z = np.atleast_2d(Z)
    cols = [np.ones(len(Z))] + [Z[:, i] for i in range(Z.shape[1])]
    cols += [Z[:, i] ** 2 for i in range(Z.shape[1])]
    cols += [Z[:, i] * Z[:, j] for i, j in itertools.combinations(range(Z.shape[1]), 2)]
    return np.column_stack(cols)


def d_optimal(n=20, k=4, iters=10, seed=0):
    cand = np.array(list(itertools.product([-1.0, 0.0, 1.0], repeat=k)))
    F = quad_features(cand)
    rng = np.random.default_rng(seed)
    best, best_ld = None, -np.inf
    for _ in range(iters):           # random starts + Fedorov-style exchange
        idx = list(rng.choice(len(cand), n, replace=False))
        for _sweep in range(6):
            improved = False
            for pos in range(n):
                ld0 = np.linalg.slogdet(F[idx].T @ F[idx])[1]
                trial = []
                for c in range(len(cand)):
                    idx2 = idx.copy()
                    idx2[pos] = c
                    trial.append(np.linalg.slogdet(F[idx2].T @ F[idx2])[1])
                c_best = int(np.argmax(trial))
                if trial[c_best] > ld0 + 1e-9:
                    idx[pos] = c_best
                    improved = True
            if not improved:
                break
        ld = np.linalg.slogdet(F[idx].T @ F[idx])[1]
        if ld > best_ld:
            best, best_ld = idx, ld
    return cand[best], best_ld


def coded_to_real(Zc):
    theta = from_unit((Zc[:, :3] + 1) / 2)
    tilt = (Zc[:, 3] + 1) / 2 * 45.0
    return theta, tilt


# ---------- misfit helpers ----------
def misfit(pred_log, obs_log, sig_log):
    return np.sum(((pred_log - obs_log) / sig_log) ** 2, axis=-1)


CAND_U = qmc.Sobol(3, scramble=True, seed=7).random(4096)
CAND = from_unit(CAND_U)


def fit_gps(U, Y):
    gps = []
    for j in range(Y.shape[1]):
        k = ConstantKernel(1.0, (1e-2, 1e2)) * Matern(length_scale=[0.3] * 3, length_scale_bounds=(0.03, 10), nu=2.5) \
            + WhiteKernel(SIM_SCATTER ** 2, (1e-5, 1e-1))
        gp = GaussianProcessRegressor(k, normalize_y=True, n_restarts_optimizer=1, random_state=0)
        gp.fit(U, Y[:, j])
        gps.append(gp)
    return gps


def lcb_misfit(gps, obs_log, sig_log, kappa=2.0):
    """Optimistic misfit: how well each candidate could match the fingerprint if every tilt's GP were kappa
    standard deviations closer to the measurement. Ties at zero go to the most uncertain candidate."""
    ms = [gp.predict(CAND_U, return_std=True) for gp in gps]
    mu = np.column_stack([m for m, _ in ms])
    sd = np.column_stack([s for _, s in ms])
    gap = np.clip(np.abs(mu - obs_log) - kappa * sd, 0.0, None)
    return np.sum((gap / sig_log) ** 2, axis=-1) - 1e-6 * np.sum(sd / sig_log, axis=-1)


def gp_recommend(gps, obs_log, sig_log):
    mu = np.column_stack([gp.predict(CAND_U) for gp in gps])
    return CAND[int(np.argmin(misfit(mu, obs_log, sig_log)))]


def score(theta_hat, theta_true):
    p = ylog(model(theta_hat, TILTS))
    t = ylog(model(theta_true, TILTS))
    rms = float(np.sqrt(np.mean((p - t) ** 2)))
    aor = float(abs(S.angle_of_repose(*theta_hat) - S.angle_of_repose(*theta_true)))
    return rms, aor


def run():
    Zc, ld = d_optimal()
    th_doe, tilt_doe = coded_to_real(Zc)
    truths = from_unit(0.15 + 0.7 * qmc.Sobol(3, scramble=True, seed=11).random(16))
    truths = [t for t in truths if model(t[None, :], np.array([22.5]))[0] > 20][:N_TRUTH]
    res = {"doe20": [], "sobol": {b: [] for b in BUDGETS}, "bo": {b: [] for b in BUDGETS}}
    for i, th_true in enumerate(truths):
        rng = np.random.default_rng(1000 + i)
        obs = model(th_true, TILTS) * np.exp(rng.normal(0, 0.05, 3))      # the three tilts' mg/rev
        sig = np.maximum(0.10 * obs, 3.0)
        obs_log, sig_log = ylog(obs), sig / (obs + 1.0)
        # --- KONA-style: D-optimal 20 runs, quadratic regression in (theta, tilt), joint fit over tilts
        y = ylog(simulate(th_doe, tilt_doe, rng))
        beta, *_ = np.linalg.lstsq(quad_features(Zc), y, rcond=None)
        Zcand = np.column_stack([np.repeat(2 * CAND_U - 1, 3, axis=0), np.tile(2 * TILTS / 45.0 - 1, len(CAND_U))])
        pred = (quad_features(Zcand) @ beta).reshape(len(CAND_U), 3)
        th_hat = CAND[int(np.argmin(misfit(pred, obs_log, sig_log)))]
        res["doe20"].append(score(th_hat, th_true))
        # --- one-shot Sobol design with a GP per tilt
        for b in BUDGETS:
            n = b // 3
            U = qmc.Sobol(3, scramble=True, seed=100 + i).random(n)
            Y = ylog(simulate(from_unit(U)[:, None, :], TILTS[None, :], rng))
            res["sobol"][b].append(score(gp_recommend(fit_gps(U, Y), obs_log, sig_log), th_true))
        # --- sequential BO (lower confidence bound on the misfit)
        U = qmc.Sobol(3, scramble=True, seed=200 + i).random(4)
        Y = ylog(simulate(from_unit(U)[:, None, :], TILTS[None, :], rng))
        while True:
            gps = fit_gps(U, Y)
            if 3 * len(U) in BUDGETS:
                res["bo"][3 * len(U)].append(score(gp_recommend(gps, obs_log, sig_log), th_true))
            if 3 * len(U) >= max(BUDGETS):
                break
            u_next = CAND_U[int(np.argmin(lcb_misfit(gps, obs_log, sig_log)))]
            y_next = ylog(simulate(from_unit(u_next)[None, None, :], TILTS[None, :], rng))
            U, Y = np.vstack([U, u_next]), np.vstack([Y, y_next])
        print(f"truth {i}: mu_s {th_true[0]:.2f} mu_r {th_true[1]:.2f} Bo {th_true[2]:.2f}  "
              f"doe20 {res['doe20'][-1][0]:.3f}  bo21 {res['bo'][21][-1][0]:.3f}  bo30 {res['bo'][30][-1][0]:.3f}",
              flush=True)
    summ = {"doe20": {"runs": 20, "rms_log_median": float(np.median([r[0] for r in res["doe20"]])),
                      "aor_err_median_deg": float(np.median([r[1] for r in res["doe20"]]))}}
    for m in ("sobol", "bo"):
        for b in BUDGETS:
            summ[f"{m}{b}"] = {"runs": b, "rms_log_median": float(np.median([r[0] for r in res[m][b]])),
                               "aor_err_median_deg": float(np.median([r[1] for r in res[m][b]]))}
    out = {"truths": [t.tolist() for t in truths], "d_optimal_logdet": ld, "design_coded": Zc.tolist(),
           "sim_scatter": SIM_SCATTER, "budgets": BUDGETS, "summary": summ,
           "per_truth": {"doe20": res["doe20"], "sobol": {str(b): v for b, v in res["sobol"].items()},
                         "bo": {str(b): v for b, v in res["bo"].items()}}}
    with open(os.path.join(HERE, "bo_vs_doe.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


def figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s = out["summary"]
    B = out["budgets"]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, key, lab in ((axes[0], "rms_log_median", "fingerprint error, RMS of ln(mg/rev + 1)"),
                         (axes[1], "aor_err_median_deg", "held-out angle-of-repose error (°)")):
        for m, c, name in (("bo", "#2a6fb0", "sequential BO (GP + confidence-bound misfit)"),
                           ("sobol", "#9a9a96", "one-shot Sobol design + GP")):
            ax.plot(B, [s[f"{m}{b}"][key] for b in B], "o-", color=c, label=name)
        ax.plot([20], [s["doe20"][key]], "s", color="#d9822b", ms=9, label="KONA-style: 20-run D-optimal + quadratic")
        ax.set_xlabel("simulations (one parameter set at one tilt each)")
        ax.set_ylabel(lab)
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=7.5, loc="upper right")
    fig.suptitle("Calibrating a stand-in doser model (not DEM): median over 12 synthetic powders", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "bo_vs_doe.png"), dpi=150)


if __name__ == "__main__":
    o = run()
    figure(o)
    print(json.dumps(o["summary"], indent=1))
