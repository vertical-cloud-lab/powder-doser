# Tri-auger design review: the pre-read (issue #228)

**Review:** next Tuesday, 8 Dec 2026, about 60 minutes.
**People:** Sterling (PI), Ethan (designer), and maybe Philip (chemistry), who asked on
[#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204) how much room there is under the doser.
**What's being reviewed:** the fixed-base, three-auger doser, called the tri-star or tri-auger. Ethan's Onshape assembly
is [*Mounting plate-linear actuator → Assemby-Claude edits*](https://cad.onshape.com/documents/1f033c26f75115eeb9473763/w/f0fa8221606a7f39e935b1b3/e/5ed1dab79c1b9c5a9089b3d0),
as it was on 4 Dec 2026. Its history is [#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204) and
[`../README.md`](../README.md), and Ethan's poster is [#225](https://github.com/vertical-cloud-lab/powder-doser/issues/225)
([PR #227](https://github.com/vertical-cloud-lab/powder-doser/pull/227)).

## Before the meeting (about 20 minutes)

1. **Watch the narrated video** on YouTube: [Tri-auger powder doser: design review pre-read](https://www.youtube.com/watch?v=9ysUNEglHQ8)
   (7 min, with chapters; the file is [`video/tri_auger_design_review.mp4`](video/tri_auger_design_review.mp4)). It walks
   through the design, the parts, a dose, the fit over the balance, the cost and the open questions below.
2. **Look at the exploded views:**
   - [`media/exploded_station.png`](media/exploded_station.png): every part, labelled, with how many the station needs;
   - [`media/exploded_status.png`](media/exploded_status.png): the same view, coloured by new, modified, reused or bought;
   - [`media/explode.mp4`](media/explode.mp4): it comes apart and goes back together (21 s).
3. **Skim the bill of materials,** [`BOM.md`](BOM.md) (CSV: [`bom.csv`](bom.csv)). It comes to $861 for one station,
   without the balance.
4. **Read the [decisions](#decisions-for-the-meeting) and [open items](#open-items-from-the-cad-history) below.**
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
on the base, or all three. For each decision, the meeting answers go, go with conditions, or not yet.

| # | Decision | Options | What the CAD and the BOM say |
|---|---|---|---|
| D1 | What to build first | one module + the base + its leg, or the whole station | #204's next steps asked for one actuator-tilted module first. The test is whether the P16's tilt is as repeatable as the servo's, and whether it holds through tapping |
| D2 | How to drive the actuators | 3 Actuonix LAC boards ($150), or each pot on a Pico ADC pin with a DRV8871 | The second saves about $128 and needs closed-loop firmware. The Pico W has 3 ADC pins, which covers 3 actuators |
| D3 | Stepper drivers | Tic T500 (today's firmware), or TMC2209 | The TMC2209 saves about $84 |
| D4 | Power | today's 60 W, 12 V supply with one actuator moving at a time, or a bigger supply | All three P16s and all three steppers at once could come close to its 5 A |
| D5 | Dosing all three at once | allowed, or one powder at a time | The balance weighs only the total, so each powder's last milligrams must go one at a time. An atomizer cup (12–16 mm bore) can't catch outlets on a 41 mm circle, so it needs a funnel or one powder at a time |
| D6 | Vessel and tare | the 250 mL beaker on a printed column, or a lighter setup | The column (94 g) and the beaker (87 g) leave about 71 g of the HR-250AZ's 252 g for powder |
| D7 | What gets fixed before printing | the items in the next table | Each one is small, but D1's print shouldn't wait on rework |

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

## How the meeting runs

From the research below, cut down for three or four people:

| Min | Item | Lead |
|---|---|---|
| 0–5 | What we're deciding today (the gate and D1–D7), and the ground rules: find problems now, fix them after | Moderator |
| 5–15 | Silent reading: this page, the BOM and the open items. Check that everyone has seen the video | Everyone |
| 15–20 | Ethan: what changed since the pre-read, and the three things Ethan is least sure of | Ethan |
| 20–38 | The checklist below, with a time limit per section. Log each point as a defect, a question or an idea, with its severity | Moderator, scribe |
| 38–48 | Pre-mortem: "It's June and the tri-auger failed. Why?" Two minutes of silent writing, then each person reads theirs out in turn | Moderator |
| 48–55 | Decisions D1–D7: go, go with conditions, or not yet, written down with the reason | Sterling |
| 55–60 | Actions, each with an owner, a date, and what will show it's done; the date of the follow-up | Scribe |

**Roles.** The *moderator* keeps time and keeps the meeting on finding problems, not fixing them. With three
people, Sterling moderates and decides. Ethan, as the *author*, owns the whole design, including what an AI agent
produced. The *scribe* logs issues, decisions and actions on #228; an AI summary of a recording is only a draft. A
*red-teamer* challenges the assumptions; Philip is a natural one for how powders behave.

## Checklist

1. **Requirements.** Does every feature trace to a requirement (dose range, accuracy, throughput, which powders,
   which vessels, the balance), and does every requirement have a feature?
2. **Actuator margins.** Force and stroke needed against the P16-200-22's rating, over 0–90°, with full augers.
3. **Clearance over the whole motion.** Was it checked with all three modules at their worst case, including the
   solenoids, the cables and the balance's doors?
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

The research for this page was done by a Claude subagent for #228, which read the pages linked here. Two pages it
wanted wouldn't open: GitLab's handbook page on async work, and ASQ's page on FMEA.

## Files

| File | What it is |
|---|---|
| [`review_media.py`](review_media.py) | The exploded views, the explode animation and `model.json`, from Ethan's assembly of 4 Dec |
| [`checks.py`](checks.py), [`checks.json`](checks.json) | Re-measures open items 1–3 (leg-screw holes, U-bracket pocket, clevis block) on the 4 Dec STL exports |
| [`bom.py`](bom.py) | `BOM.md`, `bom.csv` and `media/bom_cost.png`, from `model.json` and the 1 Dec prices |
| [`make_video.py`](make_video.py), [`video/`](video/) | The narrated video: its script (`video/script.json`), the slides, the narration (Kokoro, a local text-to-speech model) and the cut |
| [`assembly_definition_2026-12-04.json`](assembly_definition_2026-12-04.json) | Ethan's assembly as the Onshape API returned it on 4 Dec |
| [`model.json`](model.json) | What was drawn: every part and its count, the tilt, the API calls, the printed parts' volumes against 1 Dec |
| [`media/`](media/) | The images and clips above |

```bash
pip install cadquery trimesh python-fcl rtree vtk pillow numpy matplotlib scipy
python ../p16_actuonix.py                   # once: Actuonix's STEP (not committed)
xvfb-run -a python review_media.py          # about 10 min; 28 requests on the Onshape key if /tmp/render_cache is cold
python bom.py                               # a few seconds, no CAD
python make_video.py                        # needs kokoro (pip install kokoro soundfile) and ffmpeg
```
