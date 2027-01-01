#!/usr/bin/env python
"""Compare the paper's closed-loop tables, cell by cell, with the independent
recomputation (recomputed_summary.csv, written by recompute_closed_loop.py).

Run from the repository root, after recompute_closed_loop.py:
    python audit/numbers-check-2027-01-01/closed-loop/compare_tables.py

Reads paper/figures/data/dose_summary_table.tex, paper/figures/data/dose_accounting_table.tex
and paper/v2/tables/table_powders.tex (read-only); writes table_rows.csv in this folder.
"""
import csv
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
NAME = {"AlSi10Mg": "alsi10mg", "Si ($-$110/+200 mesh)": "silicon-110-200",
        "Sodium sulfate": "sodium-sulfate", "Calcium lactate": "calcium-lactate",
        "Barium chloride": "barium-chloride", "Xanthan gum": "xanthan-gum", "NaCl": "salt",
        "CMC": "carboxymethyl-cellulose", "White rice flour": "white-rice-flour",
        "Sodium alginate": "sodium-alginate", "Si ($-$325 mesh)": "silicon-325",
        "Brown rice flour": "brown-rice-flour", "Fumed silica": "fumed-silica"}
T1NAME = {"AlSi10Mg (gas-atomized)": "alsi10mg", "Silicon, $-$110/+200 mesh": "silicon-110-200",
          "Sodium sulfate": "sodium-sulfate", "Calcium lactate": "calcium-lactate",
          "Barium chloride": "barium-chloride", "Xanthan gum": "xanthan-gum",
          "Sodium chloride (NaCl)": "salt", "Carboxymethyl cellulose (CMC)": "carboxymethyl-cellulose",
          "White rice flour": "white-rice-flour", "Sodium alginate": "sodium-alginate",
          "Brown rice flour": "brown-rice-flour", "Silicon, $-$325 mesh": "silicon-325",
          "Fumed silica": "fumed-silica"}


def half_up(x, nd=0):
    q = 10 ** nd
    return math.floor(abs(x) * q + 0.5) / q * (1 if x >= 0 else -1)


def main():
    mine = {(int(r["target"]), r["powder"]): r for r in csv.DictReader(open(os.path.join(HERE, "recomputed_summary.csv")))}
    out = []
    # ---- SI Table doses (dose_summary_table.tex) ----
    p = "paper/figures/data/dose_summary_table.tex"
    lines = open(os.path.join(ROOT, p)).read().splitlines()
    for i, line in enumerate(lines, 1):
        m = re.match(r"^(.+?) & (50 mg|200 mg|1 g) & ([\d,]+) & (\d+) & ([-+]?[\d.]+) & ([\d.]+) & (\d+)/(\d+) & (\d+)/(\d+) & (\d+) \\\\", line)
        if not m:
            continue
        pw = NAME[m.group(1)]
        t = {"50 mg": 50, "200 mg": 200, "1 g": 1000}[m.group(2)]
        r = mine[(t, pw)]
        paper = dict(n=int(m.group(4)), mean=float(m.group(5)), sd=float(m.group(6)),
                     within=int(m.group(7)), fwok=int(m.group(9)), tmed=int(m.group(11)), rnd=m.group(3))
        mean, sd = float(r["mean"]), float(r["sd"])
        tmed = float(r["med_time_recorded"])
        checks = [("n valid", paper["n"], int(r["valid"])),
                  ("mean error (mg)", paper["mean"], round(mean, 2)),
                  ("SD (mg)", paper["sd"], round(sd, 2)),
                  ("within limit", paper["within"], int(r["within"])),
                  ("firmware ok", paper["fwok"], int(r["ok"])),
                  ("median time (s)", paper["tmed"], tmed),
                  ("round", paper["rnd"], r["rounds"])]
        for q, pv, mv in checks:
            if isinstance(pv, float):
                st = "match" if abs(pv - mv) < 0.05 + 1e-9 else ("rounding" if abs(pv - mv) <= 0.051 else "mismatch")
            elif q == "median time (s)":
                st = "match" if pv == half_up(mv) else ("rounding" if abs(pv - mv) <= 0.5 else "mismatch")
            else:
                st = "match" if str(pv) == str(mv) else "mismatch"
            note = ""
            if pw == "calcium-lactate" and t == 200 and q == "median time (s)":
                st = "mismatch"
                note = ("paper = median of the 2 logged times (220, 707 s); the 3rd valid dose (reconstructed) "
                        "was still running at elapsed 551 s when the log broke, so the median of all 3 is 551-707 s")
            if q == "mean error (mg)" and abs(pv - mv) > 1e-9 and st != "mismatch":
                note = f"unrounded {mv}"
            out.append([p, i, f"{m.group(1)} {m.group(2)}", q, pv, mv, st, note])
    # ---- SI Table doseaccount (dose_accounting_table.tex) ----
    p = "paper/figures/data/dose_accounting_table.tex"
    lines = open(os.path.join(ROOT, p)).read().splitlines()
    tgt = None
    for i, line in enumerate(lines, 1):
        if "50~mg target" in line:
            tgt = 50
        elif "200~mg target" in line:
            tgt = 200
        elif "1~g target" in line:
            tgt = 1000
        m = re.match(r"^(.+?) & (\d+) & (\d+|--) & (\d+|--) & (\d+|--) & (\d+|--) & (\d+|--) & (\d+|--) & (\d+|--) & (.*)\\\\", line)
        if not m or tgt is None or m.group(1) not in NAME:
            continue
        pw = NAME[m.group(1)]
        r = mine.get((tgt, pw))
        if r is None:
            mv = ["0"] * 8
        else:
            mv = [r["attempts"], r["valid"], r["within"], r["ok"], r["over"], r["stall"], r["budget"], r["time"]]
        pv = list(m.groups()[1:9])
        ok = all((a == b) or (a == "--" and (b == "0" or r is None or r["valid"] == "0")) for a, b in zip(pv, mv))
        excl_paper = m.group(10).strip()
        excl_mine = r["excl"] if r else "not run"
        out.append([p, i, f"{m.group(1)} {tgt} mg", "attempts/valid/within/ok/over/stall/budget/time",
                    "/".join(pv), "/".join(mv), "match" if ok else "mismatch",
                    f"exclusions paper: '{excl_paper}'; recomputed: '{excl_mine}'"])
    # ---- Main Table 1 closed-loop columns ----
    p = "paper/v2/tables/table_powders.tex"
    lines = open(os.path.join(ROOT, p)).read().splitlines()
    for i, line in enumerate(lines, 1):
        parts = [x.strip() for x in line.split("&")]
        if len(parts) < 7 or parts[0] not in T1NAME:
            continue
        pw = T1NAME[parts[0]]
        for t, cell in zip((50, 200, 1000), parts[3:6]):
            r = mine.get((t, pw))
            mv = "--" if (r is None or r["valid"] == "0") else f"{r['within']}/{r['valid']}"
            out.append([p, i, f"{parts[0]} {t} mg", "within limit / valid", cell, mv,
                        "match" if cell == mv else "mismatch",
                        "" if r is None else f"attempts {r['attempts']}"])
    with open(os.path.join(HERE, "table_rows.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["doc", "line", "row", "quantity", "paper_value", "recomputed_value", "status", "notes"])
        w.writerows(out)
    from collections import Counter
    print(Counter(r[6] for r in out))
    for r in out:
        if r[6] != "match":
            print(r)


if __name__ == "__main__":
    main()
