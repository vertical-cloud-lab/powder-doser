# Can the tri-auger station be built? Build and assembly check, 29 Dec 2026 (issue #228)

Ethan asked ([#228](https://github.com/vertical-cloud-lab/powder-doser/issues/228), 29 Dec) for the bill of materials
to be double-checked, every part and quantity verified, and the design checked for whether it can be built: what will
be hard to put together, and what won't go together at all.

**What was checked:** Ethan's Onshape assembly
([*Assemby-Claude edits*](https://cad.onshape.com/documents/1f033c26f75115eeb9473763/w/f0fa8221606a7f39e935b1b3/e/5ed1dab79c1b9c5a9089b3d0))
as it was on 29 Dec ([`../assembly_definition_2026-12-29.json`](../assembly_definition_2026-12-29.json): 1 API call,
plus 24 requests for 12 STL exports; nothing in Onshape was changed). Since 8 Dec only the tilt has changed (the plates
now sit at 3.65°); every part's volume matches 8 Dec. [`build_check.py`](build_check.py) measures each joint and writes
[`build_check.json`](build_check.json). The finished bill of materials is [`BOM_final.md`](BOM_final.md)
([`bom_final.csv`](bom_final.csv)), made by [`bom_final.py`](bom_final.py).

**Short answer: yes, it can be built, after three small CAD fixes before printing (P1–P3).** Three joints won't go
together as drawn. They are the hinge pins, the screws that hold the brackets to the plates, and the leg-screw holes.
Each is a small change to one part. Beyond those, some steps have to happen in a set order, and one step needs the
actuators powered (P4). The rest is listed so nobody is surprised at the bench.

![P1-P4: the hinge pin, a bracket screw and a leg screw in section, and the clevis pin's room against tilt](build_check.png)

*[`build_check_fig.py`](build_check_fig.py): sections through Ethan's 29 Dec parts, with the screws drawn in as they would sit.*

## Won't go together as drawn: fix before printing

| # | Where | What the CAD shows | Fix |
|---|---|---|---|
| **P1** | **Hinge pins** (6) | Nothing holds them in, and the M5 × 25 is too long. Ethan's towers are 6 mm thick (Ø5.3 bore). Each knuckle is 12.45 mm long (Ø5.7), with 0.3 mm to its tower. The hinge axis runs through the auger's outlet tube, whose wall is 12.5 mm from the module's centre line. Seated on the tower, an **M5 × 25 would run 2.65 mm into the auger tube**. There is **3.65 mm** between a knuckle and the tube, so no nut fits (an M5 nut is 4 mm, a nyloc 5 mm). The renders' screw sits 6.35 mm off the tower, so it hid this. | Use **M5 × 18**: it ends 0.7 mm inside the knuckle and 4.35 mm clear of the auger. Hold it in the tower: print the 6 tower holes at Ø4.2 and tap M5 (6 mm of thread), or use an M5 heat-set insert. Add threadlocker. The knuckle turns on the screw's shank. |
| **P2** | **Tap-bracket (3) and rear-bracket (2) screws** | They aren't in the CAD, and neither part has anywhere for a nut. Each screw goes through an 8 mm bracket foot and the 6 mm plate floor, both plain Ø3.4. **At 0° the floor is 2.0 mm above the shelf at all five holes.** A nut plus 1 mm of screw needs 3.4 mm. At Ethan's 3.65° there is 4.5–9.7 mm, so this only bites near 0°, where idle modules park (open item 9). | Add five M3 nut pockets (5.7 across flats, 2.6 deep) under the plate floor and use **M3 × 14**, which ends flush with the underside. Alternatives: M3 heat-set inserts in the floor with M3 × 12, or M3 countersunk screws from below with the nuts on the feet. If today's doser has a way to do this with the same plate, copy it. |
| **P3** | **Leg-screw holes in the base** (12) | Open item 1, unchanged since 8 Dec. Each hole has a 0.5 mm deep Ø9.4 counterbore over a Ø4.5 hole, not a countersink. An ISO 10642 M4 flat head sits on the hole's edge and **stands 1.74 mm proud**. The plate floor passes 2.0 mm over the shelf at 0°, which leaves 0.26 mm, and the head would crush the edge. | Cut a 90° countersink to Ø9.4. The heads then sit 0.2 mm under the surface, 2.2 mm below the plate. |

## Goes together, but plan for it

| # | Where | What to expect | What to do |
|---|---|---|---|
| **P4** | **Clevis pin** (the actuator's rod end) | **It only goes in with the plate tilted 10° or more.** At 0–5° the block's lugs sit down in the leg's arm window: 5.5 mm of room on the head side, 4.0 mm on the nut side, for a 20 mm screw. From 10° up both sides are clear. The rod is 22.5 mm out at 10° and 31.9 mm at 15°. The P16 holds against 75 N unpowered, so it can't be set by hand. | Wire each actuator to its LAC and 12 V first, then run it out about 30 mm. Lift the plate to about 15°, put the rod end between the lugs, and fit the M4 × 20 and nyloc. The same applies when a module comes off: once the pin is out, the plate swings free. |
| **P5** | **Leg screws** | The 12 M4 screws go in from the top of the shelf, under the plate floors. The base also has to be held up while the legs go on. | Fit the legs before pinning the rod ends. Swing each plate to 90°: until its pin is in it swings freely, and at 90° the area above the screws is clear. Stand the base on a box or stand at working height, push each nut up into its trap from below, and drive the screw from above. |
| **P6** | **Tap bracket's solenoid wall** (#203) | The solenoid hangs by its two ears from a **1.2 mm thick wall**, 28 × 24 mm, through Ø3.2 holes. Every tap loads that wall, and the M3 heads clamp 1.2 mm of PLA. #203's bracket is a first iteration that hasn't been printed. It may flex and soak up the tap, or crack at the holes. | Print one tap bracket and run a few thousand taps on it before printing three, with M3 washers under the heads. If it flexes, thicken the wall to 2.5–3 mm. Also check that the solenoid's ear slots take M3. |
| **P7** | **Auger end play** | The auger can slide **4.75 mm toward the cap** before it meets the plate, and **1.0 mm toward the outlet** before it meets the tap bracket. The 44T gear keeps at least 5 mm of its 10 mm face on the pinion over that range. At 90° the auger rests on the tap bracket; near 0°, taps can walk it back. | Fine for a first article. Add a printed spacer if the mesh rattles. |
| **P8** | **Stepper screws** | They aren't in the CAD. The wall is 6 mm thick, its holes are Ø3.4, and the motor's M2.5 threads are at least 4.0 mm deep, so **M2.5 × 10 with washers** fits. Once the auger's 44T gear is in, two of the four heads have only 4.9 mm in front of them, which is too little for a hex key. | Mount the stepper and the clevis block before the auger. The auger also covers the block's screws. Swapping a stepper means taking its auger out first. |
| **P9** | **Leg tubes** | Each 20 × 20 × 1.5 tube needs ten Ø5.2 cross holes at 10 mm pitch (the height settings) and one Ø4.5 hole for the foot. That is 33 holes in all, each through both walls and in line with the sleeve's Ø5.3 hole. US stock is mostly 3/4 in (19.05 mm), which would be 1.55 mm loose in the 20.6 mm sleeve. | Buy metric tube, or change the sleeve and foot bores. Drill the tubes on a drill press, ideally with a printed jig (a sleeve with Ø5.2 guide holes at 10 mm pitch). |
| **P10** | **12 V budget** | RobotShop gives the P16's stall current as **1 A at 12 V**. Three stalled P16s (3 A), three held steppers (about 1.8 A from the supply) and three solenoids (0.9 A) come to about 5.8 A, more than the 60 W supply's 5 A. With one actuator moving at a time, the worst case is about 3.8 A. | Keep the 60 W supply and have the firmware move one actuator at a time, or fit a 12 V, 120 W supply. Add the inline fuse and the power switch (both in the BOM now). |
| **P11** | **Printing** | The base (320.5 × 280.2 mm) and the leg heads (282 × 226 mm) only fit the H2D. The station is about 2.25 kg of PLA at #229's 60 % of solid, and 1.65 kg of that is the three leg heads. Printed holes come out about 0.2 mm small. | Print the leg heads at 15–20 % infill with 4 walls. Before assembly, drill the holes out: Ø4.2 for the clevis pin, Ø3.4 for M3, Ø4.5 for the leg screws, and Ø5.3 at the hinges unless they are tapped. |

## Not designed yet, but needed to run it

- **Cables.** The steppers and solenoids ride the tilting plates. The solenoid's leads are 270 mm and the stepper's
  500 mm, so neither reaches a box on the bench. The BOM now has extension leads; leave slack at each hinge for
  0–90° of tilt.
- **An electronics box** for the Pico W, 3 Tics, 3 LACs, 3 DRV8871s and the 5 V regulator.
- **Power switch and fuse** (in the BOM now). No e-stop is designed. The P16s hold their position when the power goes off.
- **The beaker's column** on the balance pan (D6).
- **The RS-232 cable** to the balance. The HR-250AZ has a female D-sub 9 and takes a straight-through cable.

## Checked and fine

- **Hinge screws go in from outside.** Each tower's hinge axis is clear outward. No neighbouring tower or module
  is in the way, so a straight hex key reaches every screw at any tilt.
- **U-bracket.** The pocket is now 12.5 mm for the 11.5 mm bracket: open item 2 is fixed (since 8 Dec). The M3 × 12
  button head ends 3.8 mm below the tab, with nothing under it, and the trap is 5.7 mm across flats for a 5.5 mm nut.
- **Clevis block.** The pad is 27 mm: open item 3 is fixed (since 8 Dec). The lugs (4 + 6.5 + 4 mm) take the
  M4 × 20, which ends 0.5 mm past its DIN 985 nyloc.
- **Height pin.** At any tilt there is 50–62 mm of room beyond its head, and the bolt needs 40. So the legs' height can be changed
  with the actuator in place.
- **Pinion.** It has a D bore (5.19 × 4.70 mm) for the motor's D shaft and no set-screw hole. #229's "3 set screws"
  aren't needed.
- **Rear pin.** The #8-32 × 5/8 in screw and lock nut ship with each P16, with two U-brackets (one is spare). The screw ends
  4.4 mm past the 11.5 mm bracket. That holds, but use 3/4 in if the nut turns out to be a full-height nylon-insert nut.

## Assembly order (per module)

1. **CAD, before printing:** P1–P3.
2. **After printing:** drill or ream the holes (P11). Tap the towers if P1 goes that way. Drill the tubes (P9).
3. **Plate**, auger last:
   1. Clevis block: 2 × M3 × 10, nuts in its pockets.
   2. Stepper: 4 × M2.5 × 10 with washers. Then press the pinion onto its D shaft.
   3. Solenoid onto the tap bracket: 2 × M3 × 6, washers and nuts.
   4. Tap bracket and rear bracket onto the plate: 5 × M3 × 14, nuts in the new pockets.
4. **Plate onto the base:** knuckles between the towers, then 2 × M5 × 18 from outside, with threadlocker.
5. **Leg:**
   1. Tube into the sleeve. Height pin (M5 × 40 and wing nut) at the 340 mm setting from #204's balance study.
   2. Foot: M4 × 35 and nyloc.
   3. U-bracket into the tab's pocket, with the M3 × 12 button head from inside the U and the nut in the trap. This goes
      before the P16, because its lug sits over the head.
   4. The P16's rear lug: #8-32 screw and lock nut.
6. **Legs onto the base** (P5): base on a stand, plates at 90°, then 4 × M4 × 25 countersunk per leg.
7. **Rod ends** (P4): actuator powered and run out about 30 mm, plate at about 15°, then the M4 × 20 and nyloc.
8. **Augers and caps** into the brackets. Wiring last, with slack at each hinge.

In a glovebox, steps 6–8 happen inside, through the gloves, with the station carried in as #229's three pieces: the base with its modules, the leg units
with their actuators, and the augers.

## Limits

- **No print or physical fit was tried.** The findings come from Ethan's CAD and the vendors' drawings and pages.
- **The hardware not in Ethan's CAD was added from its holes:** the hinge, bracket and stepper screws. The renders'
  hinge screws are an estimate (open item 6), placed for the 13 Nov base's wider towers.
- **One module's parts were measured.** All three modules use the same parts, placed by Onshape's circular pattern.
- **Clearances over the whole motion** were last swept on #204 (30 Nov to 8 Dec), and the parts haven't changed since.
- **Not found on the vendors' pages:** the P16's lead length and connector, its hole sizes, and the solenoid's
  ear-slot size. Check these on the parts when they arrive.
