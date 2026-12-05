# Feed factor and grams per tap from the stepped-tilt trials

For [#210](https://github.com/vertical-cloud-lab/powder-doser/issues/210): why the two-parameter fit in
@XZaitzeff's `doser.ipynb` gives a feed factor and a tap yield that are off by large factors, and a
corrected fit of the same model. Since the 2026-12-04 meeting it also has the endpoint slope proposed
there, per trial and per powder, next to both least-squares fits
([below](#the-endpoint-slope-2026-12-04-meeting)), and a plan for spreading repeats across separately
printed copies of the auger ([`repeats_across_augers.md`](repeats_across_augers.md)).

The notebook fits every trial of the stepped-tilt runs (PR #131, `data/stepped-tilt-trials/` on
`claude/issue-130-20260721-1807`) with

```
mass[i] = mass[i-1] + theta0 * (rpm/60) * dt * sin(tilt) + theta1 * taps_in_step
```

so `theta0` is grams per auger revolution (at `sin(tilt) = 1`) and `theta1` is grams per tap.
It uses `scipy.optimize.minimize` on the 2-norm of the residual over every balance frame.

![Why the notebook's fit is off: A, one calcium lactate trial split into auger and tap parts by each fit; B, the fit's two inputs during the bulk; C, grams per tap per trial; D, feed factor per trial](why_the_fit_is_off.png)

*A: in calcium lactate trial 2, the notebook's fit makes each tap add 84 mg and the auger take powder
out. The corrected fit puts the dose on the auger. B: the fit's two inputs rise together through the
bulk, and the balance trails both by about 1.5 s. C and D: every trial in the medians, hollow for
the notebook's fit, filled for the tap-stage measurement and the corrected fit.*

## Why the numbers are off

1. **The printed numbers are `exp(theta)`.** Cell 4 prints `np.exp(soln.x)`, but the model uses
   `theta` itself. For a small `theta`, `exp(theta)` is about `1 + theta`, so every printed value is
   close to 1 whatever the fit found. A fitted tap yield of 0.06 g prints as 1.06.
2. **Taps and auger turns rise together, so the fit can't tell them apart.** From protocol 19d on,
   the doser taps once every 0.3 s through the whole bulk while the auger turns at 80 rpm. In the
   bulk, "taps so far" and "auger revolutions so far" are almost the same curve: the notebook's two
   inputs correlate at a median 0.97–0.99 per powder (0.90 at the lowest). On top of that,
   `sin(tilt)` makes the auger input shrink by 26 % as the plate steps from 60° to 40°, while the real
   flow per revolution stays flat or rises (the
   [calcium lactate README](https://github.com/vertical-cloud-lab/powder-doser/blob/401815e/data/stepped-tilt-trials/calcium-lactate/2026-11-20_calcium-lactate_tilt-schedule-2g/README.md#bulk-flow-by-plate-angle)
   measured 91 → 127 mg/rev). The steady tap count follows the bulk better, so least squares gives
   the taps much of the bulk's 1–2 g. In the 72 normal trials with no tap stage (or under 3 taps in
   it), the fitted `theta1` is a median 1.07 × (bulk mass ÷ bulk taps). That is how much powder came
   out per tap during the bulk, nearly all of it pushed by the auger. A tap on its own moves 2–4 mg.
   The feed factor drops to make room: it is zero or negative in 49 of the 111 trials, including all
   23 sodium sulfate trials.
3. **The balance lags.** Powder in flight and the balance's own filtering delay the reading by
   about 1–1.75 s. In the notebook's plots the model runs ahead of the data, and the fit bends the
   parameters to cover the gap.
4. **Smaller things.**
   - After the differencing, column `i-1` of `U` holds the change from row `i-2` to `i-1`, but the
     loop uses it for the step from `i-1` to `i`. So each step uses the previous step's `dt` and taps.
   - In the tap stage `auger_rpm` reads 25 for about 2.5 s after each 15° turn, which overcounts
     those turns 25×. `sin(0°) = 0` hides it in this model, but it matters for any model that gives
     the auger credit at 0°.
   - `minimize(stage3_cost, np.ones(3))` passes three starting values to the two-parameter model.
   - The `success=False` ("precision loss") warnings are harmless. `minimize` reaches the exact
     least-squares optimum (to 4e-6) on all 111 trials. The model is linear in `theta`, so
     `np.linalg.lstsq` gives the same answer in one call.

The saved outputs under cells 8–15 (a feed factor of 0.570 for salt, calcium lactate and xanthan
gum alike, and 0.0002–0.0012 g per tap) came from an earlier version of cell 4. The cell as saved has
no execution count and a syntax error (a missing `*` before `np.sin`), and with the `*` restored it
gives different values. A feed factor that agrees to three digits across three different powders
can't be coming from their data.

## The corrected fit

Same model, three changes:

- **Learn the tap yield where taps act alone:** in the tap stage (plate at 0°, no continuous auger),
  as the mass the stage added ÷ the taps in it, and take the median per powder. Each tap there follows
  a 15° auger turn. At 0° the model gives that turn no credit, so `theta1` is the yield of one tap
  cycle.
- **Then fit the feed factor to every frame with `theta1` fixed,** through a first-order lag
  (time constant `tau`, picked by least squares from 0.25–2.5 s) between the powder delivered and the
  balance reading.
- Use the right interval for `dt` and taps, and count the tap stage's auger turns from the
  `auger rotate` events.

The medians leave out six trials that are still in `fits_per_trial.csv`: five where nothing came out
(salt 26 and 27, after the tube ran dry, and AlSi10Mg 1, 20 and 21), and AlSi10Mg 26, which stopped
when the balance went over range.

| powder | trials in the medians (with a tap stage) | notebook `theta0` median (range) | notebook `theta1` median | printed `theta1` | **corrected `theta0`**, g/rev | **`theta1`** from the tap stage, g/tap | `tau` | RMS error: notebook → corrected |
|---|---|---|---|---|---|---|---|---|
| salt | 25 of 27 (7) | 0.022 (−0.003 to 0.076) | 0.022 | 1.022 | **0.091** | **0.0044** | 1.25 s | 30 → 17 mg |
| AlSi10Mg | 21 of 25 (10) | 0.047 (−0.090 to 0.191) | 0.018 | 1.019 | **0.113** | **0.0019** | 1.25 s | 50 → 16 mg |
| calcium lactate | 18 of 18 (6) | −0.014 (−0.077 to 0.111) | 0.060 | 1.061 | **0.160** | **0.0025** | 1.5 s | 67 → 18 mg |
| sodium sulfate | 23 of 23 (0) | −0.085 (−0.129 to −0.064) | 0.188 | 1.207 | **0.333** | none: no trial reached the tap stage | 1.0 s | 62 → 31 mg |
| xanthan gum | 18 of 18 (10) | 0.029 (−0.015 to 0.044) | 0.021 | 1.021 | **0.094** | **0.0029** | 1.75 s | 37 → 22 mg |

`theta0` is grams per auger revolution divided by `sin(plate angle)`. A direct estimate from settled
masses (bulk mass ÷ the bulk's revolutions × `sin(tilt)`) gives 0.098, 0.113, 0.163, 0.329 and
0.100 g/rev. The corrected fit is within 7 % of these. Where it is lower, that is because it credits
each of the bulk's taps with `theta1` (12 % of salt's bulk, 9 % of xanthan gum's). Without the `sin(tilt)` factor, the bulk
delivered 0.076, 0.088, 0.126, 0.263 and 0.076 g per revolution, in line with the per-angle tables in
the run READMEs. Sodium sulfate's corrected `theta0` holds `theta1` at 0, because no trial gave a tap
yield. Its 12 bulk taps would account for a few percent of the bulk at most.

Per trial, the notebook's tap yield is a median 5–23× (up to 37×) the tap-stage value, and the
printed `exp(theta1)` is 230–540× it. Where the notebook's feed factor is positive, it is a median
1.7–4.2× below the corrected one, and from 9× above it to 44× below it in single trials.

`theta1` is the tap stage's mass ÷ its taps, so it is a mean. The median cycle moves 4.6 mg of salt,
1.6 mg of AlSi10Mg, 0.9 mg of calcium lactate and 2.3 mg of xanthan gum. A few large cycles pull
calcium lactate's mean up to 2.6 mg.

## The endpoint slope (2026-12-04 meeting)

The meeting on 2026-12-04 proposed a simpler estimate: once the bulk stops, take its two endpoints
and use the slope between them, and measure what a tap releases on its own (tap a few times, then
pour it out). `fit_feed_factor.py` now computes that slope for every trial and puts it next to the
two least-squares fits.

- **Start:** the last frame before the bulk, with the cup at rest.
- **End:** once the bulk has stopped. In 81 trials a fine stage follows, so the end is the bulk's last
  frame, which closes the bulk's settle wait about 2.3 s after the auger halted. In 29 trials the bulk
  ended the trial (every sodium sulfate dose, and the stalls), so the end is the post-roll's median.
  AlSi10Mg trial 26 has no post-roll and uses its last frame.
- **Slope:** the mass between the two ends ÷ the bulk's auger revolutions × `sin(tilt)`, in the same
  units as `theta0` (`ep_theta0_g_per_rev`). `ep_g_per_rev` is the same without `sin(tilt)`.

Both ends are at rest, so the balance's lag drops out. Nothing is split between the taps and the
auger: all of the bulk's mass is credited to its turns. `ep_theta0_tapcorr_g_per_rev` takes the tap
stage's `theta1` off for each of the bulk's taps.

![A: trials with a negative feed factor by method; B to F: each powder's feed factor per trial in run order, from the notebook's fit, the corrected fit and the endpoint slope](endpoint_slope.png)

*A: how many of the 111 trials each method leaves with a negative feed factor. B–F: every trial's
feed factor in run order. Grey bands: the six trials left out of the medians. Triangles: trials that
reached the tap stage.*

Trials with a negative feed factor:

| powder | trials | notebook fit | corrected fit | **endpoint slope** | endpoint slope, taps taken off |
|---|---|---|---|---|---|
| salt | 27 | 3 | 2 | **0** | 2 |
| AlSi10Mg | 25 | 6 | 3 | **0** | 3 |
| calcium lactate | 18 | 11 | 0 | **0** | 0 |
| sodium sulfate | 23 | 23 | 0 | **0** | 0 (no tap stage, so nothing taken off) |
| xanthan gum | 18 | 6 | 0 | **0** | 0 |
| **all** | **111** | **49** | **5** | **0** | **5** |
| all but the six left out of the medians | 105 | 44 | 0 | 0 | 0 |

Feed factor per powder, g/rev at `sin(tilt) = 1` (medians over the trials in the medians):

| powder | notebook fit | corrected fit | **endpoint slope** (IQR) | endpoint, taps taken off | endpoint without `sin(tilt)`, g/rev | trial-to-trial CV of the endpoint slope |
|---|---|---|---|---|---|---|
| salt | 0.022 | 0.091 | **0.098** (0.092–0.106) | 0.087 | 0.076 | 16 % |
| AlSi10Mg | 0.047 | 0.113 | **0.113** (0.087–0.128) | 0.107 | 0.088 | 27 % |
| calcium lactate | −0.014 | 0.160 | **0.163** (0.162–0.166) | 0.156 | 0.126 | 2.5 % |
| sodium sulfate | −0.085 | 0.333 | **0.329** (0.315–0.347) | none | 0.263 | 7.7 % |
| xanthan gum | 0.029 | 0.094 | **0.099** (0.098–0.103) | 0.090 | 0.076 | 3.4 % |

- **The endpoint slope is never negative.** Every bulk ended at least as heavy as it started, so the
  slope can't go below zero. The five trials where nothing came out give 0.00002–0.0003 g/rev. Taking
  the taps off turns those five negative, because 24–27 bulk taps × `theta1` is more than the
  0.2–2.7 mg that came out, and no other trial. The corrected fit's five negatives are the same five
  trials.
- **It agrees with the corrected fit.** Per trial the two correlate at 0.999. Per powder the endpoint
  slope is 1 % lower to 8 % higher, mostly because it gives the auger the bulk's taps (4–12 % of the
  bulk at `theta1` each). Of the trials in the medians, only three differ by more than 15 %, all of
  them salt: trials 4, 7 and 25, by 1.2–1.6×. In trial 25 the fine stage stalled as the tube ran
  dry. The least-squares fit covers every frame and averages that in, while the endpoint slope only
  sees the bulk.
- **All 49 of the notebook's negatives are in trials that never reached the tap stage.** In the 78
  trials with fewer than 3 taps in a tap stage, 99.8 % of the taps came in the bulk or the fine stage,
  while the auger was turning, so least squares had nothing to tell the two apart. None of the 49 had
  a single tap-stage tap. In the 33 trials with a tap stage, the notebook's `theta0` is never
  negative. So the negative feed factors on the poster come from the fit splitting the mass between
  two inputs that rise together. No bulk lost mass.
- **A tap on its own, from the one direct test in the repo.** The salt test of 2026-07-31
  ([`data/tap-characterization/2026-07-31_salt_angles`](https://github.com/vertical-cloud-lab/powder-doser/tree/401815e/data/tap-characterization/2026-07-31_salt_angles)
  on PR #131) tapped 10 times with the auger still, three times at each plate angle from 0° to 70°. A
  tap released a median 0.34 mg at 0°, 1.5 mg at 40°, 2.5 mg at 50° and 6.0 mg at 60°.
  - The tap stage's 4.4 mg per cycle for salt is likely mostly its 15° auger turn, since a tap alone
    at 0° released about 0.3 mg in July. So `theta1` from the tap stage overstates a tap, and the
    "taps taken off" column is a lower bound.
  - At the bulk's 40–60°, salt's median 23 bulk taps would release about 35–140 mg if they acted
    alone, 4–16 % of the bulk. The [plan for repeats](repeats_across_augers.md) measures this for
    each powder at the bulk's angles.
- **The feed factor drifts within a run.** From the first third of a run's trials to the last third,
  the endpoint slope rises for salt (0.078 → 0.110 g/rev, +40 %), sodium sulfate (0.303 → 0.363,
  +20 %) and xanthan gum (0.098 → 0.105, +8 %). Spearman's ρ against trial number is 0.74, 0.89 and
  0.56 (p < 0.001, < 0.001 and 0.015). Calcium lactate stays flat (ρ = −0.37, p = 0.13), and
  AlSi10Mg, which was refilled partway through, shows no clear trend (ρ = 0.37, p = 0.10). Except for
  that refill, each run is one load of one tube, so trial order goes with how full the tube was, and
  each run ended when the tube ran dry or the beaker reached its limit. The spread between trials of
  one load is therefore not the spread between loads or between augers.

## Repeats across printed copies of the auger

The meeting also proposed running repeats across a few separately printed copies of the same auger,
since the doser is hard to clean out completely and most experiments span several augers anyway.
[`repeats_across_augers.md`](repeats_across_augers.md) proposes how: three copies per powder, each
used for one powder only, two weighed loads per copy on different days, a priming trial and a
direct tap measurement at the start of each load, and the copy, load and fill logged on every row.

## Files

- [`fit_feed_factor.py`](fit_feed_factor.py) reproduces the notebook's fit, the direct estimates, the
  corrected fit and the endpoint slope for the 111 trials the notebook lists, and writes the two CSVs.
  It reads the trials from the pinned commit `401815e`, or from `--data-dir` (the notebook's
  `stepped-tilt-trials/` folder).
- [`fits_per_trial.csv`](fits_per_trial.csv), one row per trial:
  - `in_medians`, `note`: 0 and the reason for the six trials left out of the powder medians.
  - `final_mass_g`: the settled mass at the end (the post-roll's median).
  - The feed factor four ways, side by side: `nb_theta0` (the notebook's fit), `fixed_theta0_g_per_rev`
    (the corrected fit), `ep_theta0_g_per_rev` (the endpoint slope) and `ep_theta0_tapcorr_g_per_rev`
    (the endpoint slope with `theta1` taken off for each bulk tap; blank for sodium sulfate).
  - `ep_g_per_rev`: the endpoint slope without `sin(tilt)`. `ep_end_from`: which frame ends the bulk.
    `ep_start_g`, `ep_end_g`, `ep_mass_g`: the two endpoints and the mass between them. The
    revolutions and taps between them are `bulk_revs`, `bulk_revs_sin` and `bulk_taps`.
  - `nb_theta1`: the notebook's tap yield. `nb_printed0`, `nb_printed1`: what it prints (`exp`).
    `nb_rms_g`: its RMS error. `nb_input_corr`: the correlation of its two inputs.
  - `bulk_*`, `fine_*`, `tap_*`: per stage, the mass added (`_mass_g`, settled), auger revolutions
    (`_revs`), revolutions × `sin(tilt)` (`_revs_sin`) and taps (`_taps`). `bulk_g_per_rev`,
    `bulk_g_per_rev_sin` and `bulk_g_per_bulk_tap` are the bulk's ratios. `tap_g_per_tap` is the tap
    stage's yield, blank if it had fewer than 3 taps.
  - `fixed_theta1_g_per_tap`, `fixed_tau_s`, `fixed_rms_g`: the rest of the corrected fit.
- [`fits_per_powder.csv`](fits_per_powder.csv): per powder, the medians and ranges of each fit; the
  endpoint slope's median, IQR, mean, SD, CV and pooled value (`ep_theta0_pooled`: all of a powder's
  bulk mass ÷ all of its revolutions × `sin(tilt)`); and the number of negative trials per method,
  over every trial (`*_negative`) and over the trials in the medians (`*_negative_in_medians`). The
  `all` row totals the counts.
- [`plot_why.py`](plot_why.py) draws [`why_the_fit_is_off.png`](why_the_fit_is_off.png), and
  [`plot_endpoint.py`](plot_endpoint.py) draws [`endpoint_slope.png`](endpoint_slope.png), both from
  `fits_per_trial.csv` (they need matplotlib).
- [`repeats_across_augers.md`](repeats_across_augers.md): the plan for repeats across printed copies.

Re-run from anywhere in a checkout:

```bash
git fetch origin claude/issue-130-20260721-1807
python data/assimilation/feed-factor-fit/fit_feed_factor.py      # needs numpy, pandas
python data/assimilation/feed-factor-fit/plot_why.py             # needs matplotlib too
python data/assimilation/feed-factor-fit/plot_endpoint.py
```

## The same fix in the notebook

```python
import re

def stage_inputs(df):
    """Inputs for each step i-1 -> i: the command in force at row i-1, over that interval."""
    t = df["t_s"].to_numpy()
    revs = df["auger_rpm"].to_numpy()[:-1] / 60 * np.diff(t)
    # tap stage: the auger turns 15 deg per cycle, but auger_rpm reads 25 for ~2.5 s
    tap = (df["stage"] == "tap").to_numpy()[:-1]
    turns = df["events"].fillna("").map(lambda e: sum(map(float, re.findall(r"auger rotate ([\d.]+) deg", e))))
    revs[tap] = turns.to_numpy()[:-1][tap] / 360
    sin_tilt = np.sin(np.deg2rad(df["tilt_deg"].to_numpy()))[:-1]
    return t, revs * sin_tilt, np.diff(df["taps_cum"].to_numpy())

def lag(x, t, tau):
    """What the balance shows while x lands in the cup (first-order lag)."""
    y = np.zeros_like(x, dtype=float)
    for k in range(1, len(x)):
        y[k] = y[k-1] + (1 - np.exp(-(t[k] - t[k-1]) / tau)) * (x[k] - y[k-1])
    return y

def grams_per_tap(df):
    """Taps act alone only in the tap stage: mass it added / taps in it."""
    s = df["stage"].to_numpy()
    i = np.where(s == "tap")[0]
    if len(i) == 0:
        return np.nan                                   # the dose ended before the tap stage
    n = df["taps_cum"].iloc[i[-1]] - df["taps_cum"].iloc[i[0] - 1]
    end = df.loc[s == "post", "mass_g"].median() if (s == "post").any() else df["mass_g"].iloc[i[-1]]
    return (end - df["mass_g"].iloc[i[0] - 1]) / n if n >= 3 else np.nan

def feed_factor(df, theta1, taus=(0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5)):
    """theta0 (g/rev at sin(tilt) = 1) with theta1 fixed, and the lag tau that fits best."""
    t, a, b = stage_inputs(df)
    A, B, Y = np.r_[0, np.cumsum(a)], np.r_[0, np.cumsum(b)], df["mass_g"].to_numpy()
    best = None
    for tau in taus:
        la, lb = lag(A, t, tau), lag(B, t, tau)
        theta0 = la @ (Y - theta1 * lb) / (la @ la)     # the least-squares optimum, in closed form
        cost = np.linalg.norm(theta0 * la + theta1 * lb - Y)
        if best is None or cost < best[2]:
            best = (theta0, tau, cost)
    return best

def endpoint_slope(df):
    """theta0 from the bulk's two resting ends: the mass between them / revs * sin(tilt) between them."""
    s, m = df["stage"].to_numpy(), df["mass_g"].to_numpy()
    i = np.where(s == "bulk")[0]
    ended_trial = i[-1] + 1 < len(s) and s[i[-1] + 1] == "post"      # a stall, or a dose done in the bulk
    end = np.median(m[s == "post"]) if ended_trial else m[i[-1]]    # else: the end of the bulk's settle wait
    t, a, _ = stage_inputs(df)
    return (end - m[i[0] - 1]) / a[i[0] - 1:i[-1]].sum()           # the steps that end inside the bulk

def load(f):
    return pd.read_csv(f).dropna(subset=["mass_g"]).reset_index(drop=True)   # AlSi10Mg trial 26 ends on an OL frame

files = [root + "calcium-lactate/" + f for f in calcium_lactate_trials]
theta1 = np.nanmedian([grams_per_tap(load(f)) for f in files])          # one per powder
theta0 = [feed_factor(load(f), theta1)[0] for f in files]
print(theta1, np.median(theta0))                     # print theta itself, not np.exp(theta)
print(np.median([endpoint_slope(load(f)) for f in files]))              # the endpoint slope, no fit at all
```

For sodium sulfate `grams_per_tap` returns NaN for every trial, so pass `theta1 = 0` to
`feed_factor`. These medians include the trials where nothing came out. Leave those out to match the
table: AlSi10Mg goes from 0.087 to 0.113 g/rev, salt stays at 0.091.
