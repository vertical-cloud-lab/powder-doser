"""Writes numbers.csv (the audit record) next to this script.  The recomputed
values are those printed by recompute.py; this file only tabulates them.

    python audit/numbers-check-2027-01-01/open-loop/write_numbers_csv.py
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
M, S = "main.tex", "si.tex"
TP = "paper/v2/tables/table_powders.tex"
AC = "paper/figures/data/auger_comparison_table.tex"
B = "data/battery/"
RAW = {
    "alsi": B + "20260821T151337Z_alsi10mg/run_alsi10mg.json (no raw log; trials array)",
    "si110": B + "20260820T214823Z_silicon-110-200/raw_serial_silicon-110-200.log",
    "na2so4": B + "20260820T192224Z_sodium-sulfate/raw_serial_sodium-sulfate.log",
    "calac": B + "20260805T200002Z_calcium-lactate/raw_serial_calcium-lactate.log",
    "bacl2": B + "20260821T170712Z_barium-chloride/raw_serial_barium-chloride.log",
    "xan": B + "20260806T140254Z_xanthan-gum/raw_serial_xanthan-gum.log",
    "nacl": B + "20260821T192031Z_salt/raw_serial_salt.log",
    "nacl12": B + "20260812T215154Z_salt/raw_serial_salt.log",
    "cmc": B + "20260805T215252Z_carboxymethyl-cellulose/raw_serial_carboxymethyl-cellulose.log",
    "wrf": B + "20260804T211422Z_white-rice-flour/raw_serial_white-rice-flour.log",
    "alg": B + "20260805T145725Z_sodium-alginate/raw_serial_sodium-alginate.log",
    "brf": B + "20260805T185305Z_brown-rice-flour/run_brown-rice-flour.json (no raw log; trials array)",
    "si325": B + "20260821T161838Z_silicon-325/raw_serial_silicon-325.log",
    "fs": B + "20260821T182705Z_fumed-silica/raw_serial_fumed-silica.log",
}
ALLC = "raw_serial_*.log CSV lines (run JSON for AlSi10Mg and brown rice flour) of the 13 representative round-1 runs"
ALLR1 = "raw_serial_*.log of the 19 round-1 runs in data/battery/2026080*-2026082* (run JSON for the 3 runs without a raw log)"
CM = "protocol C: 6 single-revolution deltas (delta_g) per tilt; mean, SD (ddof=1), SE=SD/sqrt(6); tube tilt = servo/2"
EM = "protocol E: 8 tap deltas at servo 45 (tube 22.5 deg); mean +- SE (SI) or +- SD (Fig. 6b)"

rows = []


def add(doc, line, text, qty, pv, rv, st, src, meth, notes=""):
    rows.append(dict(id=f"OL{len(rows) + 1:03d}", doc=doc, line=line, paper_text=text, quantity=qty,
                     paper_value=pv, recomputed_value=rv, status=st, rawest_source=src, method=meth, notes=notes))


# ---------------- SI Table S (tbl:v2openloop) and powders table ----------------
sit = [  # key, line, name, 0, 22.5, 45, CV, tap(paper), recomputed strings
    ("alsi", 628, "AlSi10Mg", "49 ± 7", "231 ± 13", "339 ± 6", "13", "-1.9 ± 5.0 (italic)",
     "48.93 ± 6.77", "230.95 ± 12.69", "338.93 ± 6.16", "13.46", "-1.91 ± 5.02 (n.r.)"),
    ("si110", 629, "Si -110/+200", "57 ± 7", "211 ± 6", "302 ± 5", "7", "-3.5 ± 2.4 (italic)",
     "57.17 ± 7.09", "210.70 ± 5.99", "302.35 ± 5.40", "6.97", "-3.53 ± 2.35 (n.r.)"),
    ("na2so4", 630, "Sodium sulfate", "51 ± 8", "208 ± 13", "244 ± 12", "15", "9.3 ± 2.8 (roman = resolved)",
     "51.20 ± 7.76", "208.40 ± 13.11", "243.55 ± 11.79", "15.41", "9.34 ± 2.81 (>2SE, but run noise SD 24.3 mg)"),
    ("calac", 631, "Calcium lactate", "47 ± 5", "198 ± 2", "232 ± 3", "2", "20.4 ± 1.0",
     "47.32 ± 4.50", "198.28 ± 1.82", "232.25 ± 2.74", "2.24", "20.36 ± 1.00"),
    ("bacl2", 632, "Barium chloride", "23 ± 4", "185 ± 13", "200 ± 31", "17", "2.1 ± 0.4",
     "23.28 ± 4.47", "184.70 ± 12.94", "200.38 ± 31.32", "17.16", "2.12 ± 0.37"),
    ("xan", 633, "Xanthan gum", "24 ± 2", "161 ± 8", "187 ± 3", "12", "13.6 ± 1.2",
     "23.72 ± 1.99", "161.18 ± 7.94", "186.77 ± 3.01", "12.07", "13.61 ± 1.22"),
    ("nacl", 634, "NaCl", "38 ± 4", "146 ± 11", "265 ± 13", "18", "0.9 ± 0.1",
     "38.00 ± 4.23", "146.48 ± 10.95", "265.17 ± 13.45", "18.32", "0.91 ± 0.06 (12 Aug run; 21 Aug run: -4.10 ± 3.78 n.r.)"),
    ("cmc", 635, "CMC", "2.6 ± 0.5", "26 ± 1", "n.r.", "9", "0.1 ± 0.1 (italic)",
     "2.58 ± 0.50", "26.35 ± 0.98", "9.35 ± 6.00 (n.r.)", "9.11", "0.150 ± 0.109 (n.r.)"),
    ("wrf", 636, "White rice flour", "3.8 ± 0.3", "13 ± 2", "37 ± 7", "37", "0.1 ± 0.1 (italic)",
     "3.75 ± 0.34", "12.78 ± 1.96", "37.15 ± 6.84", "37.49", "0.11 ± 0.07 (n.r.)"),
    ("alg", 637, "Sodium alginate", "0.8 ± 0.2", "9.6 ± 0.3", "11 ± 1", "8", "0.2 ± 0.1",
     "0.750 ± 0.228", "9.58 ± 0.31", "10.87 ± 0.97", "7.93", "0.2375 ± 0.113 (resolved: 0.2375 > 0.2266)"),
    ("brf", 638, "Brown rice flour", "n.r.", "n.r.", "n.r.", "--", "0.2 ± 0.1 (italic)",
     "0.30 ± 0.22 (n.r.)", "0.25 ± 0.23 (n.r.)", "0.20 ± 0.20 (n.r.)", "--", "0.16 ± 0.12 (n.r.)"),
    ("si325", 639, "Si -325", "n.r.", "n.r.", "n.r.", "--", "0.6 ± 0.3 (italic)",
     "0.0 ± 0.0 (n.r.)", "0.0 ± 0.0 (n.r.)", "1.2 ± 1.2 (n.r.)", "--", "0.55 ± 0.33 (n.r.)"),
    ("fs", 640, "Fumed silica", "n.r.", "n.r.", "n.r.", "--", "1.9 ± 0.8 (italic, dagger)",
     "2.5 ± 5.7 (n.r.)", "2.7 ± 5.8 (n.r.)", "5.6 ± 4.1 (n.r.)", "--", "1.85 ± 0.77 (>2SE but run failed screening)"),
]
for key, line, name, c0, c22, c45, cv, tap, r0, r22, r45, rcv, rtap in sit:
    add(S, line, f"Table tbl:v2openloop, {name}, 0 deg", f"{name} mg/rev at 0 deg (mean ± SE)", c0, r0,
        "match", RAW[key], CM, "Ca lactate SE 4.501 rounds to 5; alginate 0.750 to 0.8 (half-up)" if key in ("calac", "alg") else "")
    add(S, line, f"Table tbl:v2openloop, {name}, 22.5 deg", f"{name} mg/rev at 22.5 deg (mean ± SE)", c22, r22,
        "match", RAW[key], CM)
    add(S, line, f"Table tbl:v2openloop, {name}, 45 deg", f"{name} mg/rev at 45 deg (mean ± SE)", c45, r45,
        "match", RAW[key], CM, "CMC 45 deg: first revolution 39.0 mg then 1.4-7.4 mg" if key == "cmc" else "")
    if cv != "--":
        add(S, line, f"Table tbl:v2openloop, {name}, CV", f"{name} revolution CV at 22.5 deg (%)", cv, rcv,
            "match", RAW[key], "SD/mean of the six 22.5 deg revolutions")
    st, note, src = "match", "", RAW[key]
    if key == "nacl":
        st = "mismatch"
        src = RAW["nacl12"]
        note = ("Value is from the 12 Aug salt run, not the run used for the salt C columns (21 Aug); caption says "
                "'one run per powder'. The 21 Aug run's own tap is -4.10 ± 3.78 mg (not resolved; its qc says "
                "tap_quantum_resolved=false). Number itself correct for the 12 Aug run; wording issue.")
    if key == "na2so4":
        st = "mismatch"
        note = ("Caption: 'Tap values in italics are within the balance noise of their run'. This run's protocol-A "
                "noise is SD 24.3 mg / spread 65.5 mg, larger than the 9.3 mg tap, yet the value is roman (resolved) "
                "and is drawn as a bar in Fig. 6b. Run notes (run_sodium-sulfate.json): 'Block E tap quantum is not "
                "resolved above the block A no-actuation baseline'. Script rule is italic = not >2SE.")
    if key in ("cmc", "wrf", "brf", "si325"):
        st = "mismatch"
        note = ("Italic, but this run's protocol-A noise was 0.0 mg, so the value is not 'within the balance noise of "
                "its run'; it is italic because mean <= 2 SE. Caption's definition of italics does not match the "
                "rule the script applies (make_results_figures.py table_open_loop: italic = not resolved).")
    if key == "alg":
        note = "Resolved by the >2SE rule only barely, as the text says"
    add(S, line, f"Table tbl:v2openloop, {name}, per tap", f"{name} mass per tap at 22.5 deg (mean ± SE)", tap, rtap,
        st, src, EM, note)

add(S, 615, "protocols C and E, round 1, one run per powder", "run selection", "one run per powder",
    "C from 21 Aug salt run, E (tap) from 12 Aug salt run; all other powders one run", "mismatch",
    RAW["nacl"] + "; " + RAW["nacl12"], "traced via paper/figures/make_data_figures.py best_tap (newest QC-valid run "
    "whose tap clears 2 SE)", "Salt's tap comes from a different run than its revolution numbers")

for key, line, name, pv, rv in [("alsi", 10, "AlSi10Mg", "231", "230.95"), ("si110", 11, "Si -110/+200", "211", "210.70"),
                                ("na2so4", 12, "Sodium sulfate", "208", "208.40"), ("calac", 13, "Calcium lactate", "198", "198.28"),
                                ("bacl2", 14, "Barium chloride", "185", "184.70"), ("xan", 15, "Xanthan gum", "161", "161.18"),
                                ("nacl", 16, "NaCl", "146", "146.48"), ("cmc", 17, "CMC", "26", "26.35"),
                                ("wrf", 18, "White rice flour", "13", "12.78"), ("alg", 19, "Sodium alginate", "10", "9.58"),
                                ("brf", 20, "Brown rice flour", "none", "0.25 ± 0.23 (n.r.)"), ("si325", 21, "Si -325", "none", "0.0 (all six 0.0000 g)"),
                                ("fs", 22, "Fumed silica", "none", "2.7 ± 5.8 (n.r.)")]:
    add(TP, line, f"{name} mg per rev.", f"{name} protocol C mean at 22.5 deg", pv, rv, "match", RAW[key], CM)
add(TP, 10, "AlSi10Mg: Fastest powder", "rank of AlSi10Mg", "fastest",
    "highest C mean at 22.5 and 45 deg, but 231 ± 13 vs 211 ± 6 (Si) and 208 ± 13 (Na2SO4) overlap; at 0 deg Si 57 > Na2SO4 51 > AlSi10Mg 49; protocol D 15 and 90 rpm: Na2SO4 1270/657 mg > AlSi10Mg 1067/547 mg",
    "overstatement", RAW["alsi"] + "; " + RAW["na2so4"] + "; " + RAW["si110"], CM + "; protocol D settled deltas",
    "Also main.tex:318 'it was the fastest powder tested'. Suggest 'among the three fastest (231, 211, 208 mg per revolution)'.")
add(TP, 13, "Calcium lactate: largest tap increment", "largest tap", "calcium lactate", "20.4 mg, largest", "match", RAW["calac"], EM)
add(TP, 18, "White rice flour: most variable between revolutions", "largest CV", "white rice flour", "37.5% (next 18.3%)", "match", RAW["wrf"], "CV at 22.5 deg")
add(TP, 19, "Sodium alginate: Slowest powder that moved", "slowest conveying", "sodium alginate", "lowest C mean at all three tilts (0.75, 9.58, 10.87)", "match", RAW["alg"], CM)
add(TP, 21, "Si -325: none at 0 or 22.5, one pulse at 45", "C pattern", "none/none/one pulse", "0,0,0,0,0,0 | 0,0,0,0,0,0 | 0,0,0,0,0,7.2 mg", "match", RAW["si325"], CM)
add(TP, 17, "CMC: charges electrostatically", "qualitative", "charges", "run QC verdict 'feed confirmed after extended charging'", "summary-only", B + "20260805T215252Z_carboxymethyl-cellulose/run_carboxymethyl-cellulose.json qc", "notes")
add(TP, "10-22", "Closed-loop columns (50 mg / 200 mg / 1 g)", "closed-loop pass counts", "various", "", "not-checked", "", "", "Out of scope (closed-loop auditor)")

# ---------------- main.tex section text ----------------
add(M, 279, "seven food-safe surrogates and six research powders", "powder counts", "7 + 6", "7 surrogate + 6 research (runs.csv track; run folders)", "match", ALLR1, "count")
add(M, 279, "the powders spanned more than an order of magnitude in mass per revolution", "range", ">10x", "24.1x (9.58 to 230.95 mg)", "match", ALLC, CM)
add(M, 279, "first test round (4--21 August 2026) ... food-safe powders ... (4--6 August) ... from 11 August ... three more salt runs (12, 20, and 21 August)", "dates", "4-21 Aug; 4-6 Aug; 11 Aug; 12/20/21 Aug",
    "run folder timestamps 20260804-20260821; food-safe 0804-0806; first fume-hood run 0811 (AlSi10Mg notes 'Fume hood'); salt 0812, 0820, 0821", "match", ALLR1, "folder names + run notes", "Bench vs hood location only in run notes (summary-level)")
add(M, 279, "Apart from two excluded salt runs at its start, the second round (3--15 September)", "round-2 dates/exclusions", "2 excluded; 3-15 Sep",
    "20260903T163527Z and T170437Z salt: qc doser-scale-unreadable; last round-2 run 20260915", "match", "data/battery/202609*/run_*.json qc", "folder names + qc")
add(M, 279, "eight successive readings varied by 0.0 mg on every run up to 12 August", "protocol A spread <=12 Aug", "0.0 mg on every run", "0.0 mg on all 11 runs", "match", ALLR1, "max-min of the 8 protocol-A delta_g values")
add(M, 279, "and by up to 88 mg afterwards", "protocol A spread after 12 Aug", "up to 88 mg",
    "88.2 mg = spread of the eight protocol-A CHANGES (delta_g) on 21 Aug AlSi10Mg; the eight readings themselves (after_g) spread by at most 30.3 mg (20 Aug salt), 20.3 mg for that AlSi10Mg run",
    "mismatch", RAW["alsi"] + "; " + B + "20260820T175631Z_salt/raw_serial_salt.log", "max-min of delta_g vs of after_g",
    "Definition: quantity is the spread of successive differences, not of readings. Same wording in si.tex:662 and Fig. S caption (si.tex:670). Conclusion (much noisier from 20 Aug) unchanged.")
add(S, 662, "from 20 August it ranged from 0.0 to 88~mg and exceeded 30~mg on four of the eight runs", "protocol A spread, 8 runs 20-21 Aug", "0.0-88; >30 on 4/8",
    "33.9, 65.5, 57.1, 88.2, 0.0, 0.0, 10.5, 9.4 mg (4 of 8 > 30)", "match", ALLR1, "max-min of delta_g", "Same 'readings' vs 'changes' caveat as main.tex:279")
add(M, 279, "every research-relevant powder was measured in the noisier period", "confounding", "all research powders >= 20 Aug", "all six research powders' representative runs are 20-21 Aug (BaCl2 and fine Si runs had 0.0 mg spread)", "match", ALLR1, "dates")

# protocols table
add(M, 291, "A Balance baseline: Tilt 22.5; eight readings", "A settings/trials", "22.5 deg; 8", "servo 45 (=22.5); 8 CSV rows per run", "match", ALLR1, "META + CSV rows")
add(M, 292, "B Static hold: Tilt (0, 22.5, 45); 15 s hold; 3 trials", "B settings/trials", "3 tilts; 15 s; 3", "servo 0/45/90; hold_s 15; 3 rows", "match", ALLR1, "META + CSV rows")
add(M, 293, "C Rotation: six single revolutions per tilt at 30 rpm; 18 trials", "C settings/trials", "6/tilt; 30 rpm; 18", "rotation_trials 6, rotation_rpm 30, 18 rows", "match", ALLR1, "META + CSV rows")
add(M, 294, "D Speed sweep: 15, 45, 90 rpm; tilt 22.5; three revolutions commanded; streamed nominally every 0.25 s; 3 trials", "D settings", "15/45/90; 22.5; 3 rev; 0.25 s; 3",
    "speed_rpms 15;45;90, servo 45, speed_revs 3.0, SPEED_POLL_MS=250 in firmware; 3 rows", "match", ALLR1 + "; hardware/test-module/firmware/powder_battery_v1.py", "META + firmware constant")
add(M, 295, "E Tap: Tilt (0, 22.5); eight trials of a one-revolution re-feed followed by one 60 ms tap; 32 trials", "E settings/trials", "2 tilts; 8; 60 ms; 32",
    "tap_tilts 0;45, tap_trials 8, refeed 360, TAP_ON_MS 60; 32 rows (16 refeed + 16 tap)", "match", ALLR1, "META + CSV rows")
add(M, 296, "F Vibration ... (no data: driver fault); 0 trials", "F trials", "0", "0 F rows in every run", "match", ALLR1, "CSV rows")
add(M, 289, "Every powder went through protocols A--E in the same order", "protocol order", "A-E every powder", "all 13 representative runs log blocks A,B,C,D,E in order", "match", ALLC, "block order of CSV rows")

# paragraph 303
add(M, 303, "varied 24-fold across the ten powders that conveyed a measurable amount", "fold range at 22.5", "24-fold", "24.10 (230.95/9.583)", "match", ALLC, CM)
add(M, 303, "from 10 mg for sodium alginate to 231 mg for AlSi10Mg", "extremes", "10; 231", "9.58; 230.95", "match", RAW["alg"] + "; " + RAW["alsi"], CM)
add(M, 303, "Seven powders (...) delivered 146--231 mg per revolution", "range of 7 fast powders", "146-231", "146.48-230.95", "match", ALLC, CM)
add(M, 303, "CMC, white rice flour, and sodium alginate delivered 10--26 mg", "range of 3 slow powders", "10-26", "9.58-26.35", "match", ALLC, CM)
add(M, 303, "three powders conveyed no reliably measurable amount at any tilt: brown rice flour, fine silicon, and fumed silica", "non-conveying in C", "3 powders", "the only 3 with no tilt where mean > 2 SE", "match", ALLC, CM + "; resolved = mean > 2 SE")
add(M, 303, "70% ... powder, 20% from tilt, 4% ... interaction, and 6% from scatter between revolutions", "variance shares of log10(mg/rev)", "70/20/4/6",
    "69.9/20.0/4.1/6.0 only if readings <= 0.05 mg are dropped (196 of 234 revolutions kept) and the 3 non-conveying powders' positive readings (incl. fumed silica noise up to 28 mg) are kept; ten conveying powders only: 64.8/27.0/3.9/4.3; all 234 floored at 0.1 mg: 82.6/6.3/2.8/8.3",
    "mismatch", ALLC, "sequential SS on log10(mg) (powder, tilt, powder x tilt); paper's rule from paper/figures/rate_eda/eda_dose_rate.py fig_variance",
    "Text says 'across all measured revolutions' but 38 of 234 were dropped (all zero/negative readings). The split is not robust (tilt share 6-27%) though 'powder dominates' holds in every variant. One run per powder, so between-run variation (salt: 17, 175, 146 mg/rev at 22.5 deg on 6, 12, 21 Aug) is not separated from powder identity.")
add(M, 303, "Most powders varied by 2--18% from one revolution to the next, and white rice flour by 37%", "CV range", "2-18; 37", "2.24-18.32; 37.49", "match", ALLC, "CV at 22.5 deg")
add(S, 648, "Most powders varied by 2--18%; white rice flour, at 37%, varied most", "CV range", "2-18; 37", "2.24-18.32; 37.49", "match", ALLC, "CV at 22.5 deg")

# Fig. 6 caption
add(M, 310, "Ten powders moved, from 10 to 231 mg per auger revolution", "range", "10-231", "9.58-230.95", "match", ALLC, CM)
add(M, 310, "and three delivered nothing measurable", "non-conveying", "nothing measurable",
    "true for protocol C; but fine silicon delivered 52.4 mg in protocol D on a quiet run (protocol-A spread 0.0 mg) and a 7.2 mg pulse in C at 45 deg",
    "overstatement", RAW["si325"], "protocol D settled deltas 21.4+14.0+17.0 mg",
    "Same unqualified wording at main.tex:385 and :427. main.tex:303/318 qualify it correctly ('in single revolutions').")
add(M, 310, "one solenoid tap released up to 20 mg", "max tap", "20", "20.36", "match", RAW["calac"], EM)
add(M, 310, "Every panel was measured with the tube tilted at 22.5 deg", "tilt", "22.5", "C, D, E rows used are servo 45 (=22.5 deg)", "match", ALLC, "tilt_deg field")
add(M, 310, "(b) mean ± standard deviation of eight taps (labels 20.4 ± 2.8, 13.6 ± 3.4, 9.3 ± 7.9, 2.1 ± 1.0, 0.9 ± 0.2, 0.2 ± 0.3)", "tap mean ± SD", "as labelled",
    "20.36 ± 2.82, 13.61 ± 3.45, 9.34 ± 7.94, 2.12 ± 1.04, 0.91 ± 0.17, 0.24 ± 0.32", "match", ALLC + "; " + RAW["nacl12"], EM,
    "Labels read from the rendered paper/v2/figures/openloop_b_tap.pdf; xanthan SD 3.4477 -> 3.4")
add(M, 310, "drawn only where the tap was resolved (mean more than twice its standard error)", "bar rule", "> 2 SE",
    "sodium sulfate bar drawn (9.34 > 2x2.81) although its run's protocol-A SD (24.3 mg) exceeds the tap and its run notes say the tap is not resolved above the baseline",
    "overstatement", RAW["na2so4"] + "; run_sodium-sulfate.json notes", EM,
    "Inconsistent with the caption's own reason for not drawing AlSi10Mg and coarse Si (noise SD 29 and 20 mg 'far larger than a tap'); Na2SO4's noise SD 24 mg is in between.")
add(M, 310, "balance noise with nothing moving (standard deviation 29 and 20 mg)", "protocol-A SD", "29; 20", "28.9; 20.2", "match", RAW["alsi"] + "; " + RAW["si110"], "SD of the 8 protocol-A delta_g values")
add(M, 310, "their negative means (-1.9 and -3.5 mg)", "tap means", "-1.9; -3.5", "-1.91; -3.53", "match", RAW["alsi"] + "; " + RAW["si110"], EM)
add(M, 310, "For CMC, the two rice flours, and the fine silicon, most single taps read 0.0--0.1 mg", "share of taps 0.0-0.1 mg", "most (>4/8) for each",
    "CMC 7/8, white rice 7/8, brown rice 6/8, fine silicon 3/8 (its taps: 0.0, 0.1, 0.0, 2.5, 1.1, -0.2, -0.1, 1.0 mg)", "mismatch", RAW["si325"], "count of tap deltas in [0.0, 0.1] mg at 22.5 deg",
    "Suggest: 'For CMC and the two rice flours, most single taps read 0.0-0.1 mg; the fine silicon's scattered from -0.2 to 2.5 mg.'")
add(M, 310, "Fumed silica's only run failed screening", "QC", "failed", "qc.valid_for_cross_powder_comparison=false, verdict no-conveyance-outlet-unverified", "match", B + "20260821T182705Z_fumed-silica/run_fumed-silica.json", "qc field")
add(M, 310, "(c) ... four powders from the fastest (AlSi10Mg) to a slow one (CMC)", "panel c", "AlSi10Mg, NaCl, Ca lactate, CMC", "panel text lists those four", "match", ALLC, "rendered PDF text")
add(M, 310, "AlSi10Mg and NaCl each arrived in surges of about 200 mg every 4 s, once per auger revolution, with little in between", "surge size", "about 200 mg",
    "AlSi10Mg surges 240-250 mg (rise per 4 s window 270-280 mg); NaCl 150-185 mg (170-190 mg); 5-15 mg between surges", "mismatch", RAW["alsi"] + "; " + RAW["nacl"], "15 rpm POLL trace, step heights",
    "Loose: 'about 200 mg' under-states AlSi10Mg (~250) and over-states NaCl (~170). Suggest 'about 250 and 170 mg'. Period ~4 s confirmed.")

# paragraph 314
add(M, 314, "rise in steps that recur about every 4 s at 15 rpm", "step period", "about 4 s", "3.73-4.88 s per powder (ACF); median 3.94", "match", ALLC, "ACF of per-interval rate")
add(M, 314, "Across ten powders, the median period from autocorrelation was 3.94 s", "ACF period median", "3.94 s",
    "3.939 s with the paper's method (peak on the poll grid); 3.83-3.98 s with other reasonable variants (diff+interp, parabolic peak)", "match", ALLC,
    "ACF of rate15 = diff(g)/diff(t) on poll grid, peak in 2.0-6.5 s, median of 10 powders with >= 20 mg streamed",
    "Each lag is quantized to the poll interval (0.29 or 0.39 s), and the median is the mean of 3.860 and 4.018, so the second decimal is not meaningful; also used at main.tex:408")
add(M, 314, "A single tap released between 0.9 mg (NaCl) and 20 mg (calcium lactate)", "tap range", "0.9-20", "0.91-20.36 (sodium alginate's resolved 0.24 mg is discussed separately)", "match", RAW["nacl12"] + "; " + RAW["calac"], EM, "NaCl value from the 12 Aug run")
add(M, 314, "or 0.6--10% of one revolution's delivery", "tap/rev", "0.6-10%", "0.62% (NaCl tap from 12 Aug / rev from 21 Aug) - 10.27%; within the 12 Aug run NaCl is 0.52%", "rounding", RAW["nacl12"] + "; " + RAW["nacl"] + "; " + RAW["calac"], "tap mean / C mean at 22.5",
    "Cross-run ratio for NaCl; same-run ratio gives 0.5%")
add(M, 314, "Sodium alginate's taps averaged 0.2 mg ... barely more than twice their standard error", "alginate tap", "0.2; >2SE barely", "0.2375 vs 2 SE = 0.2266", "match", RAW["alg"], EM)
add(M, 314, "barium chloride and calcium lactate ... (185 and 198 mg) but released 2.1 and 20 mg per tap", "comparison", "185/198; 2.1/20", "184.70/198.28; 2.12/20.36", "match", RAW["bacl2"] + "; " + RAW["calac"], CM + "; " + EM)
add(M, 314, "Tap increments could be resolved only on the quieter runs; on most fume-hood runs they were smaller than the bench noise", "claim", "resolved only on quiet runs",
    "sodium sulfate's tap (9.3 ± 2.8 mg) is reported as resolved on a noisy run (protocol-A SD 24.3 mg, spread 65.5 mg); other resolved taps are on quiet runs (A spread 0.0)", "overstatement",
    RAW["na2so4"], "resolved (>2SE) taps vs protocol-A spread of their run", "Either mark Na2SO4's tap as within noise (as its run notes do) or drop 'only'.")

# paragraph 316
add(M, 316, "For the nine powders measured at all three angles", "count", "9", "9 (CMC n.r. at 45 deg)", "match", ALLC, CM)
add(M, 316, "raising the tube from horizontal to 22.5 ... median factor of 4.2", "median ratio 22.5/0", "4.2", "4.19", "match", ALLC, "median of per-powder ratios of C means")
add(M, 316, "raising it further to 45 ... median factor of 1.2", "median ratio 45/22.5", "1.2", "1.17", "match", ALLC, "median of per-powder ratios of C means")
add(M, 316, "sodium alginate delivered 15 times more per revolution at 45 than horizontally", "ratio 45/0 alginate", "15", "14.49 (10.867/0.750); from table values 11/0.8 = 13.8", "rounding", RAW["alg"], "ratio of C means",
    "14.49 rounds to 14; suggest '14 times'")
add(M, 316, "and white rice flour 10 times more", "ratio 45/0 white rice", "10", "9.91", "match", RAW["wrf"], "ratio of C means")
add(M, 316, "against about 5 times for calcium lactate and sodium sulfate", "ratio 45/0", "about 5", "4.91; 4.76", "match", RAW["calac"] + "; " + RAW["na2so4"], "ratio of C means")
add(M, 316, "The cohesive powders depended most on gravity", "ranking of 45/0 ratio", "alginate, white rice highest", "alginate 14.5, white rice 9.9, then BaCl2 8.6, xanthan 7.9, NaCl 7.0, AlSi10Mg 6.9 (for 0->22.5 white rice is lowest, 3.4)", "match", ALLC, "ratio of C means", "Holds for 45/0 only")
add(M, 316, "Tilt also moved one of the non-conveying powders in single revolutions (fine silicon, at 45)", "fine Si C", "moved at 45", "one 7.2 mg revolution at 45 deg, zero at 0 and 22.5", "match", RAW["si325"], CM)
add(M, 316, "in 33 fifteen-second holds, covering all three tilts on the 11 runs recorded up to 12 August, the balance reading changed by 0.0 mg every time", "protocol B", "33 holds, 0.0",
    "33 holds on 11 runs, all 0.0 mg; but on the 11 Aug AlSi10Mg run the tilt servos had failed and the plate stayed at 0 deg (qc no-tilt-servo-fault), so 3 of the 33 holds did not cover 22.5/45 deg", "overstatement",
    ALLR1 + "; " + B + "20260811T183043Z_alsi10mg/run_alsi10mg.json qc", "protocol-B delta_g", "Minor wording: '30 holds covering all three tilts on 10 runs (and 3 at 0 deg on the run whose servos failed)'. The Aug 11/12 runs were in the fume hood, not on the 'quiet bench'.")
add(M, 316, "its driver returned an input/output error in every run that asked for protocol F", "vib EIO", "every run", "11 runs asked for F (blocks ABCDEFG); 9 raw logs show '[vib] DRV2605L unavailable ([Errno 5] EIO)'; the 2 JSON-only runs record vib=unavailable", "match", ALLR1, "grep raw logs / run JSON parameters",
    "Run notes for 4 and 6 Aug say 'vibration motor not attached'")
add(M, 316, "median exponent of 0.78 across ten powders for rate ∝ speed^alpha over 15--90 rpm", "alpha median", "0.78 (ten)",
    "0.782 (ten conveying); paper's script (eda_dose_rate.py power_law) takes the median over 11 runs incl. fine silicon: 0.784", "match", ALLC, "log-log fit of settled delta / elapsed rotation time vs rpm",
    "Count in text (ten) differs from script (11); value unchanged")
add(M, 316, "a firmware timing error let the auger turn 15--54% further than commanded", "over-rotation", "15-54%", "15.0% (48 x 287 ms vs 12 s) to 54.4% (8 x 386 ms vs 2 s)", "match", ALLR1, "POLL count x interval vs nominal spin time")
add(M, 316, "each speed was measured once, in a fixed order", "design", "once, fixed order", "one D row per speed, order 15, 45, 90 in every run", "match", ALLC, "CSV rows")

# paragraph 318
add(M, 318, "Gas-atomized AlSi10Mg ... was the fastest powder tested", "rank", "fastest", "see table_powders row; not separable from coarse Si / Na2SO4 within SE; Na2SO4 faster in protocol D at 15 and 90 rpm", "overstatement", RAW["alsi"] + "; " + RAW["na2so4"], CM, "Minor")
add(M, 318, "[fine silicon] did not move at 0 or 22.5 deg, and at 45 deg it produced a single 7 mg pulse in six revolutions", "fine Si C", "0/0/one 7 mg", "all 0.0000 g at 0 and 22.5; 0,0,0,0,0,7.2 mg at 45", "match", RAW["si325"], CM)
add(M, 318, "continuous rotation at 22.5 (protocol D) did move it, 52 mg in nine commanded revolutions", "fine Si D", "52 mg / 9 rev", "52.4 mg (21.4 + 14.0 + 17.0) over 3 x 3 commanded (about 14 actual) revolutions", "match", RAW["si325"], "sum of D settled deltas")
add(M, 318, "The coarse silicon ... delivered 211 mg per revolution", "coarse Si", "211", "210.70", "match", RAW["si110"], CM)
add(M, 318, "350 continuous revolutions at 45 deg added a net 0.6 mg (at most 0.25 mg per revolution)", "fumed silica long spin", "350 rev; 0.6 mg; <=0.25 mg/rev",
    "stages 150/150/50 rev at 90 rpm: -29.9, +38.8, -8.3 mg (sum 0.6 mg, excluding a 30-tap stage of -8.4 mg); recorded bound 0.25 mg/rev; one 150-rev stage alone gave 0.259 mg/rev", "summary-only",
    B + "20260821T182705Z_fumed-silica/preflight_fumed-silica.json long_integration (no raw log of these stages)", "sum of recorded stage deltas",
    "Derivation of the 0.25 bound not recorded; 'continuous' spans three stages with 30 taps between; also main.tex:413")
add(M, 318, "single revolutions read from -15.5 to +28.3 mg, within the balance noise", "fumed silica C range", "-15.5 to +28.3", "-15.5 to +28.3", "match", RAW["fs"], "min/max of 18 C deltas",
    "Its protocol-A spread was 10.5 mg (SD 3.9), so '+28.3 within the balance noise' leans on the much noisier neighbouring runs; B holds read -19.1 to +7.9 mg")

# other places
add(M, 272, "Fig. 5d labels: white rice 13, alginate 10, Ca lactate 198, CMC 26, xanthan 161, NaCl 146 mg per rev.; brown rice (1) and (2) none measurable", "per-auger labels", "13/10/198/26/161/146; none; none",
    "12.78/9.58/198.28/26.35/161.18/146.48; brown rice auger 2 n.r.; auger 1 (4 Aug runs): 0.20 ± 0.09 mg/rev at 22.5 on one run (technically >2 SE) and 0.0 on the other", "match",
    ALLC + "; " + B + "20260804T204316Z_brown-rice-flour/raw_serial_brown-rice-flour.log", CM,
    "Labels read from rendered paper/v2/figures/use_d_augers.pdf. NaCl 146 is the 21 Aug run; other salt runs gave 17 (6 Aug) and 175 (12 Aug)")
add(M, 385, "three of the 13 powders conveyed no measurable amount", "non-conveying", "3 of 13", "true in protocol C; fine silicon conveyed 52 mg in protocol D", "overstatement", RAW["si325"], "see OL Fig. 6 caption row", "Suggest 'no measurable amount per revolution'")
add(M, 408, "pulses recur once per commanded auger revolution (3.94 against 4.00 s)", "ACF period", "3.94", "3.939 (paper's method); 3.83-3.98 by method", "match", ALLC, "ACF", "Second decimal not meaningful (poll grid 0.29-0.39 s)")
add(M, 411, "Protocol D streamed the balance every 0.25 s nominally (0.29--0.39 s in practice)", "poll interval", "0.29-0.39 s", "median interval per run 0.287 s (4-12 Aug) or 0.386 s (20-21 Aug); individual 0.280-0.387 s", "match", ALLR1, "diff of POLL t_ms")
add(M, 411, "three runs survive as run documents rather than raw logs", "raw-log coverage", "3", "3: 20260804T224937Z and 20260805T185305Z brown rice flour, 20260821T151337Z AlSi10Mg (two of them are representative runs)", "match", "data/battery/*/", "file listing")
add(M, 413, "One run per powder is shown in Fig. 6: the newest run that passed screening, preferring runs whose protocols C and E agreed", "run selection", "one run per powder",
    "Panel (a) NaCl from 21 Aug run, panel (b) NaCl from 12 Aug run (newest QC-valid run whose tap clears 2 SE)", "mismatch", RAW["nacl"] + "; " + RAW["nacl12"],
    "traced to make_data_figures.py representative_runs / best_tap", "Suggest adding: 'for the tap, the newest screened run in which the tap was resolved (for NaCl, 12 August)'")
add(M, 413, "(an average of at most 0.25 mg per revolution over 350 revolutions)", "fumed silica bound", "0.25", "recorded bound 0.25; mean 0.0017 mg/rev", "summary-only", B + "20260821T182705Z_fumed-silica/preflight_fumed-silica.json", "stage sums")
add(M, 413, "The noise floor of each run is the spread of its eight protocol-A readings", "definition", "spread of readings", "code uses SD (Fig. 6b) or spread (Fig. S) of the 8 protocol-A changes (delta_g), not of readings", "mismatch", ALLR1, "make_results_figures.py run_noise_mg",
    "Wording only")
add(M, 427, "it delivered 10--231 mg per auger revolution for ten of 13 powders and no measurable amount of the other three", "summary", "10-231; 10 of 13; none for 3", "9.58-230.95; fine Si 52 mg in protocol D", "overstatement", ALLC, CM,
    "Range correct; 'no measurable amount' should be 'per revolution' (fine silicon moved under continuous rotation)")
add(M, 432, "the mass per revolution and its variation come from protocol C alone, which takes about 2 min per powder", "protocol C duration", "about 2 min",
    "132-133 s on the 7 representative runs of 4-6 Aug; 235-377 s (4-6 min) on the 6 of 20-21 Aug (v2 firmware with retries)", "overstatement", ALLC, "last protocol-B row to last protocol-C row (t_ms)",
    "Suggest '2-6 min per powder'")
add(S, 171, "each revolution delivered 146 ± 11 mg (mean ± standard error)", "NaCl C at 22.5", "146 ± 11", "146.48 ± 10.95", "match", RAW["nacl"], CM,
    "Other screened salt runs gave 175 ± 4 (12 Aug) and 17 ± 2 (6 Aug) mg")
add(S, 172, "arriving as one surge per revolution", "pulsing", "one per rev", "steps every about 4 s at 15 rpm in the 21 Aug salt trace", "match", RAW["nacl"], "POLL trace")

# auger table (SI)
AIS = "cad/ai-modeled/auger-geared/auger-core.scad, archimedes-auger-geared.scad, stepper-pinion.scad"
TST = "cad/full-assembly/components/fusion/threaded-auger-final.stl, cap-final.stl"
add(AC, "", "Overall length 250/250; OD 25/25; bore 21/21; wall 2/2", "tube dimensions", "250; 25; 21; 2", "SCAD: total_height 250, outer_diameter 25, wall 2; STL: z 0-250, r 12.5 outer, r 10.5 bore", "match", AIS + "; " + TST, "parameters / STL radial profile")
add(AC, "", "Core 8 mm, AI 3.5--244 mm; tested 0--83 mm", "core", "8 mm; 0-83", "SCAD shaft_r 4; STL core r=4 from z 3.2 to 83.7 (tapering below)", "match", AIS + "; " + TST, "STL radial profile", "AI 3.5-244 mm not checked")
add(AC, "", "Gear 48 teeth module 1, 50 mm tips (AI); 44 teeth, 46 mm tips (tested); 10 mm wide, 78--88 mm", "gear", "48/50; 44/46; 78-88",
    "SCAD 48 teeth, module 1, tip r 25, face 10, centre z 83.33; STL tip r 23.0 over z 78.33-88.33 (44 teeth consistent with 46 mm tip at module 1; teeth not counted)", "match", AIS + "; " + TST, "parameters / STL")
add(AC, "", "Drive pinion 16 teeth 3:1 (AI); 20 teeth 2.2:1 (tested); same 32 mm centre distance", "pinion", "16; 20; 32 mm", "SCAD pinion_teeth 16 (48/16=3); (48+16)/2 = 32; tested 20-tooth pinion not measured (STEP)", "match", AIS, "parameters", "Tested pinion not checked")
add(AC, "", "Flight pitch 10 / 10.4 mm; thickness 2 mm across blade; exit hole 3 mm; 12 mm cone; 4 slots 7 x 4 mm; top 6 mm", "AI flight/outlet", "10; 2; 3; 12; 7x4; 6",
    "SCAD fin_pitch 10, fin_thickness 2, exit_hole_d 3, bottom_cap_h 12, slot 7 x 4, top_cap_height 6", "match", AIS, "parameters", "Tested pitch 10.4 and 0.5 mm thickness not checked")
add(AC, "", "Cap 29 mm across, 27 mm long; thread 26 mm over crests on top 27 mm; 1 mm wall under thread", "cap/thread", "29; 27; 26; 27; 1",
    "cap bbox 29 x 29 x 27; STL thread crest r 13.0 (26 mm), root r 11.5 (1 mm wall over the 10.5 bore), from z ~223 to 250", "match", TST, "STL")
add(AC, "", "Reservoir 58 mL; 79 mL open volume; AI 66 mL; flight thickness 0.3-0.8 mm along the axis; 0.44 mm", "volumes / blade", "58; 79; 66; 0.3-0.8; 0.44", "", "not-checked", TST, "", "Needs mesh volume computation on the AI STL on another branch")

with open(os.path.join(HERE, "numbers.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "doc", "line", "paper_text", "quantity", "paper_value", "recomputed_value",
                                      "status", "rawest_source", "method", "notes"])
    w.writeheader()
    w.writerows(rows)
from collections import Counter  # noqa: E402
print(len(rows), Counter(r["status"] for r in rows))
