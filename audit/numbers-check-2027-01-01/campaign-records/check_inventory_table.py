"""Compare each row of paper/figures/data/run_inventory_table.tex with the run folders:
start minute (folder stamp and run JSON started_utc), protocols (META blocks / JSON
parameters.blocks), doses (DOSE rows; +1 reconstructed for calcium lactate R2) and the
run JSON qc verdict.

Run from the repo root:
    python audit/numbers-check-2027-01-01/campaign-records/check_inventory_table.py
"""
import glob, json, os, re

tex = open("paper/figures/data/run_inventory_table.tex").read()
rows = re.findall(r"^(2026-\d\d-\d\d \d\d:\d\d) & (\d) & (.*?) & (.*?) & (.*?) & (\d+) & (.*?) \\\\$", tex, re.M)
folders = sorted(glob.glob("data/battery/2026*"))
print("table rows:", len(rows), " run folders:", len(folders))
for row, d in zip(rows, folders):
    start, rnd, powder, prot, loc, doses, screen = row
    name = os.path.basename(d)
    stamp = name[:16]
    fstart = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}"
    js = glob.glob(d + "/run_*.json")
    j = json.load(open(js[0])) if js else {}
    jstart = (j.get("started_utc") or "")[:16].replace("T", " ")
    raws = glob.glob(d + "/raw_serial_*.log")
    blocks, ndose = None, 0
    if raws:
        for line in open(raws[0], errors="replace"):
            if line.startswith("META,blocks,") and blocks is None:
                blocks = line.strip().split(",")[2]
            if line.startswith("DOSE,"):
                ndose += 1
    elif j:
        blocks = (j.get("parameters") or {}).get("blocks")
        ndose = len(j.get("doses") or [])
    amend = any("sixth dose" in (a.get("summary") or "") for a in (j.get("amendments") or []))
    flags = []
    if fstart != start: flags.append(f"folder start {fstart}")
    if jstart and jstart != start: flags.append(f"json start {jstart}")
    if (blocks or "--") != prot: flags.append(f"blocks {blocks}")
    if ndose != int(doses): flags.append(f"DOSE rows {ndose}")
    if amend: flags.append("JSON amendment: six doses ran, sixth reconstructed")
    print(f"{start} | {powder:22s} | {prot:8s} | doses {doses} | {screen[:45]:45s} | "
          f"{(j.get('qc') or {}).get('verdict')} | {'; '.join(flags) or 'ok'}")
