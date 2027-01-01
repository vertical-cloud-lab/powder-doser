"""Write numbers.csv for the alloy-composition audit: the hand-checked rows below (values
from recompute_al4047.py / recompute_composition_error.py output, and the read-only GitHub
thread checks noted in each row) plus the 63 table cells from table_cells.py.

Run from the repository root:
    python audit/numbers-check-2027-01-01/alloy-composition/build_numbers_csv.py
Writes only audit/numbers-check-2027-01-01/alloy-composition/numbers.csv.
"""
import contextlib
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import table_cells  # noqa: E402

COLS = ["id", "doc", "line", "paper_text", "quantity", "paper_value", "recomputed_value", "status",
        "rawest_source", "method", "notes"]

B164 = "1eafcdf (origin/claude/issue-164-20260922-1928)"
B186 = "057ad4b (origin/claude/issue-186-20261021-0134)"
A9 = f"{B164}:data/opt/production-al4047-9fxeqt/zero/"
CU = f"{B186}:data/opt/production-al4047-atomizer-cups/zero/"
AS = f"{B164}:data/opt/production-alsi10mg/zero/"
R4047 = "recompute_al4047.py"
RCOMP = "recompute_composition_error.py"

ROWS = [
    # ---------------- main.tex: abstract, figure caption, alloy-workflow section ----------------
    ("M01", "main.tex", 145, "filled atomizer charges with AlSi10Mg and with Al~4047 from our own atomizer",
     "claim: atomizer charges filled", "AlSi10Mg 8 g charge; Al 4047 charge + 2 cups", "AlSi10Mg 7.9928 g; Al 4047 8.0010 / 3.0432 / 6.5676 g",
     "match", AS + "serial_64714f7c*.log; " + A9 + "; " + CU, R4047,
     "True as stated; note that 2.8192 g of the 3.0432 g in the 7.5 wt% cup came from an agent-driven stepwise reverse dose, not a closed-loop dose (see M12)"),
    ("M02", "main.tex", 145, "The doser also ran in a glove box under an AI agent's control", "claim", "ran in glove box", "PR #131 comments of 24 Jul 2026 (agent-run doses); issue #117 notes",
     "summary-only", "GitHub PR #131 thread, issue #117 comment 5074182337 (read-only API); DESIGN-LOG.md e112-e113", "read the threads",
     "No raw serial log of the glove-box session is committed (the agent's reply says logs were kept on the Pi)"),
    ("M03", "main.tex", 257, "A request (22:36 UTC)", "request time", "22:36 UTC", "22:36:30 UTC", "match",
     "PR #166 comment created_at (GitHub API, read-only)", "gh api issues/166/comments", "Consistent with trial 64714f7c start 22:43:13 UTC"),
    ("M04", "main.tex", 257, "the agent's reply, completed at 22:53 UTC", "reply time", "22:53 UTC", "22:53:27 UTC (updated_at; created 22:37:36 as placeholder)", "match",
     "PR #166 comment updated_at (GitHub API, read-only)", "gh api issues/166/comments", "Trial 64714f7c ended 22:48:50 UTC"),
    ("M05", "main.tex", 257, "after the 315~s dose", "dose time", "315 s", "314.54 s (RESULT t_total_s; firmware summary 'in 315.0s')", "match",
     AS + "serial_64714f7c-c9ed-4ebe-887f-87a7e9bc16b0.log (RESULT line)", R4047, ""),
    ("M06", "main.tex", 257, "8~g of AlSi10Mg for an atomizer charge, 29 September 2026", "target, date", "8 g; 29 Sep 2026", "8.0000 g; started 2026-09-29T22:43:13Z", "match",
     AS + "trial_64714f7c*.json", R4047, ""),
    ("M07", "main.tex", 378, "In late September 2026, with settings from a separate optimization of the controller", "settings source", "separate optimization", "salt campaign salt-20260929T014732Z point bo-005", "match",
     AS + "trial_64714f7c*.json covariates.profile_source", R4047, ""),
    ("M08", "main.tex", 378, "it weighed 7.993~g of AlSi10Mg for an 8~g request", "delivered mass", "7.993 g", "7.99277 g (settled_final_g; -7.23 mg)", "match",
     AS + "serial_64714f7c*.log RESULT / trial JSON", R4047, "README also cites five later reads of 7.992-7.998 g that are not in the committed serial log (summary-only)"),
    ("M09", "main.tex", 378, "which the lab's ultrasonic atomizer then turned into new powder", "claim: charge atomized", "atomized", "no record in this repository", "untraceable",
     "none found (atomizer runs are presumably in byu-vcl)", "grep of repo and git history", ""),
    ("M10", "main.tex", 378, "Al~4047 powder made by the same atomizer", "powder origin", "made by lab atomizer", "trial covariates: 'freshly atomized Al 4047, sample 9fxeqt'", "summary-only",
     A9 + "trial_*.json covariates.powder_note", "read", "No atomizer record in this repository"),
    ("M11", "main.tex", 378, "two cups for a composition spread, at 7.5 and 15 weight percent of the filled cup", "cup compositions", "7.5, 15 wt%", "7.5056, 15.000 wt%", "match",
     CU + "readback logs + README operator masses", R4047, "Inputs cup 32.5074 g, plug 4.995 g (computed), cup+plug 37.2151 g are summary-only (README)"),
    ("M12", "main.tex", 378, "Each container was filled by a sequence of closed-loop doses, ten in all", "claim / count", "10 closed-loop doses fill each container",
     "10 doses (3+3+4), but closed-loop doses put only 0.2140 g (7.0%) into the 7.5 wt% cup; 2.8192 g (92.6%) came from the agent's stepwise reverse dose",
     "overstatement", CU + "serial_readback_20261020.log, serial_readback_20261020b.log, dose_rev_20261020b.out", R4047,
     "Next sentence mentions hand-driven steps, but the 7.5 wt% cup was essentially filled by them"),
    ("M13", "main.tex", 378, "run by an AI agent on request in the repository", "claim", "agent-run", "PR #166, issue #186 (trial covariates requested_by)", "match",
     A9 + " / " + CU + " trial JSON covariates", "read", ""),
    ("M14", "main.tex", 378, "this powder contained coarse agglomerates that lodged in the 3~mm outlet", "cause", "agglomerates in outlet", "inferred from the 10-20 A/B test (taps alone 0 mg, reverse freed flow)", "match",
     CU + "serial_readback_20261020b.log", R4047, "Inference, not a direct observation"),
    ("M15", "main.tex", 378, "Steeper tilt (60 and 75 deg), faster rotation, and faster tapping did not clear the blockage", "claim", "did not clear", "b13e5997 2.5 mg in 20 s; f6a3403f 7.9 mg in 45 s", "match",
     CU + "serial_b13e5997*.log, serial_f6a3403f*.log RESULT", R4047, ""),
    ("M16", "main.tex", 378, "about 13 reverse turns of the auger with the tube level did", "reverse turns to clear", "about 13", "12.75 turns (7.2 mg) before the first half turn adding >=10 mg", "match",
     CU + "serial_readback_20261020b.log", R4047, ""),
    ("M17", "main.tex", 378, "after which the tube fed 60--80~mg per turn in either direction", "feed per turn", "60-80 mg/turn",
     "A/B test: forward+tap 50.4, reverse+tap 61.2, forward 61.2, reverse 68.0 mg/turn; 82.7 mg/turn in the 8 turns after freeing; stepwise reverse dose median 100 mg/turn",
     "mismatch", CU + "serial_readback_20261020b.log, dose_rev_20261020b.out", R4047, "Minor: forward-with-taps arm was 50 mg/turn; suggest 'about 50-70 mg per turn'"),
    ("M18", "main.tex", 378, "a single bulk dose fed 1.10~g at about 25~mg~s$^{-1}$ without stalling", "mass, rate", "1.10 g, ~25 mg/s",
     "1.1028 g; 26.3 mg/s from first poll to end (22.9 over t_total 48.07 s); front-loaded: 0.594 g in the first 4.3 s, then about 16 mg/s to the halt",
     "match", CU + "trial_5851b6d6*.json telemetry, serial_5851b6d6*.log RESULT", R4047, "Average is right; the flow was not steady"),
    ("M19", "main.tex", 378, "8.0010~g (target 8.0000~g)", "8 g charge total", "8.0010 g", "8.00092 (median readback) / 8.00104 (mean readback) g", "match",
     A9 + "serial_readback_20260930.log, serial_*.log baselines, RESULT", R4047, "3.4905 + 4.1906 + 0.31985; de4dd913 readback crept 1.1 mg"),
    ("M20", "main.tex", 378, "3.0432~g (3.0407~g)", "7.5 wt% cup powder, target", "3.0432 g; 3.0407 g", "3.0432 g; 3.04074 g", "match",
     CU + "serial_readback_20261020.log / 20261020b.log; README (0.0103 g leak, cup and plug masses)", R4047, "0.0103 g leak and the cup/plug masses are summary-only; plug mass is computed, not weighed"),
    ("M21", "main.tex", 378, "6.5676~g (6.5674~g)", "15 wt% cup powder, target", "6.5676 g; 6.5674 g", "6.5676 g; 6.56737 g", "match",
     CU + "serial_readback_20261020d.log; README (operator weighings 42.5053 and 37.2151 g)", R4047,
     "Counts a 0.0765 g pre-dose balance reading as powder in the cup (README's assumption; the check weighing it asked for is not recorded); otherwise 6.4911 g (-76.3 mg)"),
    ("M22", "main.tex", 378, "that is, within 2.5~mg or 0.08\\% of the target", "max container error", "2.5 mg; 0.08%", "+1.0, +2.5 (2.46), +0.2 mg; max 0.082%",
     "overstatement", CU + "serial_readback_20261020d.log; README", R4047,
     "Numbers reproduce, but the 15 wt% cup's figure rests on an unverified 76.5 mg assumption and a 21.8 mg balance-vs-weighing correction; the stated +/-1-2 mg does not cover that"),
    ("M23", "main.tex", 378, "reversing the auger is a simple, effective way to clear an outlet", "lesson (generalization)", "effective",
     "Worked once (10-20: 12.75 turns freed the outlet); failed on 10-20 evening: 50 reverse turns fed 6.5 mg/turn and never jumped; a person then cleared the auger",
     "overstatement", CU + "unclog_dose_20261020c.out, serial_readback_20261020c.log", R4047, "Suggest 'reversing the auger cleared one of the two blockages'"),
    ("M24", "main.tex", 380, "on 24 July 2026 ... glove box ... University of Utah", "date/place", "24 Jul 2026", "PR #131 comments dated 2026-07-24; issue #117 notes same day", "summary-only",
     "GitHub PR #131 and issue #117 threads (read-only)", "read", ""),
    ("M25", "main.tex", 380, "Team members typed requests to an AI agent in a GitHub issue", "where requests were typed", "a GitHub issue", "PR #131 ('Data collection for optimization problem'), a pull request", "mismatch",
     "issue #117 comment 5074182337 ('the Claude pings live in #131'); gh api pulls/131", "read", "Trivial wording: 'a GitHub pull request thread'"),
    ("M26", "main.tex", 380, "The first 1~g dose of salt needed two runs of the controller and ended 4.4~mg short", "glove-box salt dose", "2 runs; -4.4 mg",
     "pass 1 timeout 0.9012 g (603 s), pass 2 0.0944 g; total 0.9956 g, -4.4 mg", "summary-only", "agent reply in PR #131, 2026-07-24T17:19Z (no committed log)", "read", ""),
    ("M27", "main.tex", 380, "In the smallest auger, chunks of a solid norbornene monomer dispensed well, whereas in the 10~mL auger ... AIBN ... appeared to clog and delivered nothing",
     "glove-box outcomes", "as stated", "notes: '1 mL auger ... norbornene worked well'; '10 mL auger ... AIBN may have clogged, preventing dispensing'", "summary-only",
     "issue #117 comment 5074182337; DESIGN-LOG.md e112", "read", "Nominal 1/10 mL; main.tex 264 gives 3.3 and 9.2 mL for the two smaller augers"),
    ("M28", "main.tex", 380, "Static charge ... made salt cling ...; vibration slowly loosened the nuts until the gears no longer meshed", "glove-box observations", "as stated", "issue #117 notes item [4]; DESIGN-LOG.md e113; static video link", "summary-only",
     "issue #117; DESIGN-LOG.md", "read", ""),
    ("M29", "main.tex", 323, "the composition error of an equimolar five-component blend is 0.5 atomic percent (one standard deviation)", "SD uniform", "0.5 at%", "0.516 at%", "match",
     "definition (SI Eq. comperror)", RCOMP, ""),
    ("M30", "main.tex", 323, "with a worst case of 1.6 atomic percent", "worst case", "1.6 at%", "1.600 (linear) / 1.6495 (exact)", "match", "definition", RCOMP, "SI table gives 1.65 (exact)"),
    ("M31", "main.tex", 323, "the aluminium-rich blends planned for our alloy work, in batches of 10--500~g, stay near 0.4 atomic percent even in the worst case", "worst case, Al-rich blends", "near 0.4 at%",
     "Al-5Mn-2Cr-2Zr-0.5Ti 0.398-0.413 at%; Al-24Si-0.1Mg (also Al-rich, from the workflow, SI table) 1.55 at%", "overstatement", "definition; composition_error_table.tex", RCOMP,
     "SI limits the 0.4 at% claim to the planned Al-Mn-Cr-Zr(-Ti) family and says Al-24Si behaves like the equimolar blend; the main text drops that"),
    ("M32", "main.tex", 323, "the as-dosed composition is known to within 0.1 atomic percent", "recorded-mass SD", "<=0.1 at%", "max 0.077 at% (10 g equimolar, 5 mg); 0.0015 at 0.1 mg", "match", "definition", RCOMP, ""),
    ("M33", "main.tex", 323, "directed energy deposition from elemental powders has shifted it by 5--10 atomic percent", "literature value", "5-10 at%", "not recomputed", "not-checked",
     "paper/composition_error/composition_error_lit.answer.md (Chen 2020: Al 10-15 vs 20 at%)", "literature", "Outside raw-data scope; Edison summary is consistent"),
    ("M34", "main.tex", 420, "The Al~4047 doses used a bulk-only mode added for them: the tube at 40 deg, the auger at 100~rpm with two taps per second", "mode/settings", "all Al 4047 doses",
     "8 of 10 bulk-only (3e7490c2, de4dd913 three-phase); of the 8, b13e5997 60 deg/109 rpm/3.5 taps/s and f6a3403f 75 deg/109 rpm/4.2 taps/s", "overstatement",
     A9 + " and " + CU + " serial logs ([set] echoes)", R4047, "SI Section states this correctly; minor"),
    ("M35", "main.tex", 420, "slowing linearly over the last 100~mg", "taper window", "100 mg",
     "100 mg (min 20 rpm) for 56a01060; 100 mg for b13e5997, f6a3403f; 500 mg (min 15 rpm) for a5fdadaa, cb3096e9, d737cec5, 9480b818, 5851b6d6", "mismatch",
     A9 + " and " + CU + " serial logs ([set] bulk_taper_start_g)", R4047, "Minor methods detail"),
    ("M36", "main.tex", 420, "speeding up again whenever flow stopped for 3~s", "boost window", "3 s", "bulk_boost_s 3.0 in all 8 bulk-only doses", "match", "serial logs [set] echoes", R4047, ""),
    ("M37", "main.tex", 420, "the recent flow rate times 0.83~s (the measured time for which powder keeps falling after the auger stops)", "tau_afterflow", "0.83 s", "0.8338 s in all 10 doses", "match",
     "serial logs [set] tau_afterflow_s", R4047, "Measured on salt (README: 'salt fit'), not on Al 4047"),
    ("M38", "main.tex", 427, "The doser has filled atomizer charges with AlSi10Mg (7.993~g for 8~g)", "delivered mass", "7.993 g", "7.99277 g", "match", AS + "serial_64714f7c*.log", R4047, ""),
    ("M39", "main.tex", 427, "and with Al~4047 from our own atomizer (each container within 2.5~mg of its target)", "max container error", "<=2.5 mg", "+1.0, +2.5, +0.2 mg (15 wt% conditional on the 0.0765 g assumption)",
     "overstatement", CU + "serial_readback_20261020d.log; README", R4047, "Same caveat as M22"),
    ("M40", "main.tex", 456, "Data ... including ... the atomizer dose records ... are available in the powder-doser repository ... and in its archived release on Zenodo", "data availability",
     "atomizer records in repo and release", "v1.0.0 (0c5f113) and main contain only paper/v2/data/al4047/{README,charges,trials}; the raw serial logs, trial documents and readback logs (and the AlSi10Mg 8 g record) are only on unmerged branches",
     "overstatement", "git ls-tree v1.0.0; branches claude/issue-164-20260922-1928, claude/issue-186-20261021-0134", "git ls-tree", "Raw records would be lost if the branches are deleted; not in the Zenodo archive"),
    ("M41", "main.tex", 176, "It was tested on gas-atomized AlSi10Mg and on Al~4047 from our own atomizer", "claim", "tested on both", "AlSi10Mg (campaign + 8 g); Al 4047 ten doses", "match", A9 + "; " + CU, R4047, ""),
    # ---------------- si.tex: comparison table and Al 4047 section ----------------
    ("S01", "si.tex", 385, "tested on gas-atomized AlSi10Mg and on Al~4047 from our own atomizer", "claim", "tested", "as M41", "match", A9 + "; " + CU, R4047, ""),
    ("S02", "si.tex", 446, "Tested at 50~mg to 2~g, and at 8~g for atomizer charges", "tested masses", "8 g charges", "AlSi10Mg 8 g; Al 4047 8 g, plus cups of 3.04 and 6.57 g", "match", A9 + "; " + CU, R4047, "The cups were 3-7 g, not 8 g"),
    ("S03", "si.tex", 880, "an 8~g charge for the atomizer (30 September 2026)", "date", "30 Sep 2026", "trials 20:58-21:51 UTC 2026-09-30", "match", A9 + "trial JSON", R4047, ""),
    ("S04", "si.tex", 881, "two cups of a composition spread at 7.5 and 15 weight percent of the cup and its plug", "definition", "wt% of the cup and its plug", "powder/(cup+plug+powder) = 7.5056, 15.000 wt%", "mismatch",
     "README target tables", R4047, "Wording: 'of the filled cup' (main text, table caption); 15% of cup+plug alone would be 5.58 g, not 6.5674 g"),
    ("S05", "si.tex", 882, "(19--20 October 2026)", "dates", "19-20 Oct", "a5fdadaa 2026-10-19T23:24Z ... 5851b6d6 2026-10-20T22:15Z", "match", CU + "trial JSON", R4047, ""),
    ("S06", "si.tex", 884, "a team member cleared the auger on 20 October and weighed the cup", "claim", "cleared and weighed", "README: operator cleared auger, weighed cup+plug+powder 42.5053 g", "summary-only", "source README (issue #186)", "read", ""),
    ("S07", "si.tex", 886, "first with the three-phase controller and then with a bulk-only mode", "modes", "three-phase then bulk-only", "3e7490c2, de4dd913 three-phase; the other 8 bulk_only=True", "match", "serial logs [set] echoes", R4047, ""),
    ("S08", "si.tex", 893, "a slow trickle of about 1~mg~s$^{-1}$", "rate", "~1 mg/s", "1.04 mg/s (a5fdadaa after the first 6 s)", "match", CU + "trial_a5fdadaa*.json telemetry", R4047, ""),
    ("S09", "si.tex", 894, "then nothing at 60 and 75 deg with faster rotation and tapping", "delivery", "nothing", "2.5 mg in 20 s; 7.9 mg in 45 s", "match", CU + "serial_b13e5997*, serial_f6a3403f* RESULT", R4047, "Near-nothing (0.1-0.2 mg/s)"),
    ("S10", "si.tex", 895, "gave way after about 13 reverse turns at 0 deg", "reverse turns", "about 13", "12.75", "match", CU + "serial_readback_20261020b.log", R4047, ""),
    ("S11", "si.tex", 896, "the tube then fed 60--80~mg per turn in either direction", "feed per turn", "60-80 mg/turn", "50.4-68.0 mg/turn in the A/B test; 82.7 right after freeing", "mismatch", CU + "serial_readback_20261020b.log", R4047, "As M17"),
    ("S12", "si.tex", 896, "On 20 October the flow faded again over three doses", "claim", "faded", "cb3096e9 2.2421 g, d737cec5 2.2496 g, 9480b818 0.3901 g; first-20 s rates 40, 16, 4 mg/s", "match", CU + "trial JSON telemetry", R4047, ""),
    ("S13", "si.tex", 898, "a single dose fed 1.10~g at about 25~mg~s$^{-1}$", "mass, rate", "1.10 g, ~25 mg/s", "1.1028 g, 23-26 mg/s average", "match", CU + "trial_5851b6d6*.json", R4047, "As M18"),
    # ---------------- SI Table tbl:al4047 ----------------
    ("T01", "si.tex", 904, "Aim ... (often 100~mg short of the remainder, to be finished by hand-driven steps)", "aim rule", "often 100 mg short", "4 of 10 (cb3096e9, d737cec5, 9480b818, 5851b6d6); a5fdadaa 40 mg short; 2 at a fixed 0.5 g; 3 at the full remainder", "match", "serial logs '>> g' lines", R4047, ""),
    ("T02", "si.tex", 905, "delivered is the mass over the dose's own tare", "definition", "over own tare", "column mixes the firmware's final reading (a5fdadaa, b13e5997, f6a3403f, cb3096e9, 5851b6d6, 56a01060) and later stable reads (3e7490c2, de4dd913, d737cec5 +6.7 mg, 9480b818 +0.5 mg)", "match",
     "serial logs RESULT + readback logs", R4047, "Both are over the dose's tare; basis differs by up to 6.7 mg"),
    ("T03", "si.tex", 913, "3e7490c2 ... 8.0000 ... 3.4905 ... no result", "aim/delivered/status", "8.0000 / 3.4905 / no result", "8.0000 / 3.49052 (mean of 5 reads 3.4914-3.4922 minus +1.3 mg baseline) / no RESULT line", "match", A9 + "serial_3e7490c2*.log, serial_readback_20260930.log", R4047, ""),
    ("T04", "si.tex", 913, "A telemetry memory error ended the dose 100~s into the bulk phase", "time", "100 s into bulk", "MemoryError after poll at elapsed 100.0 s of the dose; bulk began at 6.0 s, so about 94 s into the bulk phase", "rounding", A9 + "serial_3e7490c2*.log", R4047, "100 s into the dose"),
    ("T05", "si.tex", 914, "de4dd913 ... 4.5095 ... 4.1906 ... cycle budget", "aim/delivered/status", "4.5095 / 4.1906 / cycle budget", "4.5095 (=8-3.4905) / 4.19055 (median) or 4.19067 (mean) of readback minus +0.95 mg / cycle-budget (RESULT 4.18989)", "match", A9 + "serial_de4dd913*.log, serial_readback_20260930.log", R4047, ""),
    ("T06", "si.tex", 914, "The bulk fed 11--17~mg~s$^{-1}$", "bulk rate", "11-17 mg/s", "8.6-16.0 mg/s in 60 s windows; 11.4 mg/s overall (4.163 g in 364 s)", "mismatch", A9 + "serial_de4dd913*.log bulk polls", R4047, "Minor; suggest '9-16 mg/s (11 on average)'"),
    ("T07", "si.tex", 914, "a partial clog let nothing through at the shallower fine and tap tilts", "post-bulk gain", "nothing", "fine +3.5 mg, tap +13.5 mg (240 tap cycles, 8 nudges); +17.6 mg to the readback", "overstatement", A9 + "serial_de4dd913*.log", R4047, "Source README itself says 'added about 14 mg'; suggest 'almost nothing (about 14 mg in 7 min)'"),
    ("T08", "si.tex", 915, "56a01060 ... 0.3189 ... 0.3199 ... ok ... 65~s; the charge totalled 8.0010~g", "aim/delivered/status/time", "0.3189 / 0.3199 / ok / 65 s", "0.3189 / 0.31985 / ok / 64.99 s; total 8.0009-8.0010", "match", A9 + "serial_56a01060*.log RESULT", R4047, ""),
    ("T09", "si.tex", 916, "a5fdadaa ... 2.9904 ... 0.2028 ... stalled ... 86~mg in 6~s, then about 1~mg~s$^{-1}$", "aim/delivered/status/rates", "2.9904 / 0.2028 / stalled / 86 mg, 1 mg/s", "2.9904 / 0.2028 / stalled / 86.5 mg in 6.2 s, then 1.04 mg/s", "match", CU + "serial_a5fdadaa*.log, trial JSON telemetry", R4047, "Stable read 0.2035 g on 10-19, 0.2028 g on 10-20"),
    ("T10", "si.tex", 917, "b13e5997 ... 60 deg, 109 rpm, 3.5 taps/s ... 0.5000 ... 0.0025 ... stalled", "settings/aim/delivered", "60 deg,109 rpm,3.5/s; 0.5000; 0.0025", "60 deg, 108.8 rpm, 3.46 taps/s; 0.5000; 0.0025 (0.0029 stable later)", "match", CU + "serial_b13e5997*.log RESULT", R4047, ""),
    ("T11", "si.tex", 918, "f6a3403f ... 75 deg, 109 rpm, 4.2 taps/s ... 0.0079 ... 13 reverse turns ... added 2.8192~g", "settings/delivered/turns/mass", "75 deg,109 rpm,4.2/s; 0.0079; 13; 2.8192 g", "75 deg, 108.9 rpm, 4.22 taps/s; 0.0079 (0.0083 later); 12.75 turns; 2.8272-0.0080 = 2.8192 g", "match", CU + "serial_f6a3403f*.log, serial_readback_20261020b.log", R4047, ""),
    ("T12", "si.tex", 919, "cb3096e9 ... 6.4674 ... 2.2421 ... stalled ... Flow fell to about 1~mg~s$^{-1}$ in 2--3~min", "aim/delivered/rate", "6.4674 / 2.2421 / ~1 mg/s in 2-3 min", "6.4674 / 2.2421 (stable 2.2427-2.2431) / 1.5 mg/s at 150-180 s, 0.8 at 180-210 s", "match", CU + "serial_cb3096e9*.log, trial telemetry", R4047, ""),
    ("T13", "si.tex", 919, "reversing at 0 deg then added 0.4302~g", "hand-driven gain", "0.4302 g by reversing at 0 deg", "0.4302 g total, of which 0.3286 g from reverse turns at 0 deg and 0.1007 g from forward half turns/rocking at 0 deg and forward turns at 25-30 deg", "mismatch", CU + "serial_readback_20261020c.log, unclog_dose_20261020c.out", R4047, "Minor wording: 'reversing, rocking and forward turns at 0-25 deg then added 0.4302 g'"),
    ("T14", "si.tex", 920, "d737cec5 ... 3.7951 ... 2.2496 ... timeout ... 300~s limit", "aim/delivered/status", "3.7951 / 2.2496 / timeout 300 s", "3.7951 / 2.2496 stable (RESULT 2.2429) / timeout at 300.77 s", "match", CU + "serial_d737cec5*.log, serial_readback_20261020c.log", R4047, ""),
    ("T15", "si.tex", 921, "9480b818 ... 1.5455 ... 0.3901 ... stalled ... Each restart began slower", "aim/delivered/claim", "1.5455 / 0.3901 / slower", "1.5455 / 0.3901 stable (RESULT 0.3896) / first-20 s 40, 16, 4 mg/s", "match", CU + "serial_9480b818*.log, trial telemetry", R4047, ""),
    ("T16", "si.tex", 922, "5851b6d6 ... 1.1012 ... 1.1028 ... ok ... 48~s; a stepwise top-up at 40 deg added 0.0981~g", "aim/delivered/time/top-up", "1.1012 / 1.1028 / 48 s / 0.0981 g", "1.1012 / 1.1028 / 48.07 s / 1.2009-1.1028 = 0.0981 g (22 steps summed 97.3 mg)", "match", CU + "serial_5851b6d6*.log, topup_20261020d.out, serial_readback_20261020d.log", R4047, ""),
    ("T17", "si.tex", 903, "The ten closed-loop Al~4047 doses", "count", "10", "10 trial documents / RESULT-bearing serial logs (3e7490c2 without RESULT)", "match", A9 + "; " + CU, R4047, ""),
    # ---------------- SI Table tbl:al4047charges ----------------
    ("C01", "si.tex", 939, "8~g atomizer charge & 30 Sep 2026 & 8.0000 & 8.0010 & +1.0 & 3 & none", "row", "8.0000 / 8.0010 / +1.0 / 3", "8.0000 / 8.0009-8.0010 / +0.9 to +1.0 / 3", "match", A9, R4047, ""),
    ("C02", "si.tex", 940, "7.5~wt\\% cup & 19--20 Oct 2026 & 3.0407 & 3.0432 & +2.5 & 3", "row", "3.0407 / 3.0432 / +2.5 / 3", "3.04074 / 3.0432 / +2.46 / 3", "match", CU + "readback logs; README", R4047, "Target uses the computed plug (4.995 g); 0.0103 g leak summary-only"),
    ("C03", "si.tex", 941, "15~wt\\% cup & 20 Oct 2026 & 6.5674 & 6.5676 & +0.2 & 4", "row", "6.5674 / 6.5676 / +0.2 / 4", "6.56737 / 6.5676 / +0.23 / 4", "match", CU + "serial_readback_20261020d.log; README", R4047, "Conditional on the 0.0765 g assumption (see C04)"),
    ("C04", "si.tex", 931, "Each net mass carries about $\\pm$1--2~mg", "uncertainty", "+/-1-2 mg",
     "15 wt% cup: +/-76.5 mg hinges on whether a 0.0765 g pre-dose reading was powder in the cup (no check weighing recorded); the balance sum had already overstated the operator's weighing by 21.8 mg", "overstatement",
     CU + "serial_readback_20261020d.log; README '2026-10-20, 22:11-22:22 UTC'", R4047, "Disclose the assumption or record the check weighing (43.7827 g expected)"),
    ("C05", "si.tex", 940, "7.5~wt\\% cup target 3.0407 and powder 3.0432 (operator-side inputs)", "cup 32.5074 g, plug 4.995 g, leak 0.0103 g", "used in 3.0407 / 3.0432",
     "only in the source README (cup weighed by the operator; plug computed in byu-vcl PR #232; leak read from the livestream 0.0107 settling to 0.0103)", "summary-only",
     CU.replace("zero/", "README.md") + " (2026-10-19 and 2026-10-20 sections)", "read", "Balance readings in the same ledger are raw (readback logs)"),
    ("C06", "si.tex", 941, "15~wt\\% cup target 6.5674 and powder 6.5676 (operator-side inputs)", "cup+plug 37.2151 g; cup+plug+powder 42.5053 g", "used in 6.5674 / 6.5676",
     "only in the source README (operator weighings reported in issue #186)", "summary-only",
     CU.replace("zero/", "README.md") + " (2026-10-20 21:03 and 22:11 sections)", "read", ""),
    # ---------------- SI composition-error text ----------------
    ("E01", "si.tex", 951, "a feedstock built from several passing doses of 100~mg or more is also within $\\pm$5\\%", "claim", "within 5%", "sum of |m_k - t_k| <= 0.05 sum t_k", "match", "algebra", "by hand", ""),
    ("E02", "si.tex", 958, "delta x_k = sum_f S_kf eps_f, S_kf = (m_f/N)(c_fk/M_k - x_k sum_j c_fj/M_j)", "equation", "Eq. comperror", "re-derived; numerically equals finite differences of x_k", "match", "definition", RCOMP, ""),
    ("E03", "si.tex", 963, "For pure elements, delta x_i = x_i(eps_i - sum_j x_j eps_j)", "equation", "as stated", "follows from Eq. comperror", "match", "definition", "by hand", ""),
    ("E04", "si.tex", 964, "|delta x_i| = 2x_i(1-x_i)L", "worst case formula", "as stated", "follows", "match", "definition", "by hand", ""),
    ("E05", "si.tex", 965, "this is 1.6 atomic percent, or 1.65 without the linear approximation", "worst case", "1.6 / 1.65", "1.600 / 1.6495", "match", "definition", RCOMP, ""),
    ("E06", "si.tex", 967, "the standard deviation is 0.52 atomic percent", "SD uniform", "0.52", "0.5164", "match", "definition", RCOMP, ""),
    ("E07", "si.tex", 971, "Batch size only decides which limit applies, so the dosing columns barely change with it", "claim", "barely change", "only Al-5Mn 10 g differs (0.41 vs 0.40 at%; Ti at the 10% limit)", "match", "definition", RCOMP, ""),
    ("E08", "si.tex", 972, "each element of the equimolar blend stays within one atomic percent in 97\\% of simulated blends", "Monte Carlo probability", "97%",
     "96.8-96.9% for each element taken alone; all five within 1 at% in 84.4% of blends (200k draws)", "overstatement", "definition", RCOMP,
     "Ambiguous: reads as 'in 97% of blends every element is within 1 at%'; suggest 'each element, taken alone, ... in 97% ...; all five in 84%'"),
    ("E09", "si.tex", 974, "The measured errors of accepted doses give a standard deviation of 0.40 atomic percent", "SD measured", "0.40", "0.3952 (RMS 2.209% at 1 g from raw DOSE lines)", "match", "data/battery/*/raw_serial_*.log DOSE lines", RCOMP, "Validity flag from doses_all.csv"),
    ("E10", "si.tex", 975, "and 0.08 atomic percent for the three research-relevant powders", "SD measured, research", "0.08", "0.077 (RMS 0.431% of 9 accepted 1 g doses)", "match", "raw DOSE lines", RCOMP, ""),
    ("E11", "si.tex", 976, "The aluminium-rich blends we plan to make, such as Al-5Mn-2Cr-2Zr-0.5Ti, stay near 0.4 atomic percent even in the worst case", "worst case", "near 0.4", "0.398-0.413", "match", "definition", RCOMP, "Family at maximum solute levels, so an upper bound for that family"),
    ("E12", "si.tex", 977, "The Al-24Si test blend behaves like the equimolar blend", "comparison", "like equimolar", "worst 1.55 vs 1.65 at%; SD 0.54 vs 0.52", "match", "definition", RCOMP, ""),
    ("E13", "si.tex", 981, "For a 10~g batch, this is 0.002 atomic percent at 0.1~mg and 0.08 atomic percent at 5~mg", "recorded-mass SD", "0.002 / 0.08", "0.00154 / 0.0770", "match", "definition", RCOMP, ""),
    ("E14", "si.tex", 985, "supplier ranges for the silicon and AlSi10Mg powders put the 100~g Al-24Si blend anywhere from 23.6 to 24.8~wt\\% Si", "Si range", "23.6-24.8 wt%",
     "not derivable from committed files; reproduced by Si purity 98-99.5% and AlSi10Mg 9-11% Si (23.64-24.77); with 100% Si the top is 24.87", "untraceable", "none committed (byu-vcl thermo-calc note named in composition_error.py)", RCOMP, ""),
    ("E15", "si.tex", 987, "directed energy deposition from elemental powders has shifted compositions by 5--10 atomic percent", "literature", "5-10 at%", "not recomputed", "not-checked", "literature", "", ""),
    ("E16", "paper/figures/data/composition_error_table.tex", 6, "measured root-mean-square error of accepted doses (7.0\\%, 2.1\\%, and 2.2\\% at 50~mg, 200~mg, and 1~g)", "RMS inputs", "7.0 / 2.1 / 2.2%",
     "6.997 / 2.115 / 2.209% (14, 18, 24 accepted doses)", "match", "data/battery/*/raw_serial_*.log DOSE lines (95 of 99 valid doses; the 4 without a raw line are not accepted)", RCOMP, ""),
    ("E17", "paper/figures/data/composition_error_table.tex", 6, "Al-24Si-0.1Mg (made from Al, Si, and AlSi10Mg for atomization trials)", "blend label vs inputs", "Al-24Si-0.1Mg",
     "the recipe used (38.164 Al / 20.304 Si / 41.547 AlSi10Mg, AlSi10Mg at Si 10, Mg 0.325 in the script) is Al-24.46Si-0.135Mg", "mismatch", "paper/figures/data/composition_error.py FEEDSTOCK/BLENDS", RCOMP,
     "Label only; errors change by <0.01 at% over the AlSi10Mg spec range"),
    ("E18", "paper/figures/data/composition_error_table.tex", 6, "Each feedstock is dosed within its acceptance limit (+/-10% of its mass below 100 mg, +/-5% at or above)", "limit rule", "as stated", "same rule reproduced (Ti 50 mg in the 10 g batch at 10%)", "match", "definition", RCOMP, ""),
]


def main():
    out = os.path.join(HERE, "numbers.csv")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        table_cells.main()
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for r in ROWS:
            assert len(r) == len(COLS), r[0]
            w.writerow(r)
        for row in csv.reader(io.StringIO(buf.getvalue())):
            w.writerow(row)
    # counts
    import collections
    with open(out) as fh:
        rows = list(csv.DictReader(fh))
    c = collections.Counter(r["status"] for r in rows)
    print(len(rows), dict(c))


if __name__ == "__main__":
    main()
