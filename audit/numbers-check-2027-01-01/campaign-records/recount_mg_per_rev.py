"""Protocol C mean mass per revolution at servo tilt 45 (tube 22.5 deg), per round-1 run,
from raw serial CSV rows (run JSON trials where no raw log survives). Compare with the
'mg per rev.' column of paper/v2/tables/table_powders.tex.

Run from the repo root:
    python audit/numbers-check-2027-01-01/campaign-records/recount_mg_per_rev.py
"""
import glob, json, os, statistics as st

for d in sorted(glob.glob("data/battery/202608*")):
    js = glob.glob(d + "/run_*.json")
    if not js:
        continue
    j = json.load(open(js[0]))
    qc = j.get("qc") or {}
    raws = glob.glob(d + "/raw_serial_*.log")
    deltas = []
    if raws:
        for line in open(raws[0], errors="replace"):
            if line.startswith("CSV,C,45.0,rotation"):
                deltas.append(float(line.split(",")[9]) * 1000)
    else:
        deltas = [t["delta_g"] * 1000 for t in j["trials"]
                  if t["block"] == "C" and float(t["tilt_deg"]) == 45.0]
    if not deltas:
        continue
    m = st.mean(deltas); se = st.stdev(deltas) / len(deltas) ** 0.5
    print("%-45s valid=%-5s n=%d mean=%7.1f mg  sem=%5.1f  resolved(mean>2se)=%s" % (
        os.path.basename(d), qc.get("valid_for_cross_powder_comparison"), len(deltas), m, se, m > 2 * se))
