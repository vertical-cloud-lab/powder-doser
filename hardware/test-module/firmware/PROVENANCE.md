# Provenance of the rig's driver stack

The test scripts in this folder run on the Pico with `mpremote run` and import the
Pico's resident modules. Until now those modules were only on unmerged branches. The
files below are byte-identical copies (`git cat-file -p <blob>`) of the versions that
ran. Each one's sha256 prefix is given so it can be checked against the run logs.
The powder battery ran in three versions, which are all kept here; see
[Powder battery: three versions](#powder-battery-three-versions).

| file | source (branch, PR) | commit | commit date (UTC) | ran in | how we know |
|---|---|---|---|---|---|
| `main_three_phase.py` | `claude/issue-164-20260922-1928` (PR #166), `hardware/test-module/firmware/trickle_tap/main_three_phase.py` | `8276020` | 2026-09-22 | Pico root: stepped-tilt trials 18–20 Nov 2026, fixed-tilt dose 24 Nov. Pico `/trickle_tap`: the optimization campaign and the production doses (Al 4047, salt), from 29 Sep. | sha256 `6b2111e1b2447096…`. Every one of the 18 session logs in `data/stepped-tilt-trials/` and `data/fixed-tilt-dose/` records `main_three_phase_sha16,6b2111e1b2447096`. PR #166's `docs/optimization/campaign-setup.md` records the 29 Sep `/trickle_tap` upload, checked by sha256. |
| `config.py` | `claude/issue-164-20260922-1928` (PR #166), `data/trickle-tap/2026-09_pico-flash-backup/pico-root-code/config.py`, copied off the Pico's flash root on 29 Sep | `a10a647` | 2026-09-29 | November trials (hash-checked). Consistent with every battery run, 4 Aug – 15 Sep. | sha256 `69a463bb65ade44a…`, which the 18 November logs record as `config_sha16`. It is PR #100's `config.py` (`d3a42d7`, 2026-07-09) except `SERVO_DEFAULT_DEG = 0` (PR #100 has 90). The 13 `META,config.*` values that every battery run logs (4 Aug – 15 Sep) match this file. No network settings or credentials are in it. |
| `scale.py` | `claude/issue-116-20260820-1431` (issue #116 run branch, no PR). PR #166's `trickle_tap/scale.py` is the same file. | `ea333e0` | 2026-08-20 | Everything from 20 Aug on: battery runs from 20 Aug, Block G/H 3–15 Sep, PI trim 8 Sep, balance disturbance 15 Sep, the campaign, November trials | sha256 `b5cdd5f6bf46a72b…`, which the 18 November logs record as `scale_sha16`. The 20 Aug end-of-day rig check (`docs/rig-checks/2026-08-20-end-of-day-salt-reload-check.md` on `claude/issue-116-20260915-1622`) lists the Pico's `scale.py` at 9863 bytes, sha256 `b5cdd5f6bf46`. |
| `balance_filter.py` | `claude/issue-116-20260820-1732` (issue #116 run branch, no PR). PR #166's `trickle_tap/balance_filter.py` is the same file. | `b4ef8b8` | 2026-08-20 | Imported by `main_three_phase.py` for its bracketed dose reads (from 3 Sep) and by the battery_version 2–3 `powder_battery.py` (20 Aug – 15 Sep); November trials | sha256 `4d7a9560d48a9042…`, which the 18 November logs record as `balance_filter_sha16`. The 20 Aug rig check gives 15907 bytes, sha256 `4d7a9560d48a`. It is included because `main_three_phase.py` imports it. Without it the doser falls back to `read_stable()`, which is not the read path that ran. |
| `tic.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `147e505` | 2026-06-08 | Every test (it drives the auger's Tic T500) | No log hashes it. It is the only `tic.py` this rig has had in the repo's history. It is unchanged on PR #100 up to its head `d3a42d7`, and PR #154 (`dd46a2a`) and PR #166 (`1da6ec4`) carry byte-identical copies. The 20 Aug rig check and the 24 Nov README list `tic.py` on the Pico, but without a hash. Every Tic method that `main_three_phase.py`, `main.py` and the scripts call is in this file. |
| `drv2605.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `3a65656` | 2026-05-29 | Imported only by `main.py`'s `Vibration`. The DRV2605L never answered in these tests: every battery run that included Block F logged `META,vib,unavailable` and skipped it. | No log hashes it. The `main.py` in the 29 Sep flash copy is PR #100's, and PR #100 carries this `drv2605.py` unchanged to `d3a42d7`. The only other version (`a385b23`, 2026-06-23, which adds `realtime()`) is only on PR #61's branch. This folder's `main.py`, which is the rig's, doesn't call `realtime()`. |
| `tests/_keypress.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `3a65656` | 2026-05-29 | No test in the paper. It is the keystroke helper that `tests/test_stepper.py` imports. | It is the only MicroPython version, and PR #100 carries it unchanged to `d3a42d7`. `tests/test_stepper.py` on main (9 Jun 2026) imports it. |
| `main.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `d3a42d7` | 2026-07-09 | Resident on the Pico through the battery runs (4 Aug – 15 Sep) and still there on 29 Sep. Every `powder_battery` version imports it for Block F's `Vibration`, and `characterize.py` for `Stepper`, `Tap` and `Servo`. | sha256 `b2891640ab254a1e…`. The Pico's flash copy of 29 Sep (`pico-root-code/main.py` in `a10a647`) is this file without its final newline. See [`main.py` and `dosing.py`](#mainpy-and-dosingpy). |
| `dosing.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `46641ab` (unchanged to `d3a42d7`) | 2026-07-02 | Loaded by `main.py`, which imports it at module level. Its `Doser` backs only `main.py`'s `g <grams>` REPL command; the closed-loop doses in the paper ran `main_three_phase.ThreePhaseDoser`. | sha256 `e986a8c94d2e5124…`. No log hashes it. PR #100 is the only branch that has it. `main.py` can't load without it, and it did load in every battery run (see below). |

## Earlier versions that ran

The hardware driver classes in `main_three_phase.py` (`Stepper`, `Servo`, `Tap`,
`Scale`) are byte-identical in every version from PR #124's (`3d99974`, 13 Jul) to the
one here. So the scripts that use only the drivers run the same driver code with this
file as they did then: `pid_dose.py`, `stop_response.py`, `tap_characterize.py`,
`afterflow_*.py`, `lowrpm_quantum.py`, `kf_bangbang.py`, `pi_trickle_trim.py` and
`balance_disturbance.py`. Only `ThreePhaseDoser` and the default `PHASE1_BULK` dict
changed between versions. `powder_battery.py`'s Block G/H doses use `ThreePhaseDoser`
(with their own frozen phase dicts). So do the November scripts, which need this build
because they read `last_halt` and earlier builds don't have it.

| tests | `main_three_phase.py` | `scale.py` | `balance_filter.py` |
|---|---|---|---|
| PID doses (29–30 Jul), three-phase doses (30 Jul), tap characterization (31 Jul), stop response (7 Aug), battery_version 1 runs (4–12 Aug), afterflow battery and phase (12–13 Aug), low-rpm quantum and KF bang-bang (17 Aug) | The build kept only on the Pico. Closest record: `2d8db3b`, committed "as found on the Pico" on 3 Sep (sha256 `b6b246da2078`). The phase defaults and thresholds that the 30 Jul three-phase log prints match `2d8db3b`'s, not PR #124's. | `642a366`, PR #100's (`af3bc0c` committed it as found on the device on 20 Aug). `zero()` sent `Z` with a 500 ms settle. | not on the rig |
| battery_version 2 runs (20–21 Aug) | same | `ea333e0` | `8aa9ef3`'s first version (17:42 UTC) for the 17:56–18:24 salt run, `b4ef8b8` (18:30) for the rest |
| Block H, 3 Sep 16:35 and 17:04 | `2d8db3b` (`read_stable()` reads; these runs lost doses to scale-error, which led to the next row) | `ea333e0` | `b4ef8b8` |
| Battery 3 Sep 21:40 – 15 Sep (Block G/H), PI trim (8 Sep), balance disturbance (15 Sep) | `3a8ca8d` (3 Sep 21:40 UTC). Its logs record `config.dose_read_path,bracket` and `config.dose_max_baseline_g,10.0`. The intermediate `44b5d5a` had 0.020. | `ea333e0` | `b4ef8b8` |
| Campaign and production doses from 29 Sep (in `/trickle_tap`), November trials (Pico root) | `8276020` (this file) | `ea333e0` | `b4ef8b8` |

To re-run a summer Block G dose exactly, use
`git show 2d8db3b:hardware/test-module/firmware/main_three_phase.py`, or `3a8ca8d:` for
runs after 3 Sep 21:40 UTC.

## `main.py` and `dosing.py`

This folder's `main.py` is now the rig's: PR #100's `main.py` at `d3a42d7` (9 Jul 2026).
It replaces the `main.py` that main had (`da8c001`, 15 Jun 2026), which was never on the
rig. The evidence:

- The Pico's flash copy from 29 Sep (`pico-root-code/main.py` in `a10a647`) is this file
  without its final newline (23344 bytes against 23345; the code is identical).
- Every `powder_battery` version imports it as the "resident PR #100 firmware" for Block
  F's `Vibration` probe. In all 32 committed battery raw logs (4 Aug – 15 Sep) that import
  worked: `main.Vibration()` printed `[vib] DRV2605L unavailable ([Errno 5] EIO)`, and
  the battery's own "vibration bring-up failed" message, which an import error would
  print, never appears. This `main.py` imports `config`, `dosing`, `scale` and `tic` when
  it loads, so `dosing.py` was on the Pico too.
- `dosing.py` is PR #100's, last changed in `46641ab` (2 Jul) and unchanged to
  `d3a42d7`. PR #100 is the only branch that has it. No test in the paper calls it: the
  closed-loop doses ran `main_three_phase.ThreePhaseDoser`, and `dosing.Doser` only backs
  `main.py`'s `g <grams>` REPL command.

The old `main.py` is not kept beside it, because nothing on main needs it:
`characterize.py` uses `Stepper`, `Tap` and `Servo`, the battery scripts use
`Vibration`, both versions have all four classes, and every test passes with the rig's
version. The old file is still at `git show da8c001:hardware/test-module/firmware/main.py`.

## Powder battery: three versions

`powder_battery.py` ran in three versions. Each run logs its version as
`META,battery_version,N` in the raw serial log, and the run document records it as
`parameters.battery_version`. All three are in this folder, unmodified:

- `powder_battery.py` is version 3 (3–15 Sep), which produced the Block G and H doses.
- `powder_battery_v1.py` (4–12 Aug) and `powder_battery_v2.py` (20–21 Aug) sit beside it.

The host capture script starts a run by sending `import powder_battery`, so to run an
older version, copy it to the Pico under that name:
`mpremote cp powder_battery_v1.py :powder_battery.py`. The pre-flight works the same way:
`mpremote cp battery_preflight_v1.py :battery_preflight.py`.

| file | version | source | code that ran | runs (folders in `data/battery/`) | evidence |
|---|---|---|---|---|---|
| `powder_battery_v1.py` | 1 | main's `powder_battery.py`, unchanged (blob `a2120b4`, sha256 `344f60089be207cb…`) | `b4945d3` (5 Aug 19:08 UTC) for the last 7 runs. The first 4 ran the earlier code of `15c3ca5` (29 Jul). This file differs from `b4945d3`'s only in comments edited on 1 and 10 Oct (the Python syntax trees are identical). | 11 runs, 4–12 Aug. `15c3ca5` code: `20260804T204316Z_brown-rice-flour`, `20260804T211422Z_white-rice-flour`, `20260804T224937Z_brown-rice-flour`, `20260805T145725Z_sodium-alginate`. `b4945d3` code: `20260805T185305Z_brown-rice-flour`, `20260805T200002Z_calcium-lactate`, `20260805T215252Z_carboxymethyl-cellulose`, `20260806T140254Z_xanthan-gum`, `20260806T145120Z_salt`, `20260811T183043Z_alsi10mg`, `20260812T215154Z_salt` | `META,battery_version,1` in the 9 raw logs, and `parameters.battery_version` `1` in the two runs without a raw log (4 Aug 22:49 and 5 Aug 18:53). `b4945d3` added the end-of-run tilt park, which logs `META,park_tilt_deg,0.0`. That line is in every run from 5 Aug 18:53 on (for that run, in its run document; the commit that recorded the run followed it by 16 minutes) and in none of the four earlier runs. |
| `powder_battery_v2.py` | 2 | `b4ef8b8` (20 Aug 18:30 UTC, `claude/issue-116-20260820-1732`), blob `36f779e`, byte-identical | this file, for all 8 runs | 8 runs, 20–21 Aug: `20260820T175631Z_salt`, `20260820T192224Z_sodium-sulfate`, `20260820T214823Z_silicon-110-200`, `20260821T151337Z_alsi10mg`, `20260821T161838Z_silicon-325`, `20260821T170712Z_barium-chloride`, `20260821T182705Z_fumed-silica`, `20260821T192031Z_salt` | `META,battery_version,2` in the 7 raw logs, and `parameters.battery_version` `2` for the 21 Aug AlSi10Mg run (no raw log). The 20 Aug end-of-day rig check (`docs/rig-checks/2026-08-20-end-of-day-salt-reload-check.md` on `claude/issue-116-20260915-1622`) lists the Pico's `powder_battery.py` at 42480 bytes, sha256 `a4b4b5eb06d1`, which is this file. Every v2 run also logs the best-effort tare (`META,tare,…`, or `parameters.tare`), which only this revision emits; the first version 2 code (`8aa9ef3`, 17:42) didn't have it. The 17:56 salt run's document records `git_commit` `8aa9ef3` because the capture stores the host checkout's HEAD, but its log has the `tare` lines, and `b4ef8b8` committed this code together with that run's results. |
| `powder_battery.py` | 3 | head of `claude/issue-116-20260915-1622` (last touched by `f754450`), blob `323fb7d` | `44b5d5a` (3 Sep 20:53 UTC) for the last 14 runs. The 3 Sep 16:35 and 17:04 salt runs ran the earlier code of `5c1a527` (3 Sep 16:12). This file differs from `44b5d5a`'s only in comments edited on 1 and 10 Oct (identical syntax trees). | 16 runs, 3–15 Sep. `5c1a527` code: `20260903T163527Z_salt`, `20260903T170437Z_salt`. `44b5d5a` code: `20260903T214049Z_salt`, `20260904T001821Z_salt`, `20260904T190011Z_white-rice-flour`, `20260904T203727Z_xanthan-gum`, `20260908T172730Z_carboxymethyl-cellulose`, `20260908T194201Z_carboxymethyl-cellulose`, `20260909T185352Z_sodium-alginate`, `20260909T225206Z_calcium-lactate`, `20260910T133932Z_sodium-sulfate`, `20260910T170858Z_barium-chloride`, `20260910T194447Z_alsi10mg`, `20260910T212920Z_silicon-325`, `20260915T025556Z_silicon-110-200`, `20260915T164228Z_salt-demo` | `META,battery_version,3` in all 16 raw logs. `44b5d5a` added the echo of the doser's read path, `META,config.dose_read_path,…`. It is in all 14 runs from 3 Sep 21:40 on (as `bracket`) and in neither of the two earlier salt runs, which read through `read_stable()` (see the table above). No log or rig check records a hash of version 3. |

To re-run one of the earlier code revisions exactly, use
`git show 15c3ca5:hardware/test-module/firmware/powder_battery.py` (the first four
version 1 runs) or `git show 5c1a527:hardware/test-module/firmware/powder_battery.py`
(the first two version 3 runs).

### Pre-flight

| file | source | ran with | evidence |
|---|---|---|---|
| `battery_preflight_v1.py` | main's `battery_preflight.py`, unchanged: `9d65cdb` (4 Aug 22:52 UTC), blob `77b9c6d`, sha256 `32f53a0e06df…` | version 1 runs from 4 Aug 22:49 on, and the 5 Aug pre-flight folder `20260805T211216Z_carboxymethyl-cellulose_preflight` | It was added that evening with the cohesion-versus-blockage diagnostic and was not changed until version 2. |
| `battery_preflight.py` | head of `claude/issue-116-20260915-1622`, which is `b4ef8b8`'s (20 Aug 18:30 UTC), blob `84f6ffc`, sha256 `e48c3a749bf3…` | every version 2 and version 3 run, and the 10 Sep pre-flight folder `20260910T231950Z_silicon-110-200_preflight` | The 20 Aug rig check lists the Pico's `battery_preflight.py` at 7107 bytes, sha256 `e48c3a749bf3`, which is this file. No later commit on any branch changes it. The version at `8aa9ef3` (17:42) aborted three sessions with `scale-unreadable` before the tare fix, and none of them produced a run. |

Neither pre-flight imports `powder_battery`. Pre-flight results go into each run
document by hand (`--preflight-json`), so their fields don't identify the revision; the
dates do.

### Capture (host side)

The capture scripts don't run on the Pico; they parse its serial stream on the bench
host. They are kept side by side because replacing main's would break a test on main:
main's `scripts/powder_battery_capture.py` carries issue #148's bench-video stamp, which
`scripts/tests/test_stream_reference.py` checks, and the version 2 and 3 captures come
from a branch that never had it.

| file | source | captured | evidence |
|---|---|---|---|
| `scripts/powder_battery_capture.py` | main's, unchanged: the version 1 capture of `3aed5b6` (5 Aug 21:31 UTC, blob `b068b24`) plus the bench-video stamp of `8c9d8a1` (1 Sep) | No committed run as it stands. Its version 1 base captured the 5 runs from 5 Aug 21:52 to 12 Aug. | The stamp came after the last version 1 run, and this file has neither the version 2 quality columns nor Block H. The only run documents with a `video` block (3 Sep 21:40 and 4 Sep 00:18) got it from a later backfill (`0604674`), and their dose CSVs have the `block` column that only the version 3 captures write. |
| `scripts/powder_battery_capture_v2.py` | `266b07b` (21 Aug 16:43 UTC), blob `781579c` | version 2 runs of 21 Aug 17:07, 18:27 and 19:20 | Commit order. The capture of `b4ef8b8` (blob `14fc8ad`), which differs only in not accepting `--preflight-json` as inline JSON, captured or rebuilt (`--from-raw`) the five version 2 runs before them. |
| `scripts/powder_battery_capture_v3.py` | head of `claude/issue-116-20260915-1622`, which is `3d48d2c`'s (3 Sep 17:23 UTC), blob `f577db7` | the 12 version 3 runs from 4 Sep 19:00 on | Each of their run documents has `dose_summary.n_no_actuation`, which `3d48d2c` added. The 3 Sep 16:35 and 17:04 runs were captured by `5c1a527`'s capture (blob `8107e9f`), which added Block H parsing; the 3 Sep 21:40 and 4 Sep 00:18 documents also lack `n_no_actuation`, which fits that earlier capture. |

Each run document records its `schema_version`, which places the earlier version 1
captures: `15c3ca5`'s (schema 1) for the runs of 4 Aug 20:43 and 21:14, `9d65cdb`'s
(schema 1) for 4 Aug 22:49 and 5 Aug 14:57, and `ab1f5ed`'s (schema 2) for 5 Aug 18:53
and 20:00.

**Replay check.** `scripts/powder_battery_capture_v3.py --from-raw` rebuilds every one
of the 32 committed raw logs (9 version 1, 7 version 2, 16 version 3). Every trial,
poll, dose, summary and retry value it writes matches the committed CSVs. The only
differences are that version 1 trial and dose files gain the later columns (empty
quality columns, and a `block` column on doses), and that the timeline's wall-clock
columns differ, because the raw log carries only device time. So the version 3 capture
can re-derive every run, and the data don't depend on which capture revision ran.
`--from-raw` writes its output next to the log it reads, so run it on a copy, or it
overwrites the run's committed files.

### Tests

- `sim/test_powder_battery.py` is version 3's test from the #116 run branch.
  `sim/test_powder_battery_v2.py` is `b4ef8b8`'s, and `sim/test_powder_battery_v1.py`
  is main's. Each imports its own battery version and the capture that went with it.
- `sim/test_battery_preflight.py` (unchanged) tests `battery_preflight.py`, and
  `sim/test_battery_preflight_v1.py` is the same test pointed at
  `battery_preflight_v1.py`.
- `sim/test_balance_filter.py` and `sim/test_three_phase_reads.py` come from the #116
  run branch head; they pass against this folder's `main_three_phase.py` (`8276020`).
- `scripts/tests/test_powder_battery_capture_v2.py` and `_v3.py` are those captures'
  own tests; `scripts/tests/test_powder_battery_capture.py` (unchanged) tests main's.

Only the import lines, and the `Run:` line in each docstring, differ from the source
files.
