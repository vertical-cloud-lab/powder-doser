"""Bill of materials for one tri-auger station (issue #228, 4 Dec 2026).

The quantities come from the CAD: model.json, which review_media.py writes from Ethan's Onshape assembly of 4 Dec
and the parts the renders add (actuators, U-brackets, solenoids, fasteners).  The prices are poster_figures.BOM
and its PLA estimate (1 Dec), so the total matches poster/cost.json.  Nothing here was re-priced.

    python bom.py        # bom.csv, BOM.md and media/bom_cost.png (no CAD, no API calls)
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import poster_figures as PF   # noqa: E402  (prices, PLA settings, part names)

MODEL = json.loads((HERE / "model.json").read_text())
COUNT = MODEL["counts"]
VOL = MODEL["printed_volumes"]
PLA = PF.PLA
PRICE = {item: (qty, unit, src) for item, qty, unit, src in PF.BOM}


def grams(key):
    return VOL[key]["cm3_now"] * PLA["density_g_cm3"] * PLA["fill"]


# (subsystem, item, spec, model key or None, qty, status, price key or None, notes)
PRINTED = [
    ("Structure", "Tri-star base", "one print, three hinge pairs", "base", "New print",
     "Ethan's Onshape part; check the leg holes' countersink (see the review list)"),
    ("Structure", "Leg head", "printed head with arm, sleeve and the actuator's tab", "leg", "New print",
     "the biggest print: 3 of them are about 1.65 kg of the station's PLA"),
    ("Structure", "Foot", "printed", "foot", "New print", ""),
    ("Module", "Mounting plate", "today's plate without its gears", "plate", "Modified print", ""),
    ("Module", "Clevis block", "joins the actuator's rod end to the plate", "clevis", "New print", ""),
    ("Module", "Tap bracket (#203)", "carries the tube and the solenoid", "tap", "New print", ""),
    ("Module", "Rear bracket", "carries the tube", "bracket", "Reused design", ""),
    ("Module", "Auger", "holds the powder and screws it out", "auger", "Reused design", ""),
    ("Module", "Auger cap", "closes the fill end", "cap", "Reused design", ""),
    ("Module", "Drive pinion, 20T", "onto the auger's 44T gear", "pinion", "Reused design", ""),
]
BOUGHT = [
    ("Tilt", "Linear actuator", "Actuonix P16-200-22-12-P (200 mm, 22:1, 12 V, potentiometer)", "housing", "Bought",
     "Actuonix P16-200-22-12-P linear actuator", "ships with its U-bracket and the #8-32 rear-pin screw and nut"),
    ("Tilt", "Actuator control board", "Actuonix LAC", None, "Bought", "Actuonix LAC actuator control board",
     "or read the pot on a Pico ADC pin and drive with a DRV8871 (about $128 less for 3)"),
    ("Auger drive", "Stepper motor", "NEMA 11, StepperOnline 11HS18-0674S", "stepper", "Reused design",
     "NEMA 11 stepper 11HS18-0674S", ""),
    ("Auger drive", "Stepper controller", "Pololu Tic T500 (#3135)", None, "Reused design",
     "Pololu Tic T500 stepper controller", "or a TMC2209, as the production plan does (about $84 less for 3)"),
    ("Auger drive", "Shunt regulator", "Pololu #3776", None, "Reused design", "Pololu #3776 shunt regulator",
     "one per stepper channel"),
    ("Tapping", "Solenoid", "Adafruit 412 (JF-0530B, 12 V)", "solenoid", "Reused design", "Adafruit 412 solenoid", ""),
    ("Tapping", "Solenoid driver", "Adafruit DRV8871 (#3190)", None, "Reused design", "Adafruit DRV8871 solenoid driver",
     ""),
    ("Controller and power", "Microcontroller", "Raspberry Pi Pico W", None, "Reused design", "Raspberry Pi Pico W",
     "one for all three modules: count its pins (3 Tic, 3 LAC or ADC, 3 solenoid, RS-232)"),
    ("Controller and power", "12 V supply", "Mean Well GST60A12-P1J (60 W), cord and pigtail", None, "Reused design",
     "Mean Well GST60A12-P1J 12 V supply, cord and pigtail",
     "today's 60 W unit: three P16s and three steppers at once could come close to its 5 A"),
    ("Controller and power", "5 V regulator", "Pololu D24V22F5 (#2858)", None, "Reused design",
     "Pololu D24V22F5 5 V regulator", ""),
    ("Controller and power", "Balance link", "Waveshare Pico-2CH-RS232", None, "Reused design",
     "Waveshare Pico-2CH-RS232 (balance link)", ""),
    ("Controller and power", "Breadboard, wires, capacitors", "", None, "Reused design",
     "Breadboard, wires, capacitors", "a rough figure: no harness is designed yet"),
    ("Structure", "Leg tube", "aluminium square tube 20 x 20 x 1.5 mm, 280 mm long", "tube", "Bought",
     "20 x 20 x 1.5 mm aluminium tube, 3 x 280 mm", "the $15 is an estimate for all three"),
]
# fasteners: (model key, item, where); all inside the one "Screws, nuts, pins" estimate
FASTENERS = [
    ("cb_screw", "M3 x 10 socket head screw", "clevis block to plate"),
    ("cb_nut", "M3 hex nut", "clevis block's nut pockets"),
    ("clevis_pin", "M4 x 20 socket head screw", "the actuator's top (clevis) pin"),
    ("clevis_nut", "M4 nyloc nut", "on the clevis pin"),
    ("rear_pin", "#8-32 x 5/8 in pan head screw", "the actuator's rear pin; ships with the P16"),
    ("rear_nut", "#8-32 lock nut", "on the rear pin; ships with the P16"),
    ("ub_screw", "M3 x 12 button head screw", "U-bracket to the leg's tab"),
    ("ub_nut", "M3 hex nut", "U-bracket screw"),
    ("hinge_screw", "M5 x 25 socket head screw", "hinges, one per tower (how they are held is a guess)"),
    ("leg_screw", "M4 x 25 countersunk screw (ISO 10642)", "leg heads to the base"),
    ("leg_nut", "M4 hex nut", "in the leg heads' nut traps"),
    ("height_pin", "M5 x 40 hex bolt", "leg height pin"),
    ("wing_nut", "M5 wing nut", "leg height pin"),
    ("foot_screw", "M4 x 35 socket head screw", "foot to tube"),
    ("foot_nut", "M4 nyloc nut", "foot screw"),
    (None, "M3 x 6 socket head screw", "solenoid's ears to the tap bracket (2 per solenoid)"),
    (None, "M3 hex nut", "solenoid's ear screws"),
]
NOT_IN_CAD = [
    ("M2.5 screws, stepper to plate", "12 (4 per NEMA 11)", "not in either model"),
    ("Screws holding the rear and tap brackets to each plate", "to count from today's doser", "not in either model"),
    ("Set screw, pinion to stepper shaft", "3", "not in either model"),
    ("Cables: 3 actuators, 3 steppers, 3 solenoids, routed over 0-90 deg of tilt", "-",
     "no harness or strain relief designed"),
    ("Mount or box for the controller, 3 Tics, 3 LACs, 3 DRV8871s and the supply", "-", "not designed"),
    ("Power switch / emergency stop", "-", "not designed"),
    ("Beaker riser or column on the balance pan", "1", "a placeholder in the renders"),
]


def build():
    rows = []
    for sub, item, spec, key, status, notes in PRINTED:
        n = VOL[key]["count"]
        g = grams(key)
        usd = g * n * PLA["usd_per_kg"] / 1000
        rows.append(dict(subsystem=sub, item=item, spec=spec, qty=n, status=status, make_buy="Print (PLA)",
                         unit_usd=round(g * PLA["usd_per_kg"] / 1000, 2), ext_usd=round(usd, 2), raw=usd,
                         grams_each=round(g), source=f"{VOL[key]['cm3_now']} cm3 solid in Onshape, x {PLA['fill']:.0%} "
                                                     f"fill x {PLA['density_g_cm3']} g/cm3, ${PLA['usd_per_kg']:.0f}/kg",
                         in_cad="yes", notes=notes))
    for sub, item, spec, key, status, pk, notes in BOUGHT:
        qty, unit, src = PRICE[pk]
        n = COUNT.get(key, qty) if key not in (None, "solenoid") else qty
        if key == "tube":
            n, unit_each = COUNT["tube"], round(unit / COUNT["tube"], 2)
        else:
            unit_each = unit
        rows.append(dict(subsystem=sub, item=item, spec=spec, qty=n, status=status, make_buy="Buy",
                         unit_usd=unit_each, ext_usd=round(qty * unit, 2), raw=qty * unit, grams_each="", source=src,
                         in_cad="yes" if key else "no (electronics)", notes=notes))
    qty_f = 0
    for key, item, where in FASTENERS:
        n = COUNT.get(key, 0) if key else 2 * COUNT["tap"]
        qty_f += n
        rows.append(dict(subsystem="Fasteners", item=item, spec=where, qty=n, status="Bought", make_buy="Buy",
                         unit_usd="", ext_usd="", raw=0.0, grams_each="", source="in the screws, nuts and pins estimate",
                         in_cad="yes", notes=""))
    q, unit, src = PRICE["Screws, nuts, pins"]
    rows.append(dict(subsystem="Fasteners", item="Screws, nuts and pins (all of the above)", spec=f"{qty_f} pieces",
                     qty=1, status="Bought", make_buy="Buy", unit_usd=unit, ext_usd=unit, raw=unit, grams_each="", source=src,
                     in_cad="yes", notes="an estimate, not priced line by line"))
    total = round(sum(r.pop("raw") for r in rows), 2)
    order = ["Structure", "Module", "Tilt", "Auger drive", "Tapping", "Controller and power", "Fasteners"]
    rows.sort(key=lambda r: order.index(r["subsystem"]))          # stable: keeps each group's own order
    return rows, total, qty_f


def chart(rows, total):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for b in (False, True):
        font_manager.fontManager.addfont(PF.font_path(b))
    fam = font_manager.FontProperties(fname=PF.font_path()).get_name()
    plt.rcParams.update({"font.family": fam, "text.parse_math": False})
    groups = {}
    for r in rows:
        if r["ext_usd"] == "":
            continue
        g = {"Tilt": "Tilt: 3 actuators + 3 control boards", "Auger drive": "Auger drive: steppers, controllers",
             "Tapping": "Tapping: solenoids, drivers", "Controller and power": "Controller, power, balance link",
             "Fasteners": "Leg tubes and fasteners"}.get(r["subsystem"], "Printed parts (PLA)")
        if r["item"] == "Leg tube":
            g = "Leg tubes and fasteners"
        if r["make_buy"].startswith("Print"):
            g = "Printed parts (PLA)"
        groups[g] = groups.get(g, 0) + r["ext_usd"]
    # the actuators on their own, they are most of the money
    act = sum(r["ext_usd"] for r in rows if r["item"] == "Linear actuator")
    lac = sum(r["ext_usd"] for r in rows if r["item"] == "Actuator control board")
    groups.pop("Tilt: 3 actuators + 3 control boards", None)
    groups["Tilt: 3 Actuonix P16-200 actuators"] = act
    groups["Tilt: 3 LAC control boards"] = lac
    items = sorted(groups.items(), key=lambda kv: kv[1])
    INK, INK2, GRID, BLUE = "#191919", "#666666", "#e3e3e3", "#257de0"
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
    fig.subplots_adjust(left=0.33, right=0.93, top=0.80, bottom=0.12)
    ys = range(len(items))
    ax.barh(list(ys), [v for _, v in items], height=0.56, color=BLUE, edgecolor="white", linewidth=2)
    for y, (name, v) in zip(ys, items):
        ax.text(v + 6, y, f"${v:,.0f}", va="center", ha="left", fontsize=17, color=INK, fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([n for n, _ in items], fontsize=16, color=INK)
    ax.set_xlim(0, 400)
    ax.set_xticks([0, 100, 200, 300, 400])
    ax.set_xticklabels(["$0", "$100", "$200", "$300", "$400"], fontsize=13, color=INK2)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    fig.text(0.03, 0.92, f"One tri-auger station: about ${total:,.0f} in parts, before the balance", fontsize=24,
             fontweight="bold", color=INK)
    fig.text(0.03, 0.855, "The actuators and their boards are more than half of it", fontsize=17, color=INK2)
    fig.text(0.03, 0.035, "Prices from poster_figures.py (1 Dec 2026): RobotShop and DigiKey for the actuator and "
                          "board, the repo's earlier bill of materials for the electronics, estimates for the tube "
                          "and fasteners.", fontsize=11.5, color=INK2)
    out = HERE / "media" / "bom_cost.png"
    fig.savefig(out, dpi=150, facecolor="white")
    plt.close(fig)
    return out


def write_md(rows, total, qty_f):
    L = ["# Bill of materials: one tri-auger station", "",
         f"Generated by [`bom.py`](bom.py) from [`model.json`](model.json) (the parts in Ethan's Onshape assembly on "
         f"4 Dec 2026, plus the actuators, U-brackets, solenoids and fasteners the renders add) and the prices "
         f"in [`poster_figures.py`](../poster_figures.py) (1 Dec). **Total: ${total:,.2f}** for one station, "
         f"without the balance. That matches `poster/cost.json` (rounded to $860 on the poster). The CSV is "
         f"[`bom.csv`](bom.csv).", "",
         "Status: **New print** is a new part for this design; **Modified print** is today's part changed; "
         "**Reused design** is the same part or board as today's single-auger doser (a new copy is needed for each "
         "module); **Bought** is new to the doser.", ""]
    cur = None
    for r in rows:
        if r["subsystem"] != cur:
            cur = r["subsystem"]
            L += ["", f"## {cur}", "", "| Item | Spec | Qty | Status | Each | Total | Source | Notes |",
                  "|---|---|---|---|---|---|---|---|"]
        each = f"${r['unit_usd']:,.2f}" if r["unit_usd"] != "" else ""
        tot = f"${r['ext_usd']:,.2f}" if r["ext_usd"] != "" else ""
        g = f" ({r['grams_each']} g each)" if r["grams_each"] != "" else ""
        L.append(f"| {r['item']} | {r['spec']}{g} | {r['qty']} | {r['status']} | {each} | {tot} | {r['source']} | "
                 f"{r['notes']} |")
    L += ["", f"**Fasteners in the CAD: {qty_f}.** They are priced as one estimate.", "",
          "## Not in the CAD or the BOM yet", "", "| What | How many | Why it's listed |", "|---|---|---|"]
    for w, n, why in NOT_IN_CAD:
        L.append(f"| {w} | {n} | {why} |")
    L += ["", "## Not counted in the total", "",
          "- **The balance.** The station stands over an A&D HR-250AZ. The poster used $1,500 for the balance so the "
          "three dosers compare like for like. The HR-250AZ lists at $3,025 (Rice Lake) and sells for about "
          "$2,270-2,400; A&D has replaced it with the FZ-254.",
          "- **Printing time and failed prints.** The PLA is priced from the parts' volumes at 60 % of solid. "
          "Nothing was sliced.",
          "- **Shipping and tax**, except where the source price included tariffs (the P16).", ""]
    (HERE / "BOM.md").write_text("\n".join(L) + "\n")


def main():
    rows, total, qty_f = build()
    with open(HERE / "bom.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    write_md(rows, total, qty_f)
    out = chart(rows, total)
    printed_g = sum(r["grams_each"] * r["qty"] for r in rows if r["grams_each"] != "")
    res = dict(total_usd=total, fasteners_in_cad=qty_f, printed_grams=round(printed_g), lines=len(rows),
               chart=str(out.relative_to(HERE)))
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
