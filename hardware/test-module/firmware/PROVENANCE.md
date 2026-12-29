# Provenance of the rig's driver stack

The test scripts in this folder run on the Pico with `mpremote run` and import the
Pico's resident modules. Until now those modules were only on unmerged branches. The
files below are byte-identical copies (`git cat-file -p <blob>`) of the versions that
ran. Each one's sha256 prefix is given so it can be checked against the run logs.

| file | source (branch, PR) | commit | commit date (UTC) | ran in | how we know |
|---|---|---|---|---|---|
| `main_three_phase.py` | `claude/issue-164-20260922-1928` (PR #166), `hardware/test-module/firmware/trickle_tap/main_three_phase.py` | `8276020` | 2026-09-22 | Pico root: stepped-tilt trials 18–20 Nov 2026, fixed-tilt dose 24 Nov. Pico `/trickle_tap`: the optimization campaign and the production doses (Al 4047, salt), from 29 Sep. | sha256 `6b2111e1b2447096…`. Every one of the 18 session logs in `data/stepped-tilt-trials/` and `data/fixed-tilt-dose/` records `main_three_phase_sha16,6b2111e1b2447096`. PR #166's `docs/optimization/campaign-setup.md` records the 29 Sep `/trickle_tap` upload, checked by sha256. |
| `config.py` | `claude/issue-164-20260922-1928` (PR #166), `data/trickle-tap/2026-09_pico-flash-backup/pico-root-code/config.py`, copied off the Pico's flash root on 29 Sep | `a10a647` | 2026-09-29 | November trials (hash-checked). Consistent with every battery run, 4 Aug – 15 Sep. | sha256 `69a463bb65ade44a…`, which the 18 November logs record as `config_sha16`. It is PR #100's `config.py` (`d3a42d7`, 2026-07-09) except `SERVO_DEFAULT_DEG = 0` (PR #100 has 90). The 13 `META,config.*` values that every battery run logs (4 Aug – 15 Sep) match this file. No network settings or credentials are in it. |
| `scale.py` | `claude/issue-116-20260820-1431` (issue #116 run branch, no PR). PR #166's `trickle_tap/scale.py` is the same file. | `ea333e0` | 2026-08-20 | Everything from 20 Aug on: battery runs from 20 Aug, Block G/H 3–15 Sep, PI trim 8 Sep, balance disturbance 15 Sep, the campaign, November trials | sha256 `b5cdd5f6bf46a72b…`, which the 18 November logs record as `scale_sha16`. The 20 Aug end-of-day rig check (`docs/rig-checks/2026-08-20-end-of-day-salt-reload-check.md` on `claude/issue-116-20260915-1622`) lists the Pico's `scale.py` at 9863 bytes, sha256 `b5cdd5f6bf46`. |
| `balance_filter.py` | `claude/issue-116-20260820-1732` (issue #116 run branch, no PR). PR #166's `trickle_tap/balance_filter.py` is the same file. | `b4ef8b8` | 2026-08-20 | Imported by `main_three_phase.py` for its bracketed dose reads (from 3 Sep) and by the battery_version 2–3 `powder_battery.py` (20 Aug – 15 Sep); November trials | sha256 `4d7a9560d48a9042…`, which the 18 November logs record as `balance_filter_sha16`. The 20 Aug rig check gives 15907 bytes, sha256 `4d7a9560d48a`. It is included because `main_three_phase.py` imports it. Without it the doser falls back to `read_stable()`, which is not the read path that ran. |
| `tic.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `147e505` | 2026-06-08 | Every test (it drives the auger's Tic T500) | No log hashes it. It is the only `tic.py` this rig has had in the repo's history. It is unchanged on PR #100 up to its head `d3a42d7`, and PR #154 (`dd46a2a`) and PR #166 (`1da6ec4`) carry byte-identical copies. The 20 Aug rig check and the 24 Nov README list `tic.py` on the Pico, but without a hash. Every Tic method that `main_three_phase.py`, `main.py` and the scripts call is in this file. |
| `drv2605.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `3a65656` | 2026-05-29 | Imported only by `main.py`'s `Vibration`. The DRV2605L never answered in these tests: every battery run that included Block F logged `META,vib,unavailable` and skipped it. | No log hashes it. The `main.py` in the 29 Sep flash copy is PR #100's, and PR #100 carries this `drv2605.py` unchanged to `d3a42d7`. The only other version (`a385b23`, 2026-06-23, which adds `realtime()`) is only on PR #61's branch. Neither this folder's `main.py` nor the rig's calls `realtime()`. |
| `tests/_keypress.py` | `copilot/integrate-scale-feedback-loop` (PR #100) | `3a65656` | 2026-05-29 | No test in the paper. It is the keystroke helper that `tests/test_stepper.py` imports. | It is the only MicroPython version, and PR #100 carries it unchanged to `d3a42d7`. `tests/test_stepper.py` on main (9 Jun 2026) imports it. |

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

## `main.py`

The `main.py` in this folder (`da8c001`, 15 Jun 2026) is not the one that was on the
rig. The Pico's flash copy from 29 Sep (`pico-root-code/main.py` in `a10a647`) is PR
#100's `main.py` (`d3a42d7`), identical apart from a missing final newline. That version
also imports `dosing` (PR #100's `dosing.py`, not on main) and `scale`. The scripts here
that import `main` (`powder_battery.py` for its `Vibration` probe, and `characterize.py`)
only use classes that both versions have.
