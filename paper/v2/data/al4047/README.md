# Al 4047 doses for the atomizer (30 Sep – 20 Oct 2026), for the paper

Ten closed-loop doses of Al 4047 powder, made in the lab's own ultrasonic atomizer, into an 8 g
atomizer charge and two atomizer cups of a composition spread (byu-vcl PR #232). Each was run by
the dose executor (`scripts/opt_dose_capture.py`, `--mode production`) with settings from the salt
optimization campaign (PR #166). Between them the agent ran hand-driven steps (reverse turns, an
A/B test, a stepwise dose, a top-up) through `rig_cmd.py`, `unclog_dose.py` and `topup.py`.

`trials.csv`, `charges.csv` and the SI tables `paper/v2/tables/table_al4047.tex` (tbl:al4047) and
`paper/v2/tables/table_al4047_charges.tex` (tbl:al4047charges) are built by
[`build_al4047.py`](build_al4047.py) from the raw records in `data/opt/` (their origin is in
[`data/opt/PROVENANCE.md`](../../../../data/opt/PROVENANCE.md)):

- `data/opt/production-al4047-9fxeqt/zero/`: the 8 g charge (PR #166).
- `data/opt/production-al4047-atomizer-cups/zero/`: the 7.5 and 15 wt% cups (issue #186).

From these the script reads the trial JSONs, the executor's raw serial logs (the aim, every `set`
echo, the RESULT line, the bulk polls), the raw logs of the hand-driven sessions
(`serial_readback_*.log`: every command and scale read) and the step outputs (`*.out`). It does not
use the `manual_trial_*.json` documents, which were rebuilt from the same logs with hand-entered
ledgers.

**Values that no machine recorded are in [`operator_inputs.csv`](operator_inputs.csv)**, one row
each, with its `kind` (operator weighing, computed elsewhere, reconstructed, other) and `source`
(file and line in this repository, or the issue or pull-request comment). The script reads them
from there only: the two cup masses, the computed plug, the 10.3 mg leak, the operator's weighing of
the filled 15 wt% cup, the two composition targets, the assumption that the 0.0765 g on the balance
before the last dose was powder, and the two check weighings that were never made (blank).

```
python3 paper/v2/data/al4047/build_al4047.py            # rebuild, and print the record behind each number
python3 paper/v2/data/al4047/build_al4047.py --check    # exit 1 if an output is out of date
python3 paper/v2/data/al4047/build_al4047.py --records /path/to/data/opt
```

Standard library only, no network, no git. Everything is computed and checked before anything is
written. The two `.tex` files hold the whole float, for `\input{v2/tables/table_al4047}` and
`\input{v2/tables/table_al4047_charges}` in `paper/si.tex`.

## How the masses are read

- **Stable read**: what `rig_cmd.read_stable` returned, three consecutive ST reads within 0.3 mg.
  The script finds them in the raw logs and checks them against the 161 `STABLE` lines of the three
  step outputs.
- **`readback_g`**: the first stable read after the dose. On 30 Sep the executor took plain reads
  with no three in agreement, so there it is their median less the dose's software baseline
  (3.4918 − 0.0013 and 4.19155 − 0.00095 g; the mean would give 4.1907 g).
- **`delivered_g`**: the dose's RESULT `final_g`, except for 3e7490c2 (no RESULT line), de4dd913,
  d737cec5 and 9480b818, which show the readback, as the first version of this table did, because
  their container's ledger counts that reading. `result_final_g` and `readback_g` give both; they
  differ by 0.7, 6.7 and 0.5 mg for the last three.
- **Container ledgers** (`ledger` column):
  - 8 g charge: the three delivered masses.
  - 7.5 wt% cup: the operator's 0.0103 g leak, then for each tare the last stable read before the
    next dose tared the balance: 0.2028, 0.0029 and 2.8272 g (f6a3403f and the hand-driven steps).
  - 15 wt% cup: the operator's weighing, 42.5053 − 37.2151 = 5.2902 g, which replaces the balance's
    5.3120 g for the first three doses and the steps between them; the 0.0765 g read on the
    operator's zero before 5851b6d6, counted as the agent counted it (set `cup15_prezero_is_powder`
    to 0 to leave it out: 6.4911 g, 14.85 wt%); and 5851b6d6 with its top-up, 1.2009 g.
- **Targets**: powder / (cup + plug + powder) = 7.5 or 15 wt%, so powder = w / (1 − w) × (cup +
  plug): 0.075 / 0.925 × (32.5074 + 4.995) = 3.0407 g and 0.15 / 0.85 × 37.2151 = 6.5674 g. The
  8 g charge's target is its first dose's aim.
- **Hand-driven steps**: three blocks, each on one dose's tare. 10-20b (20 Oct, 02:33–02:49 UTC) is
  measured from the stable read at the takeover, 10-20c and 10-20d from their dose's RESULT, as the
  session records' `hand_added_note` says; so 10-20c's 0.4302 g includes 0.8 mg that fell while the
  plate was still at 40° and was eased to 0°. Each block is split at every stable read and each
  piece is labelled by what the auger did (reverse, forward, rocking, stopped) at which plate angle.
- **Closed-loop, hand-driven, other** (charges.csv): the sum of `delivered_g`, the sum of the
  blocks, and the rest (the leak, what settled after a RESULT, the operator's weighing less the
  balance sum, the unconfirmed 0.0765 g), listed in `other_note`.

Masses are decimal, rounded half up. Each net balance figure carries about ±1–2 mg (creep and
re-taring; `data/opt/production-al4047-9fxeqt/README.md:17`).

## Columns

`trials.csv`, one row per executor dose: `trial_uuid8`, `started_utc` (to the second),
`charge`, `campaign_id`; `source_ref` (the branch the record came from) and `source_path` (its
trial JSON); `mode` (three-phase, or bulk-only from the `set bulk_only` echo); `tilt_deg`,
`auger_rpm`, `taps_per_s` (the bulk phase's `set` echoes; taps per second is the commanded cadence,
1000 / (on + off ms), or the measured rate where that fell over 20% short, as for b13e5997 and
f6a3403f); `aim_g`; `status`; `delivered_g`; `error_vs_aim_mg` (blank without a RESULT); `note`;
`result_final_g`; `readback_g`; `delivered_source` (file and line); `taps_per_s_measured` (RESULT
taps / `t_bulk_s`); `trickle_tilt_deg`, `tap_tilt_deg`, `taper_start_g`, `min_rpm`, `boost_s`,
`max_passes`, `timeout_s`; `settings_source` (the lines of the `set` echoes and the aim).

`charges.csv`, one row per container: `charge`, `dates`, `issue`, `target_powder_g`,
`powder_in_cup_g`, `error_mg`, `composition`, `executor_trials`, `hand_driven_steps`;
`target_definition`, `cup_plug_g`, `wt_pct`, `ledger`, `closed_loop_g`, `hand_driven_g`,
`other_g`, `other_note`; `unconfirmed_g`, `powder_without_unconfirmed_g`,
`error_without_unconfirmed_mg`, `wt_pct_without_unconfirmed` (the 15 wt% cup without the 0.0765 g);
`check_weighing` (none was recorded for either cup).

The notes are written in the script; every number in them comes from the records.

## Changes from the hand-assembled version (commit 4012927)

- 3e7490c2: the MemoryError came 100 s into the dose, 94 s into the bulk phase (last bulk poll at
  100.0 s, first at 6.0 s).
- de4dd913: the bulk averaged 11.3 mg/s (4.17293 g in 368.84 s) and ran at 7–17 mg/s over 30 s
  windows, not 11–17 mg/s; the 10° trickle and 15° tap phases let 17.0 mg through (3.5 and
  13.5 mg), not nothing.
- f6a3403f and the 7.5 wt% cup: the 2.8192 g is everything the hand-driven steps of 20 Oct added:
  0.6689 g of reverse turns, 0.6104 g in the A/B test, and 1.5399 g in the stepwise reverse dose.
- cb3096e9 and the 15 wt% cup: of the 0.4302 g, 0.3287 g came from reversing at 0°; the rest came
  from forward turns and rocking at 0°, forward turns at 25°, and settling.
- 5851b6d6: the note gives the cup's powder without the unconfirmed 0.0765 g (6.4911 g).
- New columns as above. CSV fields are quoted only where needed.
- In the SI tables, the "What happened" cells of these four doses say the same, and the caption of
  tbl:al4047charges gives the 15 wt% cup without the 76.5 mg (6.4911 g, −76.3 mg). The other cells
  and captions are as they were inline in `paper/si.tex`; the script's report lists any difference
  from the inline tables.
