# Provenance of the September 2026 run reports and stability-check surveys

The 18 run reports `docs/battery-runs/2026-09-*.md` and the 91 balance surveys
`docs/rig-checks/data/2026-09-03_*` to `2026-09-14-*` (pre-run stability checks,
180 s or 240 s each) were copied unchanged from branch
`claude/issue-116-20260915-1622` at commit `f754450`, for issue #239, because the
second-round stability-check table of the paper's SI (`tbl:gate` in `paper/si.tex`)
is compiled from them. Every file's git blob hash matches the source commit.

Before copying, the files were scanned for credentials, IP addresses, host names and
network names. None were found; the reports name environment variables (names only)
and mention that the doser's Raspberry Pi dropped off the lab's remote-access network
during two stability holds.

Images the reports link to under `docs/rig-checks/frames/` were not copied; they stay
on the source branch.
