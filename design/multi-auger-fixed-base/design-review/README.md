# Tri-auger design review: the pre-read (issue #228)

**Update, 29 Dec:** Ethan's build and assembly check, and the BOM it leads to, are in [`build-check/`](build-check/): [`BUILD_CHECK.md`](build-check/BUILD_CHECK.md) (what won't go together as drawn, what to plan for, the assembly order) and [`BOM_final.md`](build-check/BOM_final.md) ([`bom_final.csv`](build-check/bom_final.csv)), which supersedes [`BOM.md`](BOM.md).

**Review:** next Tuesday, 8 Dec 2026, about 60 minutes.
**People:** Sterling (PI), Ethan (designer), and maybe Philip (chemistry, University of Utah), who asked on
[#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204) how much room there is under the doser.
There's no prototype yet, so the meeting is worth Philip's time if he tells us whether this would work in his
setting, and why. Hence the [glovebox question](#glovebox-or-bench-open-question) and the
[questions only Philip can answer](#questions-only-philip-can-answer).
**What's being reviewed:** the fixed-base, three-auger doser, called the tri-star or tri-auger. Ethan's Onshape assembly
is [*Mounting plate-linear actuator → Assemby-Claude edits*](https://cad.onshape.com/documents/1f033c26f75115eeb9473763/w/f0fa8221606a7f39e935b1b3/e/5ed1dab79c1b9c5a9089b3d0),
as it was on 4 Dec 2026. Its history is [#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204) and
[`../README.md`](../README.md), and Ethan's poster is [#225](https://github.com/vertical-cloud-lab/powder-doser/issues/225)
([PR #227](https://github.com/vertical-cloud-lab/powder-doser/pull/227)).

## Before the meeting (about 20 minutes)

1. **Watch the narrated video** on YouTube: [Tri-auger powder doser: design review pre-read](https://www.youtube.com/watch?v=9ysUNEglHQ8)
   (7 min, with chapters; the file is [`video/tri_auger_design_review.mp4`](video/tri_auger_design_review.mp4)). It walks
   through the design, the parts, a dose, the fit over the balance, the cost and the open questions below. It was
   made before the glovebox question was added, so it doesn't cover that.
2. **Look at the exploded views:**
   - [`media/exploded_station.png`](media/exploded_station.png): every part, labelled, with how many the station needs;
   - [`media/exploded_status.png`](media/exploded_status.png): the same view, coloured by new, modified, reused or bought;
   - [`media/explode.mp4`](media/explode.mp4): it comes apart and goes back together (21 s).
3. **Skim the bill of materials,** [`BOM.md`](BOM.md) (CSV: [`bom.csv`](bom.csv)). It comes to $861 for one station,
   without the balance.
4. **Read the [decisions](#decisions-for-the-meeting), the [open items](#open-items-from-the-cad-history) and the
   [glovebox question](#glovebox-or-bench-open-question) below.** Philip: the
   [six questions for you](#questions-only-philip-can-answer) are what the meeting most needs from you. The size
   of your glovebox and its antechamber, or a photo with a tape measure in it, would help.
   Add anything you'd like discussed as a comment on #228, so the moderator can fit it into the agenda.

![The station, every part pulled apart](media/exploded_station.png)

## What changed since the poster renders (1 Dec)

Read from Ethan's assembly on 4 Dec (1 API call, plus 28 requests for the 14 STL exports):
- **All three P16-200s are in Onshape now.** On 30 Nov the API couldn't edit Onshape's circular pattern, so only
  module 1 had them. Since then, the nine new instances have been added to *Circular pattern 2*. The assembly
  went from 45 to 63 instances.
- **The plates sit at 19.1°** (36.4° on 1 Dec), with each rod 40.0 mm out.
- **No printed part has changed.** Every printed part's volume matches 1 Dec to 0.01 cm³. Three of the 30 Nov
  check items, re-measured on the 4 Dec parts by [`checks.py`](checks.py), are still open (items 1–3 below).

![The station in Onshape on 4 Dec](media/station_now.png)

## Decisions for the meeting

The gate this review should settle is **whether to print and build a first article.** That means one module
on the base, or all three. For each decision, the meeting answers go, go with conditions, or not yet. D8 can
change D1: if the station is going into a glovebox, the first article should go together the way it would there.

| # | Decision | Options | What the CAD and the BOM say |
|---|---|---|---|
| D1 | What to build first | one module + the base + its leg, or the whole station | #204's next steps asked for one actuator-tilted module first. The test is whether the P16's tilt is as repeatable as the servo's, and whether it holds through tapping |
| D2 | How to drive the actuators | 3 Actuonix LAC boards ($150), or each pot on a Pico ADC pin with a DRV8871 | The second saves about $128 and needs closed-loop firmware. The Pico W has 3 ADC pins, which covers 3 actuators |
| D3 | Stepper drivers | Tic T500 (today's firmware), or TMC2209 | The TMC2209 saves about $84 |
| D4 | Power | today's 60 W, 12 V supply with one actuator moving at a time, or a bigger supply | All three P16s and all three steppers at once could come close to its 5 A |
| D5 | Dosing all three at once | allowed, or one powder at a time | The balance weighs only the total, so each powder's last milligrams must go one at a time. An atomizer cup (12–16 mm bore) can't catch outlets on a 41 mm circle, so it needs a funnel or one powder at a time |
| D6 | Vessel and tare | the 250 mL beaker on a printed column, or a lighter setup | The column (94 g) and the beaker (87 g) leave about 71 g of the HR-250AZ's 252 g for powder |
| D7 | What gets fixed before printing | the items in the next table | Each one is small, but D1's print shouldn't wait on rework |
| D8 | Where it runs | Philip's glovebox, or the bench | Philip said either would do (20 Oct) and asked which suits us. Assembled, the station won't pass a typical Ø390 mm antechamber, so in a glovebox it goes in as pieces and is put together with gloves. See [Glovebox or bench](#glovebox-or-bench-open-question) |

## Open items from the CAD history

Found by the checks on #204. Items 1–3 were re-measured on Ethan's parts as exported on 4 Dec
([`checks.py`](checks.py), [`checks.json`](checks.json)). The rest are as the last check on #204 left them.

| # | Item | What the check found | Suggested fix | From |
|---|---|---|---|---|
| 1 | Leg screw holes in the base | a shallow Ø9.4 counterbore (about 0.2 mm deep) over a Ø4.5 hole, not the 90° countersink of 24 Nov; **still so on 4 Dec**. M4 flat heads would stand about 2.3 mm proud, where the plate floor clears the shelf by only 2 mm at 0° | cut the 90° countersink | [30 Nov](https://github.com/vertical-cloud-lab/powder-doser/issues/204#issuecomment-7292968995), check 2 |
| 2 | U-bracket pocket in the leg | 15.1 mm along the pin (**still so on 4 Dec**), so the 11.5 mm bracket has 1.8 mm of play each way | 12.1 × 8.1 (0.3 mm) | 30 Nov, check 3 |
| 3 | Clevis block pad | 24 mm long (the block is 30 × 24 × 16.7 mm on 4 Dec); the nut pockets come within 0.65 mm of the front end | 26 mm (2.65 mm) | 30 Nov, check 4 |
| 4 | Rear-pin screw | the #8-32 × 5/8 in passes only 4.4 mm beyond the bracket, short of a nylon-insert nut's nylon | a 3/4 in screw, or M4 × 20 with a nyloc (3.5 mm through) | 30 Nov, check 5 |
| 5 | Actuator travel limits | not set in Onshape; setting 0–200 mm over the API failed the solve | set Z 0–200 mm on the cylindrical mate, in the UI | 30 Nov, check 1 |
| 6 | Hinge screws | the drawings don't say how the M5s are held. The renders guess an M5 × 25 into each knuckle, with no nut, because the auger passes within about 1 mm of where a nut would sit | decide, and draw it | 30 Nov, limits |
| 7 | Rod travel at 90° | 185.7 mm of the P16-200's 200 mm, which leaves 14.3 mm spare | fine; keep it in mind if the clevis moves | 1 Dec animation |
| 8 | Room over the balance | the balance with its lid off clears the station by 67.8 mm (rear column to the leg screws' tips). The beaker clears the base by 5.1 mm | check on the real HR-250AZ, with the door you need to open | [`../README.md`](../README.md#poster-renders-take-five-the-station-over-the-hr-250az-with-a-beaker-on-a-column-and-one-module-explained-added-1-dec) |
| 9 | Facing outlets | at 0° the outlets point at each other across a 41 mm circle, so a puff from one can reach another | park idle modules at 0°, and reverse a turn after each dose | [`../README.md`](../README.md#things-every-concept-has-to-handle) |
| 10 | Not in the CAD | the stepper's M2.5 screws, the bracket screws, the pinion set screws, cables over the tilt range, a box for the electronics, a power switch | add them to the model and the BOM | [`BOM.md`](BOM.md#not-in-the-cad-or-the-bom-yet) |

## Glovebox or bench (open question)

*Added on 5 Dec, after the video was made.* Everything above has the station standing on a bench, over the
balance. Philip's group may run it in a glovebox instead, and nobody has decided which.

**What has been said**
- **Philip, 2 Jul ([#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-4869135295)).**
  Weighing solids by hand in a glovebox is slow, because gloving in swings the box's pressure. He wrote that "your
  small footprint device could be set in a glovebox and used to dose air-sensitive solids (like G2) under inert
  atmosphere", and called that an advantage beyond cost.
- **The single-auger doser has been in Philip's glovebox once, on 24 Jul.** Dosing in the box, controlled
  wirelessly by Claude, worked. Philip's notes ([#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-5074182337))
  also say the device slowly pulled itself apart while running, and that "maintenance in the glovebox would be
  challenging". The write-up after the test ([27 Jul](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-5097409563))
  put that down to loose nuts, shaken off by the box's and the motor's vibration. It also showed salt clinging to
  the auger from static in the dry box. Philip had a de-ionizing fan, but it wasn't set up before the run.
- **Philip, 20 Oct ([#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-6298772227)).**
  Asked whether it would be in the glovebox and with what size limits
  ([the questions](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-6297003427)), he
  answered: "We can do it in the glovebox or outside! What would be best for your team?" Nobody has answered that
  on GitHub. On 22 Oct Sterling asked him for a video of the space with a tape measure in view
  ([#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-6349314144)); none has been
  posted.
- **Philip, 10 Nov ([#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204#issuecomment-6756895160)).**
  The design "looks well-suited for dosing into a beaker or Erlenmeyer flask", and he asked how much room there is
  under the doser. He didn't mention the glovebox there, and his comments on #101 and #91 don't touch it.
- **Sterling, in the 4 Dec poster meeting.** He thinks Philip's group would run this in their glovebox, so it has
  to fit there. That is also why the tri-auger exists next to the lab's large carousel doser, which wouldn't fit
  (24:42 and 1:01:56 in the recording; the transcript is going on #227).

**Would it fit?** Philip's glovebox isn't known yet (question 2 below). For an example, MBraun's UNILAB
([datasheet](https://condor.depaul.edu/jmaresh/instruments/Instruments/Glove%20Box/Unilab.pdf)) is 1200 or
1950 mm wide, 780 mm deep and 920 mm high inside, with Ø220 mm glove ports and a main antechamber Ø390 mm across
and 600 mm long. The station, from Ethan's 4 Dec assembly ([`envelope.py`](envelope.py),
[`envelope.json`](envelope.json)):

| | The station | Example glovebox (UNILAB) |
|---|---|---|
| Floor | the feet lie on a Ø666 mm circle, inside a 605 × 524 mm rectangle | 1200 × 780 mm (the narrower model) |
| Height | the legs put the shelf's underside 390 mm up (adjustable from 310 to 400 mm in 10 mm steps). A module at 90° reaches about 674 mm (594–684 mm over the legs' range) | 920 mm |
| Through the antechamber | not in one piece. It goes in as the [pieces below](#pieces): the base with everything fixed to it (widest span 332 mm), three leg units with their actuators (462 mm, or 397 mm with the legs at their shortest) and three augers (253 mm), plus the balance (198 × 294 × 315 mm). Each would pass | Ø390 × 600 mm |

So the station would stand inside a box that size, but it would go in as pieces and be put together inside.

<a id="pieces"></a>**The pieces, and how big each is** (added 8 Dec, at Ethan's request). Measured by
[`pieces.py`](pieces.py) ([`pieces.json`](pieces.json)) on Ethan's assembly and parts as they were on 8 Dec
([`assembly_definition_2026-12-08.json`](assembly_definition_2026-12-08.json)). Since 4 Dec the plates have been
set level (−0.3°), and three parts have changed, all of them in open items 1–3. Re-measured with `checks.py`
([`checks_2026-12-08.json`](checks_2026-12-08.json); the open-items table still shows 4 Dec): the U-bracket pocket
is now 12.5 mm along the pin, which leaves 0.5 mm of play each way; the clevis block's pad is 27 mm long; and the
base's leg-screw holes have a deeper counterbore, but still no countersink.
The *widest span* is the largest distance between any two points on a piece. The *smallest opening* is the
narrowest round bore the piece would pass through, turned the best way, with the length it then needs along the
bore.

![The three pieces, dimensioned, all at one scale](media/glovebox_pieces.png)

| Piece | How many | Box (mm) | Widest span (mm) | Smallest opening |
|---|---|---|---|---|
| **A. The base and everything fixed to it,** plates level: the plates on their hinges, the rear and tap brackets, the solenoids, the steppers and pinions, the clevis blocks | 1 | 326.8 × 298.5 × 72.6 | **331.7**, from the outer corner of one arm to the far stepper, which sits 51 mm higher | Ø294, 319 mm long: on edge, its 327 mm side along the bore, tipped 9° |
| The base alone, for comparison | | 320.5 × 280.2 × 52.3 | **320.5**, between the outer corners of two arms | Ø280, 321 mm long |
| **B. A leg unit with its actuator:** the head, tube, foot, height pin, U-bracket and P16-200, legs at 390 mm | 3 | 64.0 × 239.8 × 392.9 | 462.0, from the top of the head's inner end to the bottom of the foot's outer edge | Ø220, 455 mm long: lengthwise, tipped 26° |
| B with the legs at their shortest, 310 mm | | 64.0 × 239.8 × 312.9 | 396.8 | Ø211, 390 mm long |
| B with the height pin out, and the tube and foot passed in separately | | 64.0 × 238.1 × 284.6 | 366.9 | Ø205, 360 mm long |
| **C. An auger with its cap** | 3 | 46 × 252 × 46 (46 across its gear; the tube and the cap are under 30 mm) | 253.2 | Ø46, 252 mm long |

- **A sets the size.** With the plates level, two of the steppers stand outside the base's box, one by 6 mm and the
  other by 18 mm, so A's widest span is 331.7 mm where the base's own is 320.5 mm. The diagonal of A's box is
  longer (449 mm), but nothing on the piece reaches across it: the tri-star doesn't fill its box's corners.
- **Folding the plates up doesn't help.** At 90° A's widest span drops back to the base's 320.5 mm, but the piece
  stands 177 mm tall and needs a Ø303 opening. Level is the way to carry it. With no actuators to hold them, the
  plates swing on their hinges, so strap them down for the trip.
- **B** is drawn with the actuator where it sits when its plate is level, the rod 5.8 mm out. Once its rod end is
  unpinned from the clevis block, the actuator swings freely on its rear pin, so tie it along the leg.
- **What goes in loose:** the 3 clevis pins and their nuts, and the 12 M4 leg screws and their nuts. Cables, the
  electronics box and the power supply aren't in the CAD yet.
- **Against the example UNILAB antechamber (Ø390 × 600 mm),** every piece passes, and A has the least room: it
  needs Ø294 of the 390. An antechamber's tray sits low in the bore and takes some of that room, so measure
  Philip's with its tray in (question 2).

**What a glovebox would limit**
1. **Assembly in gloves.** The legs have to come off the base to go through the antechamber. So at least the
   12 M4 screws that hold the legs on (their nuts sit in traps underneath) and the three clevis pins are done up
   through the box's gloves, unless its front window comes off.
2. **Reach.** The station takes up most of a 780 mm-deep floor. Whichever way it faces, the far module's auger
   cap is about 0.45 m from the front wall, and at 90° the caps are 0.67 m up. The caps are where powder gets
   loaded, augers get swapped and clogs get cleared.
3. **Static and moisture.** Dry gas makes static worse, as the salt showed in July. Printed parts carry moisture
   in, and water decomposes G2, so dry them before they go in
   ([#117, 17 Jul](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-5001316948)).
4. **Vibration and pressure.** Most joints here are a through-bolt with a nut in a trap (checklist 5). Nuts
   shook loose in the box in July, so use nylocs or threadlocker throughout. The balance would also be weighing
   through the box's pressure swings and vibration.
5. **Power, heat and signals.** Either the 12 V, 60 W supply goes inside, or 12 V comes in through a feedthrough.
   The heat from the supply, the steppers, the actuators and the solenoids stays in the box. The single doser was
   controlled wirelessly in Philip's box in July, so a wireless link can work there.

**On the bench** none of this applies, but air-sensitive solids such as G2 are out, and those were Philip's
example of what the doser could do that commercial systems can't. Whether the block-copolymer experiment he
described on 20 Oct needs the glovebox is his call (question 1).

**For the review:** glovebox or bench, for the first experiments in Philip's lab? If the glovebox: does the
station fit in his box and through its antechamber, which of the five limits above matter, and should the first
article (D1) be built to go in as pieces? That is D8.

## Questions only Philip can answer

The agenda gives these 12 minutes. If Philip can't come, post them to him beforehand on #117, where he asked which
setting works best for us, and leave D8 at "not yet".

1. **Glovebox or bench?** Which would you use for the first experiment you'd run with it, and why? Does the
   block-copolymer chemistry need an inert atmosphere, or is the glovebox for later work with solids like G2?
2. **Your glovebox.** The make and model; its inside width, depth and height; the antechamber's bore and length;
   the height and spacing of the glove ports; and whether the front window comes off. How much floor could the
   doser have, for how long, and next to what? What can't go in: printed PLA or PETG, the actuators' grease, a 60 W
   supply, a Wi-Fi board? Which feedthroughs (power, USB) does it have?
3. **The vessel.** Which vessels, what sizes, and do they need stirring or heating while powder goes in? How high is
   the vessel's mouth? That sets the legs' height, which you asked about on #204. Can the vessel sit on the balance
   during a run, or would you dose by calibration, or onto the balance and then transfer?
4. **The run.** Which powders first; how much per addition (you said 0.25–5 g on 20 Oct) and how often; how long
   a run lasts, and whether it would run overnight with nobody there; how accurate each addition has to be; and
   what a late or short dose does to the polymer.
5. **Who looks after it.** Who loads the augers, swaps them, clears clogs and cleans between powders? How often can
   someone check on it, and how much upkeep is acceptable?
6. **Deal-breakers.** What would make you say it won't work in your lab? For example, its footprint,
   cross-contamination between powders, vibration that disturbs other people's balances, or the cleaning time.

## How the meeting runs

From the research below, cut down for three or four people:

| Min | Item | Lead |
|---|---|---|
| 0–5 | What we're deciding today (the gate and D1–D8), and the ground rules: find problems now, fix them after | Moderator |
| 5–13 | Silent reading: this page, the BOM, the open items and the glovebox question. Check that everyone has seen the video | Everyone |
| 13–18 | Ethan: what changed since the pre-read, and the three things Ethan is least sure of | Ethan |
| 18–30 | Philip's setting: glovebox or bench, and the [six questions](#questions-only-philip-can-answer). The scribe logs each answer as a requirement, for the checklist and D8 | Philip, moderator |
| 30–40 | The checklist below, with a time limit per section, starting with whatever Philip's answers touched. Log each point as a defect, a question or an idea, with its severity | Moderator, scribe |
| 40–48 | Pre-mortem: "It's June and the tri-auger failed. Why?" Two minutes of silent writing, then each person reads theirs out in turn | Moderator |
| 48–55 | Decisions D1–D8: go, go with conditions, or not yet, written down with the reason | Sterling |
| 55–60 | Actions, each with an owner, a date, and what will show it's done; the date of the follow-up | Scribe |

If Philip can't come, the 18–30 slot goes to the glovebox question with what's known, and his answers come later
on #117.

**Roles.** The *moderator* keeps time and keeps the meeting on finding problems, not fixing them. With three
people, Sterling moderates and decides. Ethan, as the *author*, owns the whole design, including what an AI agent
produced. The *scribe* logs issues, decisions and actions on #228; an AI summary of a recording is only a draft. A
*red-teamer* challenges the assumptions; Philip is a natural one for how powders behave, and the only one who can
say how the station would fit into his lab.

## Checklist

1. **Requirements.** Does every feature trace to a requirement (dose range, accuracy, throughput, which powders,
   which vessels, the balance, and where it runs: bench or glovebox), and does every requirement have a feature?
2. **Actuator margins.** Force and stroke needed against the P16-200-22's rating, over 0–90°, with full augers.
3. **Clearance over the whole motion.** Was it checked with all three modules at their worst case, including the
   solenoids, the cables and the balance's doors? In a glovebox, add its walls, its ceiling and how far the gloves
   reach.
4. **Printed fits.** Which holes are press, sliding or clearance fits? Were test pieces printed on our printer
   and filament? Printed holes come out slightly undersized.
5. **Threads in plastic.** Every joint here uses a through-bolt and a nut in a trap. Is there enough wall round
   each trap?
6. **Print orientation and creep.** Do the hinge, the clevis and the leg's tab load the layers in shear rather than
   peeling them apart? What happens under a steady load and warmth?
7. **Vibration into the balance.** The station stands on the table, not the balance. How long must a reading
   settle after taps?
8. **Power budget.** Worst-case current with everything running, against the supply, the fusing and the
   solenoid's flyback protection.
9. **Cables.** Do they survive the full tilt (bend radius, strain relief, snag points), and are connectors keyed and
   labelled?
10. **Safety.** Pinch points at the hinges and the clevises, and what each module does on power loss or an e-stop.
    The P16 holds its position when unpowered.
11. **Powder.** Where can it escape, cross between modules, or lodge in layer lines? Do the materials tolerate the
    powders, solvents and static?
12. **Maintenance.** How long does swapping and cleaning an auger take, with which tools, and does it need
    recalibrating?
13. **First-article tests.** What are the pass and fail thresholds (accuracy and precision per powder, time per
    dose, tilt repeatability), and what result would change the design?
14. **BOM.** Is each line confirmed on the vendor's page (part number, price, lead time)? Which items are single
    source?
15. **One version.** Do the renders, the CAD and the BOM all point to the same assembly? Everything here is from
    4 Dec.

## In the age of AI: what this review does differently

An AI agent (Claude, through `@claude` on GitHub) did much of the concept work, clearance checks, Onshape parts,
renders, BOM and cost. Ethan steered and refined it in Onshape. So:

- **Every number has a source.** The provenance table below says where each part of the design came from, and
  what checked it. The NIST AI risk profile asks for information that "acknowledges uncertainties" and is
  transparent about how it was vetted ([NIST AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), §2.8).
- **Redo the key numbers by hand:** the actuator margin, the power budget and the tare. Generative AI can produce
  "confidently stated but erroneous" content (same source, §2.2).
- **Check the geometry with calipers and datasheets, not renders.** GPT-4 struggled with spatial reasoning
  and couldn't reliably check its own designs ([Makatura et al. 2023](https://arxiv.org/abs/2307.14377)).
  Multimodal models also misread CAD images and drawings ([DesignQA 2024](https://arxiv.org/abs/2404.07917)).
  These studies used 2023–24 models, but they point at the failure modes to check.
- **Compare each revision with the last one reviewed.** AI edits can quietly break earlier parts (Makatura et al.).
  That is why this page compares Onshape on 4 Dec with 1 Dec. It also caught a real slip: the 30 Nov renders
  had the rear brackets and the tap brackets swapped ([`../README.md`](../README.md)).
- **Guard against trusting the AI too much.** People who used an AI assistant wrote less secure code and were
  more sure it was secure ([Perry et al., CCS 2023](https://arxiv.org/abs/2211.03622)). Ask each reviewer what
  they checked themselves.
- **People are accountable for it.** AI review supplements human review; it doesn't replace it
  ([GitHub Docs](https://docs.github.com/en/copilot/responsible-use/code-review); NIST GOVERN 3.2). A suggestion:
  Ethan signs off on the design, and Sterling on the decisions.
- **Have the author explain it back.** Reviews turn out to be as much about sharing understanding as about
  finding defects ([Bacchelli and Bird, ICSE 2013](https://www.microsoft.com/en-us/research/?p=164195)). That
  matters more when an agent wrote much of the analysis.
- **An AI pre-review gives leads, not findings.** Run any AI review in a fresh session, not the one that made the
  design.
- **The video supplements the written pre-read; it doesn't replace it.** A video is hard to skim or annotate, so the
  meeting keeps the silent reading.

### Where the design came from

| Piece | Made by | Checked by |
|---|---|---|
| Concepts A1, A2, B1, B2 and the spacing sweeps | Claude, on PR #170's STEP files | python-fcl mesh clearance at 0–90° ([`../concepts.py`](../concepts.py)) |
| The assembly: base, plate trim, leg heads, feet, the pattern | Ethan, in Onshape | Onshape's mates; the renders read it back |
| Tap bracket | #203's bracket, linked into the assembly | fitted to PR #170's frame by ICP (0.57 mm median) |
| Clevis block, leg unit L4, U-bracket | Claude drafted them through the Onshape REST API. The clevis block, leg head, tube and foot in the assembly are Ethan's parts, in Ethan's own document | read back from Onshape against the scripts |
| P16-200 geometry | Actuonix's own STEP | regrouped into a housing and a rod; 247.4 mm hole to hole, closed, as the STEP has it |
| Adafruit 412 solenoid | Claude, from Adafruit's drawing | against the drawing |
| HR-250AZ balance | Claude, from A&D's drawing | not measured on the real balance |
| Actuator load and margins | Claude's mass model (printed parts at 60 % of solid) | not measured; redo by hand (checklist 2) |
| Prices | the repo's earlier BOM; RobotShop and DigiKey on 1 Dec | not re-checked on 4 Dec |
| Fastener counts | this folder's model of the hardware: 84 pieces | the screws not in either model are listed in the BOM |

### Sources

- NASA, [NPR 7123.1D](https://explorers.larc.nasa.gov/APSMEX25/SMEX/pdf_files/NASA02_NPR_7123_1D.pdf), Appendix G:
  each review's entrance and success criteria, independent reviewers, and closing actions before the next review.
- Amazon's [2017 shareholder letter](https://www.aboutamazon.com/news/company-news/2017-letter-to-shareholders):
  the six-page memo, read silently at the start of the meeting.
- M. Ubl, [Design Docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/): context, goals and
  non-goals, the design, alternatives, cross-cutting concerns.
- [Fagan inspection](https://en.wikipedia.org/wiki/Fagan_inspection): moderator, reader, recorder; fixes come
  after the meeting, and are checked afterwards.
- G. Klein, [Performing a project premortem](https://hbr.org/2007/09/performing-a-project-premortem) (HBR, 2007), and
  [the method step by step](https://www.psychologytoday.com/ie/blog/seeing-what-others-dont/202101/the-pre-mortem-method) (2021).
- UK MOD, [Red Teaming Handbook](https://www.gov.uk/government/publications/a-guide-to-red-teaming): the assumptions check.
- M. Nygard, [Documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions):
  short decision records.
- Google, [The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html): approve
  what makes the design better, even if it isn't perfect.
- Stratasys, [FDM design guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf):
  holes, inserts and clearances in printed parts.
- The AI sources are linked in the section above.
- MBraun, [UNILAB datasheet](https://condor.depaul.edu/jmaresh/instruments/Instruments/Glove%20Box/Unilab.pdf)
  (a copy hosted by DePaul University): one lab glovebox's inside size, glove ports and antechamber, as an example
  for the glovebox question. That section (added 5 Dec) also draws on Philip's comments on #117 and #204 and on the
  4 Dec poster meeting.

The research for this page was done by a Claude subagent for #228, which read the pages linked here. Two pages it
wanted wouldn't open: GitLab's handbook page on async work, and ASQ's page on FMEA.

## Files

| File | What it is |
|---|---|
| [`review_media.py`](review_media.py) | The exploded views, the explode animation and `model.json`, from Ethan's assembly of 4 Dec |
| [`checks.py`](checks.py), [`checks.json`](checks.json) | Re-measures open items 1–3 (leg-screw holes, U-bracket pocket, clevis block) on the 4 Dec STL exports |
| [`envelope.py`](envelope.py), [`envelope.json`](envelope.json) | The station's size for the glovebox question: the floor it covers, its height and the legs' setting, from the 4 Dec assembly, the leg unit's STL and #204's stand study, next to an example glovebox |
| [`pieces.py`](pieces.py), [`pieces.json`](pieces.json) | The pieces the station would go into a glovebox as (the base with everything fixed to it, a leg unit with its actuator, an auger): each one's box, widest span and smallest round opening, and [`media/glovebox_pieces.png`](media/glovebox_pieces.png), from the 8 Dec assembly and parts |
| [`checks_2026-12-08.json`](checks_2026-12-08.json) | `checks.py`'s output on the 8 Dec parts (`checks.json` is 4 Dec's) |
| [`bom.py`](bom.py) | `BOM.md`, `bom.csv` and `media/bom_cost.png`, from `model.json` and the 1 Dec prices |
| [`make_video.py`](make_video.py), [`video/`](video/) | The narrated video: its script (`video/script.json`), the slides, the narration (Kokoro, a local text-to-speech model) and the cut |
| [`assembly_definition_2026-12-04.json`](assembly_definition_2026-12-04.json) | Ethan's assembly as the Onshape API returned it on 4 Dec |
| [`assembly_definition_2026-12-08.json`](assembly_definition_2026-12-08.json) | The same on 8 Dec: plates level, the table top and the scale suppressed |
| [`model.json`](model.json) | What was drawn: every part and its count, the tilt, the API calls, the printed parts' volumes against 1 Dec |
| [`media/`](media/) | The images and clips above |
| [`build-check/`](build-check/) | The 29 Dec build and assembly check of Ethan's assembly ([`assembly_definition_2026-12-29.json`](assembly_definition_2026-12-29.json)) and the finished BOM |

```bash
pip install cadquery trimesh python-fcl rtree vtk pillow numpy matplotlib scipy
python ../p16_actuonix.py                   # once: Actuonix's STEP (not committed)
xvfb-run -a python review_media.py          # about 10 min; 28 requests on the Onshape key if /tmp/render_cache is cold
python bom.py                               # a few seconds, no CAD
python envelope.py                          # a second, no CAD
xvfb-run -a python pieces.py                # about a minute; 24 requests on the Onshape key if /tmp/render_cache is cold
python make_video.py                        # needs kokoro (pip install kokoro soundfile) and ffmpeg
```
