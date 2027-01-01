"""Recount the closed-loop columns of paper/v2/tables/table_powders.tex from the raw
DOSE lines (raw serial logs; run JSON for the two brown-rice runs without a raw log),
plus the calcium-lactate round-2 dose 5 that the run JSON amendment reconstructs.

Validity (main text / SI sec. doses): run passed screening (run JSON qc.valid True),
the auger or solenoid moved (auger_rev > 0 or taps > 0), except the two 50 mg doses the
SI counts as valid overshoots (short continuous spin, 62 and 55 mg). Pass: |error| <=
10% at 50 mg, <= 5% at 200 mg and 1 g.

Run from the repo root:
    python audit/numbers-check-2027-01-01/campaign-records/recount_powder_table.py
"""
import collections, glob, json, os

rows = []
for d in sorted(glob.glob("data/battery/2026*")):
    name = os.path.basename(d)
    js = glob.glob(d + "/run_*.json")
    if not js:
        continue
    j = json.load(open(js[0]))
    valid = bool((j.get("qc") or {}).get("valid_for_cross_powder_comparison"))
    powder = (j.get("powder_id") or "").replace("-demo", "")
    raws = glob.glob(d + "/raw_serial_*.log")
    doses = []
    if raws:
        for line in open(raws[0], errors="replace"):
            if line.startswith("DOSE,"):
                p = line.strip().split(",")
                doses.append(dict(target=float(p[2]), got=float(p[3]), status=p[5],
                                  rev=float(p[7]), taps=int(p[8]),
                                  block=p[11] if len(p) > 11 else "G"))
    else:
        for x in j.get("doses") or []:
            doses.append(dict(target=x["target_g"], got=x["dispensed_g"], status=x["status"],
                              rev=x["auger_rev"], taps=x["taps"], block=x.get("block") or "G"))
    if name.startswith("20260909T225206Z"):
        # amendment: dose 5 ran; ~164.5 mg, stalled, taps ~150
        doses.append(dict(target=0.2, got=0.1645, status="stalled", rev=0.6, taps=150, block="H"))
    for x in doses:
        x.update(run=name, powder=powder, run_valid=valid)
        rows.append(x)

def lim(t):
    return 0.1 * t if abs(t - 0.05) < 1e-9 else 0.05 * t

tab = collections.defaultdict(lambda: [0, 0])
excluded = []
for x in rows:
    if not x["run_valid"]:
        continue
    if "demo" in x["run"] or x["run"].startswith("20260904T001821Z"):
        continue
    actuated = x["rev"] > 0 or x["taps"] > 0
    if not actuated:
        # SI: two 50 mg no-revolution doses counted as valid overshoots (62 and 55 mg)
        if abs(x["target"] - 0.05) < 1e-9 and round(x["got"] * 1000) in (62, 55):
            pass
        else:
            excluded.append((x["run"], x["target"], x["got"], x["status"]))
            continue
    key = (x["powder"], x["target"])
    tab[key][1] += 1
    if abs(x["got"] - x["target"]) <= lim(x["target"]) + 1e-12:
        tab[key][0] += 1

print("excluded (valid run, no actuation):", excluded)
tot = collections.defaultdict(lambda: [0, 0])
for k in sorted(tab):
    print(k, "%d/%d" % tuple(tab[k]))
    tot[k[1]][0] += tab[k][0]; tot[k[1]][1] += tab[k][1]
print("totals by target:", {k: "%d/%d" % tuple(v) for k, v in tot.items()})
