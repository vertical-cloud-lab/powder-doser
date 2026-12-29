"""The tri-auger station's bill of materials after the 29 Dec build check (issue #228): BOM_final.md and bom_final.csv.

Starts from #229's BOM (../BOM.md, 4 Dec) and applies what build_check.py found on Ethan's 29 Dec assembly and what
the vendors' pages say (Dec 2026). Every change from #229 is marked in the "Change" column. Quantities are for one
station: three modules, the base and three legs, without the balance.

    python bom_final.py
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILL, RHO, PLA = 0.60, 1.24, 20.0          # #229's assumption: 60 % of solid, PLA g/cm3, $/kg

# solid volumes (cm3) of Ethan's parts as exported on 29 Dec (same as 8 Dec)
VOL = dict(base=232.29, leg=741.14, foot=28.84, plate=59.68, clevis=4.21, tap=26.93, bracket=10.77, auger=53.19,
           cap=4.33, pinion=3.16)


def printed(key, item, spec, qty, status, change="", notes=""):
    g = VOL[key] * FILL * RHO
    return dict(section="Printed parts (PLA)", item=item, spec=f"{spec} ({g:.0f} g each)", qty=qty, status=status,
                each=round(g / 1000 * PLA, 2), source=f"{VOL[key]} cm3 solid (Onshape, 29 Dec) x 60 % x 1.24 g/cm3, $20/kg",
                change=change, notes=notes, grams=g * qty)


ROWS = [
    printed("base", "Tri-star base", "one print, 6 hinge towers, 3 lobes", 1, "New print",
            "fix before printing: countersink the 12 leg holes; tap or insert the 6 hinge holes (P1, P3)",
            "320.5 x 280.2 x 52.3 mm: H2D only (single-nozzle bed 325 x 320)"),
    printed("leg", "Leg head", "arm, web, sleeve and the actuator's tab", 3, "New print", "",
            "282 x 226 x 64 mm, prints flat with no supports; 74 % of the station's plastic. 15-20 % infill with 4 walls roughly halves it"),
    printed("foot", "Foot", "60 x 60 pad with a 20.4 mm socket", 3, "New print"),
    printed("plate", "Mounting plate", "today's plate without its gears", 3, "Modified print",
            "add 5 M3 nut pockets under the floor (P2)", "7 x d3.4 holes: tap bracket 3, rear bracket 2, clevis block 2"),
    printed("clevis", "Clevis block", "27 mm pad, two 4 mm lugs 6.5 apart", 3, "New print",
            "pad 27 mm since 8 Dec (4.21 cm3, was 3.85)"),
    printed("tap", "Tap bracket (#203)", "carries the auger's outlet end and the solenoid", 3, "New print", "",
            "the solenoid screws to a 1.2 mm wall: print one and test it first (P6)"),
    printed("bracket", "Rear bracket", "today's rear Flexible Bracket", 3, "Reused design"),
    printed("auger", "Auger", "tube, flights and 44T gear", 3, "Reused design", "", "plus spares if each powder gets its own"),
    printed("cap", "Auger cap", "closes the fill end", 3, "Reused design"),
    printed("pinion", "Drive pinion, 20T", "D bore for the 5 mm D shaft", 3, "Reused design",
            "no set screw: the CAD has a D bore and no set-screw hole", "glue it if it walks along the shaft"),
]
B = lambda **k: dict(dict(spec="", status="Bought", change="", notes="", source=""), **k)
ROWS += [
    B(section="Bought: mechanical", item="Linear actuator", spec="Actuonix P16-200-22-12-P (200 mm, 22:1, 12 V, pot)", qty=3,
      each=111.77, source="RobotShop, 1 Dec 2026 (tariffs included); $113.21 there on 23 Dec; $90.00 direct from Actuonix",
      notes="ships with 2 U-brackets and the #8-32 rear-pin screw and nut; 1 A stall at 12 V; holds to 75 N unpowered"),
    B(section="Bought: mechanical", item="Square tube", spec="aluminium 20 x 20 x 1.5 mm, 1 m (cut 3 x 280 mm)", qty=1, each=15.00,
      source="estimate", change="quantity as one 1 m length",
      notes="metric size: 3/4 in tube (19.05 mm) would be 1.55 mm loose in the 20.6 mm sleeve. Each tube needs 10 x d5.2 + 1 x d4.5 cross holes (P9)"),
    B(section="Bought: mechanical", item="Rubber pads", spec="under the feet, about 50 x 50 mm", qty=3, each=1.00, source="estimate",
      change="new line", notes="the leg-unit notes call for them; they also keep the taps off the bench"),
    B(section="Bought: drive and tap", item="Stepper motor", spec="NEMA 11, StepperOnline 11HS18-0674S", qty=3, each=14.00,
      status="Reused design", source="earlier BOM: StepperOnline, $13-15", notes="M2.5 x 4 mm deep holes; 500 mm leads"),
    B(section="Bought: drive and tap", item="Solenoid", spec="Adafruit 412 (12 V, 40 ohm, 0.3 A)", qty=3, each=7.50,
      status="Reused design", source="earlier BOM", notes="270 mm leads; check its ear slots take M3 (the bracket has d3.2)"),
    B(section="Electronics", item="Actuator control board", spec="Actuonix LAC", qty=3, each=30.00,
      source="Actuonix, Dec 2026 ($37.20 at RobotShop)", change="price: $30, not $50",
      notes="or each pot on a Pico ADC pin with a DRV8871 (D2)"),
    B(section="Electronics", item="Stepper controller", spec="Pololu Tic T500 (#3135)", qty=3, each=32.95, status="Reused design",
      source="Pololu, Dec 2026", notes="all three on one I2C bus, one address each"),
    B(section="Electronics", item="Shunt regulator", spec="Pololu #3776", qty=0, each=11.49, status="Removed",
      source="Pololu, Dec 2026", change="removed (was 3 x $14.95)",
      notes="it clamps at 33 V, so on a 12 V supply it does nothing useful"),
    B(section="Electronics", item="Solenoid driver", spec="Adafruit DRV8871 (#3190)", qty=3, each=7.50, status="Reused design",
      source="earlier BOM"),
    B(section="Electronics", item="Microcontroller", spec="Raspberry Pi Pico W", qty=1, each=6.00, status="Reused design",
      source="earlier BOM", notes="about 10 GPIO: I2C to the Tics, 3 RC lines to the LACs, 3 to the DRV8871s, a UART"),
    B(section="Electronics", item="Balance link", spec="Waveshare Pico-2CH-RS232", qty=1, each=8.95, status="Reused design",
      source="earlier BOM"),
    B(section="Electronics", item="RS-232 cable", spec="DB9 straight-through, male to female, about 2 m", qty=1, each=8.00,
      source="estimate", change="new line",
      notes="the HR-250AZ has a female D-sub 9 and wants straight-through (A&D's own: AX-KO2466-200). Check the Waveshare board's connector gender"),
    B(section="Electronics", item="12 V supply", spec="Mean Well GST60A12-P1J (60 W, 5 A), cord and pigtail", qty=1, each=26.10,
      status="Reused design", source="earlier BOM: $18.60 + $5 + $2.50",
      notes="enough only if the firmware moves one actuator at a time (P10); otherwise a 12 V, 120 W supply"),
    B(section="Electronics", item="5 V regulator", spec="Pololu D24V22F5 (#2858)", qty=1, each=18.95, status="Reused design",
      source="earlier BOM"),
    B(section="Electronics", item="Fuse", spec="inline holder and a 5 A fuse on the 12 V line", qty=1, each=5.00, source="estimate",
      change="new line"),
    B(section="Electronics", item="Power switch", spec="inline, for the 5.5 x 2.1 mm barrel", qty=1, each=5.00, source="estimate",
      change="new line", notes="no e-stop is designed yet"),
    B(section="Electronics", item="Board, wires, capacitors", spec="perfboard or breadboard, hook-up wire, bulk capacitors", qty=1,
      each=10.00, status="Reused design", source="earlier BOM: about $10"),
    B(section="Electronics", item="Extension leads and connectors", spec="3 x 4-wire (steppers), 3 x 2-wire (solenoids), 3 x 5-wire (actuators), about 1 m each; connectors, heat-shrink, ties, stick-on mounts",
      qty=1, each=25.00, source="estimate", change="new line",
      notes="the solenoid's 270 mm and the stepper's 500 mm leads won't reach a box on the bench; leave slack for 0-90 deg of tilt"),
    B(section="Electronics", item="Electronics box", spec="printed or bought, for the Pico, 3 Tics, 3 LACs, 3 DRV8871s", qty=1, each=0.00,
      status="Not designed", source="", change="new line", notes="not designed; about 150 g of PLA if printed"),
]
F = lambda item, use, qty, change="", notes="": dict(section="Fasteners", item=item, spec=use, qty=qty, each=None, status="Bought",
                                                     source="in the fastener estimate", change=change, notes=notes)
FASTENERS = [
    F("M5 x 18 socket head (ISO 4762)", "hinge pins, 2 per module", 6, "was M5 x 25 (P1)",
      "seated on Ethan's 6 mm towers, an M5 x 25 would run 2.65 mm into the auger tube; x 18 ends 0.7 mm inside the knuckle. Held by a tapped tower or an insert (P1)"),
    F("M4 x 25 countersunk (ISO 10642)", "leg heads to the base, 4 per leg", 12, "", "needs the countersink (P3)"),
    F("M4 hex nut (ISO 4032)", "in the leg heads' traps", 12),
    F("M5 x 40 hex bolt", "height pin", 3),
    F("M5 wing nut", "height pin", 3),
    F("M4 x 35 socket head", "foot to tube", 3),
    F("M4 nyloc (DIN 985)", "foot screw", 3),
    F("M3 x 12 button head (ISO 7380)", "U-bracket to the leg's tab, from inside the U", 3),
    F("M3 hex nut", "in the tab's trap", 3),
    F("#8-32 x 5/8 in pan head", "the actuator's rear pin; ships with the P16", 3, "",
      "only 4.4 mm past the bracket: a 3/4 in screw if the nut is a full-height nylon-insert nut"),
    F("#8-32 nylon-insert lock nut", "rear pin; ships with the P16", 3),
    F("M4 x 20 socket head", "clevis pin (the actuator's rod end)", 3, "", "goes in only with the plate at 10 deg or more (P4)"),
    F("M4 nyloc (DIN 985)", "clevis pin", 3, "", "the screw ends 0.5 mm past it: enough, no washer"),
    F("M3 x 10 socket head", "clevis block to the plate", 6, "", "before the auger: it covers the heads"),
    F("M3 hex nut", "in the clevis block's pockets", 6),
    F("M3 x 14 socket head", "tap bracket (3) and rear bracket (2) to the plate", 15, "new line (not in the CAD)",
      "8 mm bracket foot + 6 mm floor; nuts in new pockets under the floor (P2)"),
    F("M3 hex nut", "for the bracket screws", 15, "new line"),
    F("M2.5 x 10 socket head", "stepper to the plate's 6 mm wall, 4 per stepper", 12, "new line (was listed as missing)",
      "4 mm into the motor's threads with a washer; before the auger: it blocks two of them (P8)"),
    F("M2.5 washer", "stepper screws: the wall's holes are d3.4", 12, "new line"),
    F("M3 x 6 socket head", "solenoid's ears to the tap bracket, 2 per solenoid", 6),
    F("M3 hex nut", "solenoid's ears", 6),
    F("M3 washer", "under the solenoid screws' heads, on the 1.2 mm wall", 6, "new line"),
]
ROWS += FASTENERS
N_FAST = sum(f["qty"] for f in FASTENERS)
N_SHIP = 6
ROWS += [
    dict(section="Fasteners", item="Screws, nuts and washers (all of the above)", spec=f"{N_FAST} pieces, {N_FAST - N_SHIP} to buy (6 ship with the P16s)",
         qty=1, each=22.00, status="Bought", source="estimate: an M2.5-M5 assortment covers most of it",
         change=f"was 84 pieces, $15", notes=""),
    dict(section="Fasteners", item="Threadlocker", spec="plastic-safe (e.g. Vibra-TITE VC-3)", qty=1, each=8.00, status="Bought",
         source="estimate", change="new line", notes="nuts shook loose in Philip's glovebox in July; the plain nuts in traps can't be nylocs"),
]


def main():
    pla_g = sum(r.get("grams", 0) for r in ROWS)
    for r in ROWS:
        r["total"] = None if r["each"] is None else round(r["each"] * r["qty"], 2)
    total = round(sum(r["total"] or 0 for r in ROWS), 2)
    with open(HERE / "bom_final.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["section", "item", "spec", "qty", "status", "each_usd", "total_usd", "source", "change_from_pr229", "notes"])
        for r in ROWS:
            w.writerow([r["section"], r["item"], r["spec"], r["qty"], r["status"], "" if r["each"] is None else f"{r['each']:.2f}",
                        "" if r["total"] is None else f"{r['total']:.2f}", r["source"], r["change"], r["notes"]])
    out = ["# Bill of materials: one tri-auger station, after the 29 Dec build check", "",
           f"Generated by [`bom_final.py`](bom_final.py). It starts from #229's [`BOM.md`](../BOM.md) (4 Dec, $861.07) and applies "
           f"what [`build_check.py`](build_check.py) found on Ethan's 29 Dec assembly, plus prices re-checked on the vendors' pages in "
           f"Dec 2026. The **Change** column marks every difference from #229. The problems tagged P1-P11 are explained in "
           f"[`BUILD_CHECK.md`](BUILD_CHECK.md). The CSV is [`bom_final.csv`](bom_final.csv).", "",
           f"**Total: ${total:,.2f}** for one station, without the balance. **Printed plastic:** about {pla_g / 1000:.2f} kg of PLA at "
           f"#229's 60 % of solid. **Fasteners:** {N_FAST} pieces, {N_FAST - N_SHIP} to buy.", ""]
    section = None
    for r in ROWS:
        if r["section"] != section:
            section = r["section"]
            out += ["", f"## {section}", "", "| Item | Spec | Qty | Status | Each | Total | Change from #229 | Notes |",
                    "|---|---|---|---|---|---|---|---|"]
        each = "" if r["each"] is None else f"${r['each']:.2f}"
        tot = "" if r["total"] is None else f"${r['total']:.2f}"
        out.append(f"| {r['item']} | {r['spec']} | {r['qty']} | {r['status']} | {each} | {tot} | {r['change']} | {r['notes']} |")
    out += ["", "## Sources", "",
            "- Printed parts: the volumes of Ethan's parts exported from Onshape on 29 Dec, which match 8 Dec; plastic is priced as #229 did.",
            "- P16-200: RobotShop (1 Dec, with tariffs), as #229. Actuonix sells it for $90.00 direct, and its page gives the 75 N backdrive force. RobotShop gives the 1 A stall current.",
            "- LAC: Actuonix, $30.00. Shunt regulator: Pololu #3776 clamps at 33.0 V. Tic T500: Pololu, $32.95.",
            "- HR-250AZ RS-232: A&D's HR-AZ/HR-A manual: female D-sub 9 on the balance, straight-through cable.",
            "- 11HS18-0674S: StepperOnline drawing (in `hardware/vendor-files/`): 4 x M2.5, 4.0 mm deep minimum; 500 mm leads.",
            "- Adafruit 412: the maker's drawing (in `hardware/vendor-files/`): 12 V, 40 ohm, 270 mm leads.",
            "- Lines marked *estimate* weren't priced against a vendor page.", "",
            "## Not counted", "",
            "- The balance (A&D HR-250AZ), print time and failed prints, shipping and tax, and tools: an M5 tap (if the hinge towers are "
            "tapped), a drill press for the tubes, hex keys of 2, 2.5, 3 and 4 mm, 5.5 and 7 mm spanners, and a 12 V source to run the "
            "actuators out during assembly (P4).", ""]
    (HERE / "BOM_final.md").write_text("\n".join(out))
    print(f"total ${total:.2f}; PLA {pla_g:.0f} g; fasteners {N_FAST}")


if __name__ == "__main__":
    main()
