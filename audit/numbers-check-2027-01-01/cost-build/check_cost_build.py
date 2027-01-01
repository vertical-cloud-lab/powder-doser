#!/usr/bin/env python3
"""Recompute the cost, BOM, build and pin numbers of the paper from committed files.

Checks (all read-only, committed files only):
  1. SI Table S1 (tbl:bom): line items, per-channel and shared subtotals, total,
     against the unrounded vendor prices in hardware/vibration-motor-and-solenoid.md.
  2. SI Table S2 (tbl:mechbom): every row against cad/full-assembly/BOM.md, and the
     caption's counts (25 line items; 11 printed, 4 purchased, 52 fasteners, 1 board).
  3. SI Table S5 (tbl:pins) and the flashing steps: against
     hardware/test-module/firmware/config.py, main.py, main_three_phase.py, powder_battery.py.
  4. Cost comparison: USAspending amounts in paper/references.bib against si.tex and
     main.tex, the quoted range, and the "more than two orders of magnitude" ratio.

Run from the repo root:
    python audit/numbers-check-2027-01-01/cost-build/check_cost_build.py
"""
from __future__ import annotations

import ast
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[3]
SI = (ROOT / "paper/si.tex").read_text()
MAIN = (ROOT / "paper/main.tex").read_text()
FW = ROOT / "hardware/test-module/firmware"


def table_body(tex: str, label: str) -> str:
    i = tex.index(r"\label{" + label + "}")
    j = tex.index(r"\end{tabular}", i)
    return tex[i:j]


def rows(body: str):
    for line in body.splitlines():
        line = line.strip()
        if line.endswith(r"\\") and "&" in line and not line.startswith(r"\multicolumn"):
            yield [c.strip() for c in line[:-2].split("&")]


def say(section, *a):
    print(f"[{section}]", *a)


# ---------------------------------------------------------------------------
# 1. Electronics BOM (Table S1)
# ---------------------------------------------------------------------------
body = table_body(SI, "tbl:bom")
per, shared, cur = [], [], None
for line in body.splitlines():
    if "Per channel" in line:
        cur = per
    elif "Shared (one per platform)" in line:
        cur = shared
    elif "Total, single-channel" in line:
        cur = None
        total_txt = re.search(r"approx\$(\d+)", line).group(1)
    elif cur is not None and line.strip().endswith(r"\\") and "&" in line:
        part, qty, price, src = [c.strip() for c in line.strip()[:-2].split("&")]
        cur.append((part, qty, float(price), src))
per_sum = sum(p for _, _, p, _ in per)
sh_sum = sum(p for _, _, p, _ in shared)
say("bom", f"per-channel lines={len(per)} subtotal={per_sum:.2f}")
say("bom", f"shared lines={len(shared)} subtotal={sh_sum:.2f}")
say("bom", f"total (as printed prices, servo line = 24 for two) = {per_sum + sh_sum:.2f}; paper says approx {total_txt}")
say("bom", f"total if 24 were the per-servo price (x2) = {per_sum + sh_sum + 24:.2f}")

# unrounded vendor prices from hardware/vibration-motor-and-solenoid.md
HW = (ROOT / "hardware/vibration-motor-and-solenoid.md").read_text()


def hw_price(pattern: str) -> float:
    m = re.search(pattern, HW)
    if not m:
        raise SystemExit(f"price not found: {pattern}")
    return float(m.group(1))


vendor = {
    "NEMA-11": (13 + 15) / 2,                                     # "$13-15"
    "Tic T500": hw_price(r"\*\*Pololu Tic T500\*\*.*?\| 1 \| \$([\d.]+)"),
    "shunt": hw_price(r"\*\*Pololu 33 V / 9 W shunt regulator\*\*.*?\| 1 \| \$([\d.]+)"),
    "solenoid": hw_price(r"\| 4 \| JF-0530B.*?\| 1 \| \$([\d.]+)"),
    "DRV8871": hw_price(r"\| 5 \| Adafruit DRV8871.*?\| 1 \| \$([\d.]+)"),
    "ERM": hw_price(r"\| 2 \| Vibrating Mini Motor Disc.*?\| 1 \| \$([\d.]+)"),
    "DRV2605L": hw_price(r"\| 1 \| Adafruit DRV2605L.*?\| 1 \| \$([\d.]+)"),
    "Mean Well brick": hw_price(r"\| 13 \| \*\*Mean Well GST60A12-P1J\*\*.*?\| \$([\d.]+)"),
    "line cord": 5.0,                                              # "~$5"
    "pigtail": 2.50,                                               # "~$2.50"
    "D24V22F5": hw_price(r"\| 15 \| \*\*Pololu D24V22F5\*\*.*?\| 1 \| \$([\d.]+)"),
}
for k, val in vendor.items():
    say("bom-vendor", f"{k}: {val}")
psu = vendor["Mean Well brick"] + vendor["line cord"] + vendor["pigtail"]
say("bom-vendor", f"supply + cord + pigtail = {psu:.2f} (paper 26)")
unrounded = (vendor["NEMA-11"] + vendor["Tic T500"] + vendor["shunt"] + vendor["solenoid"]
             + vendor["DRV8871"] + vendor["ERM"] + vendor["DRV2605L"] + 24 + 5
             + 6 + 9 + psu + vendor["D24V22F5"] + 10)
say("bom-vendor", f"total with unrounded vendor prices (servo pair 24, Pico W 6, Waveshare 9, generic lines as printed) = {unrounded:.2f}")
say("bom", f"with printed parts (<$10): total < {per_sum + sh_sum + 10:.2f}")
# items with no vendor record in hardware/
for name in ["Pico-2CH", "19979", "MG996R", "Pico W"]:
    say("bom-trace", f"'{name}' in hardware/vibration-motor-and-solenoid.md: {name in HW}")

# ---------------------------------------------------------------------------
# 2. Mechanical BOM (Table S2) against cad/full-assembly/BOM.md
# ---------------------------------------------------------------------------
si_rows = [r for r in rows(table_body(SI, "tbl:mechbom")) if r[0].isdigit()]
md = (ROOT / "cad/full-assembly/BOM.md").read_text()
md_rows = []
for line in md.splitlines():
    m = re.match(r"\|\s*(\d+)\s*\|(.*)\|\s*(\d+)\s*\|(.*)\|(.*)\|\s*(\d+)\s*\|\s*$", line)
    if m:
        md_rows.append((int(m.group(1)), m.group(2).strip(), int(m.group(3)), m.group(4).strip(), int(m.group(6))))
mism = []
for s, mrow in zip(si_rows, md_rows):
    no, qty, typ, step = int(s[0]), int(s[2]), s[3], int(s[5])
    if (no, qty, typ, step) != (mrow[0], mrow[2], mrow[3], mrow[4]):
        mism.append((s, mrow))
    # McMaster numbers
    mc_si = re.findall(r"\d{5}A\d{3}", s[4])
    if mc_si:
        mc_md = re.findall(r"\d{5}A\d{3}", md.splitlines()[[i for i, l in enumerate(md.splitlines()) if l.startswith(f"| {no} |")][0]])
        if mc_si[0] != mc_md[0]:
            mism.append(("mcmaster", no, mc_si, mc_md))
say("mechbom", f"SI rows={len(si_rows)} BOM.md rows={len(md_rows)} row mismatches={mism}")
cnt = {}
lines_by_type = {}
for s in si_rows:
    t = s[3].split(" (")[0]
    cnt[t] = cnt.get(t, 0) + int(s[2])
    lines_by_type[t] = lines_by_type.get(t, 0) + 1
say("mechbom", f"pieces by type={cnt}; line items by type={lines_by_type}; total pieces={sum(cnt.values())}")
m3_screws = sum(int(s[2]) for s in si_rows if s[1].startswith("M3$\\times$"))
m3_nuts = sum(int(s[2]) for s in si_rows if s[1].startswith("M3 ") and "nut" in s[1])
non_m3 = [(s[1], int(s[2])) for s in si_rows if s[3] == "Fastener" and not s[1].startswith("M3")]
say("mechbom", f"M3 screws={m3_screws}, M3 nuts={m3_nuts}; non-M3 fasteners={non_m3} (Table S1 line says 'Fasteners (M3)')")
steps = [l for l in md.splitlines() if re.match(r"^\d+\. ", l)]
say("mechbom", f"build steps in BOM.md = {len(steps)}")
fig1 = re.search(r"\(b\) Exploded view.*?\(c\)", MAIN, re.S).group(0)
nums = re.findall(r"\((\d+)\)", fig1)
say("fig1", f"numbered parts in Fig. 1b caption = {len(nums)}: {nums}")

# ---------------------------------------------------------------------------
# 3. Pin table and firmware settings
# ---------------------------------------------------------------------------
cfg = {}
for node in ast.parse((FW / "config.py").read_text()).body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        try:
            cfg[node.targets[0].id] = ast.literal_eval(node.value)
        except ValueError:
            pass
mainpy = (FW / "main.py").read_text()
mtp = (FW / "main_three_phase.py").read_text()
pins = {r[0]: r for r in rows(table_body(SI, "tbl:pins")) if r[0] != "Pico pin"}
expect = {
    "GP0": cfg["PIN_I2C_SDA"] == 0,
    "GP1": cfg["PIN_I2C_SCL"] == 1,
    "GP14": cfg["PIN_HAPT_EN"] == 14 and "_out(config.PIN_HAPT_EN, 1)" in mainpy,
    "GP2": cfg["PIN_SERVO_SIG2"] == 2 and "_pwm(config.PIN_SERVO_SIG2, freq=50" in mainpy,
    "GP15": cfg["PIN_SERVO_SIG"] == 15 and "_pwm(config.PIN_SERVO_SIG, freq=50" in mainpy
            and (cfg["SERVO_MIN_PULSE_US"], cfg["SERVO_MAX_PULSE_US"]) == (500, 2400),
    "GP4": cfg["PIN_TIC_TX"] == 4 and cfg["TIC_UART_ID"] == 1 and cfg["TIC_BAUD"] == 9600,
    "GP5": cfg["PIN_TIC_RX"] == 5,
    "GP10": cfg["PIN_SOL_IN1"] == 10 and "_pwm(config.PIN_SOL_IN1, freq=20_000" in mainpy
            and "_pwm(config.PIN_SOL_IN1, freq=20_000" in mtp,
    "GP11": cfg["PIN_SOL_IN2"] == 11,
    "GP12": cfg["PIN_SCALE_TX"] == 12 and cfg["SCALE_UART_ID"] == 0
            and (cfg["SCALE_BAUD"], cfg["SCALE_BITS"], cfg["SCALE_PARITY"], cfg["SCALE_STOP"]) == (19200, 8, 0, 1),
    "GP13": cfg["PIN_SCALE_RX"] == 13,
    "3V3": "Power the module from the Pico's *3V3* pin (NOT 5 V)" in (FW / "config.py").read_text(),
}
for pin, ok in expect.items():
    say("pins", pin, "in SI table" if pin in pins else "MISSING from SI table", "| firmware agrees:", ok)
used = sorted(v for k, v in cfg.items() if k.startswith("PIN_"))
say("pins", f"GPIOs used by config.py = {used}; all <= 15: {max(used) <= 15}; all in SI table: {all(f'GP{g}' in pins for g in used)}")
say("fw", f"microsteps={cfg['STEPPER_MICROSTEPS']} full steps/rev={cfg['STEPPER_FULL_STEPS_REV']} Tic baud={cfg['TIC_BAUD']}")
say("fw", f"MicroPython requirement in main.py docstring: {re.search(r'MicroPython [0-9.]+\+', mainpy).group(0)}")
ratio = re.search(r"AUGER_GEAR_RATIO = ([\d.]+) / ([\d.]+)", mtp)
plate = re.search(r"PLATE_GEAR_RATIO = ([\d.]+)", mtp)
say("fw", f"AUGER_GEAR_RATIO = {ratio.group(1)}/{ratio.group(2)} = {float(ratio.group(1)) / float(ratio.group(2))}; PLATE_GEAR_RATIO = {plate.group(1)}")
pb = (FW / "powder_battery.py").read_text()
tilts = ast.literal_eval(re.search(r"TILTS_DEG\s*=\s*(\[[^\]]*\])", pb).group(1))
say("fw", f"battery tilt settings {tilts} -> tube {[t / float(plate.group(1)) for t in tilts]}")
say("fw", f"battery ROTATION_RPM={re.search(r'ROTATION_RPM\s*=\s*([\d.]+)', pb).group(1)} SPEED_RPMS={re.search(r'SPEED_RPMS\s*=\s*(\[[^\]]*\])', pb).group(1)} -> 60/15 = {60 / 15:.2f} s per rev")
for cmd in ["h", "s", "r", "t", "a", "!"]:
    present = (f'cmd == "{cmd}"' in mainpy) or (f'"{cmd}",' in mainpy and "cmd in (" in mainpy)
    say("fw", f"main.py command '{cmd}': {present}")
imports = sorted(set(re.findall(r"^import (\w+)", mainpy, re.M)) | set(re.findall(r"^\s+import (\w+)", mainpy, re.M)))
say("fw", f"main.py imports: {imports}")

# ---------------------------------------------------------------------------
# 4. Cost comparison
# ---------------------------------------------------------------------------
bib = (ROOT / "paper/references.bib").read_text()
amounts = {}
for key in ["USAspendingQuantos2009", "USAspendingQB52012", "USAspendingFDADosing2014",
            "USAspendingXPR2021", "USAspendingGDUP2019"]:
    ent = re.search(r"@misc\{" + key + r",(.*?)\n\}", bib, re.S).group(1)
    amt = int(re.search(r"\\\$([\d,]+)", ent).group(1).replace(",", ""))
    yr = int(re.search(r"year = \{(\d+)\}", ent).group(1))
    amounts[key] = (amt, yr)
    in_si = f"\\${amt:,}".replace(",", ",") in SI
    say("compare", f"{key}: bib ${amt:,} ({yr}); amount in si.tex: {in_si}")
mt = [v for k, v in amounts.items() if k != "USAspendingGDUP2019"]
lo, hi = min(a for a, _ in mt), max(a for a, _ in mt)
yrs = (min(y for _, y in mt), max(y for _, y in mt))
say("compare", f"METTLER range ${lo:,}-{hi:,} ({yrs[0]}-{yrs[1]}); main.tex has 'US\\$43,665--78,255 (2009--2021)': {'US\\$43,665--78,255 (2009--2021)' in MAIN}")
doser = per_sum + sh_sum
for label, d in [("BOM total", doser), ("under-$200 bound", 200.0), ("BOM + PLA bound", doser + 10)]:
    rs = {k: round(a / d, 1) for k, (a, _) in amounts.items()}
    say("compare", f"ratio commercial/doser using {label} ({d:.2f}): min {min(rs.values())} (>100: {min(rs.values()) > 100}); {rs}")
# Powder Ranger: internal arithmetic of the stated costs
say("compare", f"Powder Ranger: weigh cell share of total = {6741 / 7657.53:.3f}; remainder without weigh cell = CA${7657.53 - 6741:.2f}")

# ---------------------------------------------------------------------------
# 5. Fasteners of Table S2 at McMaster-Carr's own prices (catalog rows committed
#    in cad/full-assembly/components/mcmaster/catalog_rows.json, read 2 Oct 2026)
# ---------------------------------------------------------------------------
import json  # noqa: E402

cat = json.loads((ROOT / "cad/full-assembly/components/mcmaster/catalog_rows.json").read_text())
pack = {}
for pg in cat["pages"]:
    for pn, rs in pg["rows"].items():
        cells = [c.strip() for c in rs[0]["row"].split("|")]
        i = cells.index(pn)              # small pack: qty just before the PN, price just after
        qty = int(cells[i - 1].replace(",", ""))
        price = float(cells[i + 1])
        pack[pn] = (qty, price)
need = {}
for s in si_rows:
    mc = re.findall(r"\d{5}A\d{3}", s[4])
    if mc:
        need[mc[0]] = int(s[2])
one_pack_each = sum(pack[pn][1] for pn in need)
pro_rata = sum(pack[pn][1] / pack[pn][0] * n for pn, n in need.items())
for pn, n in need.items():
    say("fasteners", f"{pn}: need {n}, small pack {pack[pn][0]} for ${pack[pn][1]:.2f}")
say("fasteners", f"{len(need)} McMaster part numbers; smallest packs of each = ${one_pack_each:.2f}; pro rata for the {sum(need.values())} pieces = ${pro_rata:.2f}; Table S1 line 'Fasteners (M3), bulk capacitors' = $5")
say("fasteners", f"Table S1 total with the $5 line replaced by the smallest McMaster packs = ${per_sum + sh_sum - 5 + one_pack_each:.2f} (+ PLA < $10)")
say("fasteners", f"Table S1 total with the $5 line replaced by pro-rata fastener cost (capacitors not priced) = ${per_sum + sh_sum - 5 + pro_rata:.2f}")
