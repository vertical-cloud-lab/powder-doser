"""Checks of the design-log numbers (ai-counts audit).

Paper: main.tex:208, 429 "183 entries by mid-November 2026"; main.tex:221 "prints of 13 of the
72 part models the agents wrote: six were run with powder ..., six were assembled and checked
for fit ..., and one auger failed to print"; main.tex:239 / si.tex:591-599 "Of the 76 entries up
to October 2026 that made or changed a part model, the coding agent wrote 72 and 16 were
printed ... 41 recorded defects ... review 30, test 6, check 4, not recorded 1 ... do not fit 19,
bad inputs 7, unrequested 6"; design_log_cad_table.tex (per-family rows, "Excluded are 25
entries", "new requirements (18 entries)").

1. Counts DESIGN-LOG.md entries (### headings and ENTRY markers) and their date span.
2. Re-tallies every cell of the SI table from the coded rows of design_log_cad.csv (the
   coding itself is a summary: each row was coded by hand from the log and its thread).
3. Lists the printed rows, to compare with the 13 named in main.tex:221.
4. Counts log entries in the CAD subsystems up to 31 Oct 2026, to compare with 76 + 25.

Run from the repo root: python audit/numbers-check-2027-01-01/ai-counts/check_design_log.py
Writes nothing.
"""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
log = (ROOT / "DESIGN-LOG.md").read_text()

heads = re.findall(r"^### (\d{4}-\d{2}-\d{2}) — (.*)$", log, flags=re.M)
markers = re.findall(r"^<!-- ENTRY date=(\S+) pr=(\d+) -->", log, flags=re.M)
ids = re.findall(r'^<a id="(e\d{3})"></a>', log, flags=re.M)
print("DESIGN-LOG.md: ### entries", len(heads), "| ENTRY markers", len(markers),
      "| anchors", len(ids), "| first", heads[0][0], "| last", heads[-1][0])

# --- 2. table from CSV ---
rows = []
with open(ROOT / "paper/figures/data/design_log_cad.csv", newline="") as f:
    r = csv.reader(f)
    hdr = next(r)
    for rec in r:
        if len(rec) > len(hdr):  # e061: an unquoted comma in the notes field
            print(f"  malformed CSV row {rec[0]}: {len(rec)} fields, joining the extras into notes")
            rec = rec[:len(hdr) - 1] + [",".join(rec[len(hdr) - 1:])]
        rows.append(dict(zip(hdr, rec)))
print("design_log_cad.csv rows:", len(rows), "| dates", min(x["date"] for x in rows), "to",
      max(x["date"] for x in rows))
print("modelled_by:", dict(Counter(x["modelled_by"] for x in rows)))
print("printed:", dict(Counter(x["printed"] for x in rows)))
print("outcome:", dict(Counter(x["outcome"] for x in rows)))
print("requirement_changed:", dict(Counter(x["requirement_changed"] for x in rows)))

fails = []
for x in rows:
    if x["failures"].strip():
        for part in x["failures"].split(";"):
            part = part.strip()
            if part:
                typ, _, caught = part.partition(":")
                fails.append((x["entry"], x["family"], x["modelled_by"], typ.strip(), caught.strip()))
print("failures:", len(fails))
print(" by type:", dict(Counter(f[3] for f in fails)))
print(" caught by:", dict(Counter(f[4] for f in fails)))
print(" by modeller:", dict(Counter(f[2] for f in fails)))
fam = defaultdict(Counter)
for x in rows:
    fam[x["family"]]["entries"] += 1
    fam[x["family"]]["printed"] += x["printed"] == "yes"
    fam[x["family"]][x["outcome"]] += 1
    fam[x["family"]][x["modelled_by"]] += 1
for f in fails:
    fam[f[1]]["failures"] += 1
for k, v in fam.items():
    print(" ", k, dict(v))

# --- 3. printed rows ---
print("printed rows:")
for x in rows:
    if x["printed"] == "yes":
        print("  ", x["entry"], x["date"], x["family"], "|", x["modelled_by"], "|", x["outcome"],
              "|", x["title"][:60])

# --- 4. CAD-subsystem entries up to October ---
# map entry id -> date and title, and subsystem from the index table
idx = re.search(r"<!-- INDEX:START -->(.*?)<!-- INDEX:END -->", log, flags=re.S).group(1)
sub_of = {}
for line in idx.splitlines():
    m = re.match(r"\| (.+?) \| (\d+) \| (.*) \|$", line)
    if m:
        for e in re.findall(r"\(#(e\d{3})\)", m.group(3)):
            sub_of[e] = m.group(1)
dates = dict(zip(ids, [h[0] for h in heads]))
print("entries in index:", len(sub_of), "| index subsystems:", dict(Counter(sub_of.values())))
cad_subs = {"Scoop / excavator", "Sieve-cup alternatives (A–H)", "Auger", "Auger bracket",
            "Sealing cap", "Tap collar", "Doser module", "Mounting plate & hinge", "Multi-doser"}
upto_oct = [e for e in ids if dates[e] <= "2026-10-31" and sub_of.get(e) in cad_subs]
print("log entries in the nine CAD families' subsystems, to 31 Oct 2026:", len(upto_oct))
in_csv = {x["entry"] for x in rows}
print("  of which coded in the CSV:", len(in_csv & set(upto_oct)),
      "| CSV entries outside that set:", sorted(in_csv - set(upto_oct)))
print("  not in CSV:", len(set(upto_oct) - in_csv))

# --- 5. which CAD-subsystem entries are not coded, by date ---
titles = dict(zip(ids, [h[1] for h in heads]))
print("CAD-subsystem entries not coded in the CSV (id, date, subsystem, title):")
for e in sorted(set(upto_oct) - in_csv):
    print("  ", e, dates[e], sub_of[e], "|", titles[e][:70])
for cut in ("2026-08-19", "2026-08-31", "2026-09-30", "2026-10-31"):
    n = sum(1 for e in ids if dates[e] <= cut and sub_of.get(e) in cad_subs)
    print(f"CAD-subsystem entries to {cut}: {n} (76 coded + {n - 76} not coded)")
print("tool column of the agent rows:", dict(Counter(x["tool"] for x in rows if x["modelled_by"] == "AI coding agent")))
