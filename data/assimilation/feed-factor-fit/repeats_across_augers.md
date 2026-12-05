# Repeats across separately printed copies of the auger: a plan

For [#210](https://github.com/vertical-cloud-lab/powder-doser/issues/210) and the trials on
[PR #131](https://github.com/vertical-cloud-lab/powder-doser/pull/131). The 2026-12-04 meeting noted
that the doser is hard to clean out completely, and that experiments on many powders use several
augers anyway. So rather than insisting on one auger, repeats should run across a few separately
printed copies of the same auger. This is a proposal for how to spread them. Nothing here has run yet.

"Copy" means one printed auger tube. The tube turns, holds the powder, and is refilled between runs,
so each copy is its own hopper too.

## What the trials so far say

- **Each powder's repeats come from one load of one tube.** Each stepped-tilt run put 18–27 trials
  through a single load (AlSi10Mg's was refilled once, after it ran dry). Their spread is the spread
  within a load: an endpoint-slope CV of 2.5 % for calcium lactate, 3.4 % for xanthan gum, 7.7 % for
  sodium sulfate, 16 % for salt and 27 % for AlSi10Mg. It doesn't measure a second load or a second
  copy.
- **Within a load, the feed factor drifts.** From the first third of a run to the last, the endpoint
  slope rose 40 % for salt, 20 % for sodium sulfate and 8 % for xanthan gum (see the
  [README](README.md#the-endpoint-slope-2026-12-04-meeting)). Trial order goes with how full the tube
  is.
- **The first trial after loading only primes the tube.** AlSi10Mg trials 1 and 21 (the first after a
  refill) each delivered under 3 mg while the powder worked its way to the outlet.
- **A load ends with a trial or two that stall as the tube runs dry** (salt 25–27, AlSi10Mg 18–20).
  The other runs stopped first, when the beaker reached its limit.
- **Copies may differ a lot, but the one comparison so far can't say by how much.** On 2026-11-19 a
  newly printed tube gave 65 mg in a flow probe that gave 515 mg on the old tube the day before, and
  none of its 9 salt trials reached 1 g. With the old tube back on, 24 of 27 trials did. But the
  fill, the packing and the protocol (80 rpm with taps) changed too. The new tube was also opaque, so
  the camera couldn't show the salt in it, and whether it came from the same file and filament as the
  old tube isn't recorded.
- **Which tube ran isn't recorded.** The trial CSVs have no auger column. The 19a run's MongoDB
  documents name the tube (`auger: "new tube, installed 2026-11-19"`), but the AlSi10Mg, calcium
  lactate and barium chloride READMEs give the old tube's empty mass (56.716 g) "if it's the old
  tube".

## The plan

### 1. Print the copies as one batch

- Same file at a pinned commit, same printer and nozzle, same slicer profile and orientation, same
  spool. At about 57 g a tube (the old tube's empty mass), 15 copies take about 0.85 kg, which is one
  1 kg spool.
- Give each copy an ID printed on the part (`A01`, `A02`, ...) and a row in a ledger such as
  `data/augers.csv`: ID, file and commit, printer, nozzle, spool, print date, empty mass, outlet
  check, powder.
- Weigh each copy as it comes off the printer, and set aside any that stands out from the batch.
  Check the outlet's diameter with pin gauges or drill-bit shanks: small printed holes vary, and the
  outlet limits the flow.

### 2. One powder per copy, for good

- A copy only ever holds one powder, so it never needs a full clean. Leftover powder of the same
  kind doesn't matter. Label each copy with its powder, and store it with that powder, bagged with
  desiccant.
- That takes cross-contamination out of the data without anyone having to clean a tube out.
- Optional: before a copy gets its powder, run 3 trials of one free-flowing reference that blows out
  cleanly (dry glass beads, for example) on every copy. That gives each copy a feed factor on a common
  powder, to compare copies across powders.

### 3. Three copies per powder, two loads each, on different days

Per powder: 3 copies × 2 loads × (1 priming trial + 5 counted trials) = 36 trials, against the 18–27
trials per powder now, mostly from one load.

- **Each load:** weigh the copy, load a fixed mass (the 6 trials' doses plus the same margin every
  time), and weigh it again. Log the difference as `loaded_g`. Run the priming trial (logged, not
  counted), then the tap measurement (step 4), then the 5 counted trials. At the end of the day,
  pour out what's left, so every load starts the same way.
- **Day 1 runs load 1 of every copy, and day 2 runs load 2,** with the order rotated so that no copy
  always goes first:

  | | first | second | third |
  |---|---|---|---|
  | day 1 | copy 1 | copy 2 | copy 3 |
  | day 2 | copy 3 | copy 1 | copy 2 |

- Swapping powders only means swapping copies and emptying the cup. Nothing has to be cleaned.
- A load is 4–10 minutes of dosing (6 trials, which started every 28–85 s in the stepped-tilt runs,
  and 20 taps), plus the weighing and the swap.

This splits the spread three ways. The copies of one powder differ by the copy effect. The two loads
of one copy differ by the load effect (fill, packing, the day's humidity). Trials within a load differ
by the trial noise. Five counted trials per load are enough to average that noise. At calcium
lactate's 2.5 % CV, a load's mean is good to about 1 % and a copy's (10 trials) to about 0.8 %, so
copies that differ by 3 % or more would stand out. At salt's 16 %, a copy's mean is good to about 5 %.

### 4. Measure the taps on their own at the start of each load

- After the priming trial, with the auger still: 10 taps at 0° (the tap stage's angle) and 10 at 50°
  (the middle of the bulk's 60 → 40° steps), logging the settled balance after each tap. Then empty
  the cup and start the counted trials. This is the meeting's "tap a couple of times, then pour it
  out". It is also what the summer salt test did
  ([`2026-07-31_salt_angles`](https://github.com/vertical-cloud-lab/powder-doser/tree/401815e/data/tap-characterization/2026-07-31_salt_angles)),
  which found 0.34 mg per tap at 0° and 2.5 mg at 50°.
- It gives the tap yield per copy, load and angle, with no auger turn mixed in. That is what the
  endpoint slope needs for its tap correction. The tap stage's per-cycle yield includes a 15° turn,
  which for salt is likely most of it. It also shows whether taps release less as the tube empties.

### 5. Log the copy, the load and the fill on every row

Add `auger_id`, `load_id` and `loaded_g` to the trial CSVs and to the `three_phase_tilt_trial`
documents in MongoDB, and compute `fill_g` (loaded minus dispensed so far) for each trial. At the
moment, which tube ran is only in the 19a run's documents and in README text.

### 6. Analysis

- The endpoint slope per trial, from [`fit_feed_factor.py`](fit_feed_factor.py) as it is, with the
  new columns carried through.
- A mixed model: `ep_theta0 ~ powder + fill_g + (1 | auger_id) + (1 | load_id)`, with a fill slope
  per powder if they differ. statsmodels' `MixedLM` fits it, or it can be written as a Bayesian hierarchical model, which suits the data
  assimilation framing.
- Report each powder's feed factor with an interval that includes the copy spread, the copy and load
  spreads as a percentage of the feed factor, and the fill slope. If the copy spread is similar
  across powders, 5 powders × 3 copies give 10 degrees of freedom (2 per powder) to estimate it.

### 7. Start with a pilot

- Start with calcium lactate and xanthan gum. Their trials repeat best within a load (CV 2.5 % and
  3.4 %), so a difference between copies shows most clearly. That is 6 copies and 72 trials.
- If the copies of each powder agree within about 3 %, two copies per powder are enough from then
  on, and a fresh print can replace a worn copy. If they differ by more, keep three per powder for
  every powder, quote each feed factor with its copy spread, and check whether copy mass or outlet
  size predicts the difference.

## What not to do

- Don't clean a copy and reuse it for another powder.
- Don't run all of a powder's repeats on one load of one copy. The stepped-tilt runs did, so their
  spread is within-load only.
- Don't let the copy line up with run order or day: copy 1 always first, or each copy on its own day.
