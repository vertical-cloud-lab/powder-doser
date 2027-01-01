# ai-counts: findings (auditor's report, unverified)

The harness did not let the auditor write this file, so the coordinator saved it from the
auditor's final report. Which findings survived the coordinator's own check is in
[`../REPORT.md`](../REPORT.md). Per-row detail: `numbers.csv` (60 rows). Scripts:
`fetch_github.py` (read-only API pulls, saved in `raw/` with bot post bodies dropped and no
e-mail addresses), `count_requests.py`, `count_commits.py`, `count_copilot_tags.py`,
`count_session_logs.py` (reads the public Zenodo ZIP unpacked under `/tmp/zen-ai-counts`),
`check_design_log.py`.

No number in this scope is wrong. The headline counts reproduce from the raw record: 754
requests, 789 of 877 commits, 496 sessions, 807 / 7,337 / 49,445, 257/147/87/5, 235 threads,
183 log entries, 233 of 300 tagged requests, 11 Zoo prompts. None of the findings below
changes a conclusion.

## Wording

1. **main.tex:239 and si.tex:592, "the coding agent wrote 72"**: 71 of the 72 are GitHub
   Copilot; the other (e015 in `design_log_cad.csv`) is the hackathon's local Claude
   session. Suggested: "AI coding agents wrote 72".
2. **754 requests** (main.tex:403, si.tex:1089, AI-usage figure caption): `build_ai_usage.py`
   gives exactly 754, but not by the caption's definition. It counts any non-bot account as a
   team member (27 requests from four accounts outside the author list: 22 me-madsen, 2
   XZaitzeff, 2 kinstonwithoutg, 1 plampkin), leaves out the summary text of PR reviews
   (29 requests to the agents), and has no date window (the CSV was written 2026-10-01
   04:18 UTC, so "April to September" holds only in Utah time). Read as the caption words it,
   the count is 727-783. The commit share is unaffected: to 30 Sep UTC it is 783/871
   (89.9%); to the build time 789/877 (90%).
3. **The cited Zenodo record's description says "from 30 July"**; the paper's 29 July is
   right (first archived run 2026-07-29 20:01 UTC). `ai_tools_timeline.csv` repeats "30 Jul",
   and its "Opus 4.8 replied in 29 sessions" disagrees with the record's `index.csv` (23,
   which the paper uses). Neither is printed in the paper.

## Could not trace

- main.tex:245, tap collar "three ... iterations": on 10 June PR #51 has three requests to
  Copilot and three agent commits on the solenoid, which fits, but the thread does not say
  the last one failed and the design log does not record those June revisions.
- main.tex:228, hackathon auger "printed on 24 April": no comment states the print date; the
  xanthan-gum result is in a 7 May comment.
- main.tex:216, hackathon "22-24 April": the repository record starts on 23 April.

## Summary-only

- Design-log CAD numbers (76 / 72 / 16 / 13, 41 defects, 30 / 6 / 4 / 1) come from the hand
  coding in `design_log_cad.csv`; every total re-tallies from it. Coverage checks out against
  `DESIGN-LOG.md`: 100 part entries before October, 76 coded plus 25 excluded as stated. "Up
  to October" means "before October"; the last coded entry is 19 Aug.
- The 30 multi-model / 23 Fable 5 + Opus 4.8 sessions come from `index.csv` only.

## Input problem

Row e061 of `design_log_cad.csv` has 15 fields because of an unquoted comma, so
`pandas.read_csv` fails on the file.

## Counts

60 rows: 36 match, 0 rounding, 0 mismatch, 0 overstatement (items 1-2 noted as wording), 18
summary-only, 3 untraceable, 3 not-checked. Not done: the median 11-minute Copilot session
(si.tex:502), the nine-part Fusion playlist (about 3 h), GitHub's 90-day retention, whether
SI Part 2 prints every post, the 16 June and 14 May dates, "four versions in six weeks", and
recoding the 41 defects.
