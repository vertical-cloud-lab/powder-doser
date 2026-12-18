# Mounting plate with the new nut insets (2026-12-01): asked for on the H2D, printed on *Thumbelina* (A1 mini), finished 22:22 UTC

[Brandon at 17:53:38 UTC](https://github.com/vertical-cloud-lab/powder-doser/pull/200#issuecomment-7320015299),
with `@claude-print`: "Print a mounting plate on the H2D. The model has been updated with insets on the arms for the
nuts for the hinge bolts, make sure the newest version is the one being printed." The run
([46708434493](https://github.com/vertical-cloud-lab/powder-doser/actions/runs/46708434493)) was approved and started at
17:56:26 UTC. Its tracking comment is
[here](https://github.com/vertical-cloud-lab/powder-doser/pull/200#issuecomment-7320112906).

**Outcome:** the H2D's plate was full of someone's paused job, so nothing was sent to it. At Brandon's request the run
printed the part on ***Thumbelina, the A1 Mini***, in **black PLA** (AMS lite A3). It was sent at 18:28:23 UTC, layer 1
went down at 18:36:27, and it showed **100 %, layer 541/541, *Finished*** at 22:22:17 UTC, with both heaters off. That's
3 h 54 min from Send, against an estimate of 3 h 53 min. There was no HMS alert, no dialog and no reply during the print.
The final frame shows the part whole on the plate, standing on its side with its tree supports. Nobody has checked it
off the plate yet.

![The finished mounting plate on Thumbelina, 22:23:24 UTC](thumbelina-closeup-finished-20261201T222324Z.jpg)

*22:23:24 UTC ([full frame](thumbelina-frame-finished-20261201T222324Z.png),
[Device page](device-page-thumbelina-finished-20261201T222324Z.png)): the top 28T gear at upper left, the plate's body,
and the tree supports along the bottom.*

## The H2D: busy, so not sent there

![H2D, Printer Preview still at 18:01:55 UTC](h2d-frame-20261201T180155Z.png)

- **First frame, 18:01:55 UTC**, the Device page's *Printer Preview* still. Committed (`ee25248`) and posted at the top
  of the tracking comment at 18:03:54 UTC, before any export or slicing. Studio's selected printer matched `H2D_SERIAL`.
- **State:** someone else's job, *h2d-corrosion-all-petg* (15 h 12 min, 372.18 g), at 32 %, layer 29/450, with the job
  panel offering ▶ (resume): **paused**. The layer stayed at 29 at 18:05:31, 18:07:25, 18:16:32, 18:19:21 and 18:22:23,
  while the finish estimate slipped from 04:18 to 04:39 UTC. Bed 70/70 °C; nozzles cooling to 40 °C targets
  ([18:01:55](device-page-h2d-20261201T180155Z.png), [18:05:31](device-page-h2d-20261201T180531Z.png),
  [18:07:25](device-page-h2d-20261201T180725Z.png)). That job was not touched.
- **Nozzles:** 0.4 mm hardened steel, standard flow, and 0.6 mm hardened steel, TPU high flow
  ([Printer Parts, 18:02:55](printer-parts-20261201T180255Z.png)). Studio's *Switch diameter* prompt after *Sync info*
  names the left as 0.4 mm and the right as 0.6 mm ([18:09:30](switch-diameter-dialog-20261201T180930Z.png)).
- **HMS:** the two lubrication reminders, no faults ([HMS](hms-20261201T180240Z.png)).
- **Read of the plate: not empty.** Mean luma 99/255. The textured PEI plate is covered with that job's white parts:
  two large discs, a plate with three round pads, blocks with holes and rows of small tiles.
- So the run didn't send to the H2D, said so in the thread at 18:03:54, and offered the two A1 minis at 18:08:03.

## The A1 minis, read only (18:06–18:07 UTC)

- **Tinkerbell:** idle, last job *Size down (18 mm)* finished, plate empty in the live view, blue PLA on the external
  spool ([Device page](device-page-tinkerbell-20261201T180603Z.png), [live view](tinkerbell-live-20261201T180624Z.png)).
- **Thumbelina:** idle, last job *under_deck_stirrer_v2_x2* finished, and its black parts still on the plate; black PLA
  in A3 ([Device page](device-page-thumbelina-20261201T180703Z.png), [live view](thumbelina-live-20261201T180703Z.png)).
- **Brandon at 18:22:48 UTC**, in the thread: "I cleared Thumbelina's plate, print on that printer."
  ([comment](https://github.com/vertical-cloud-lab/powder-doser/pull/200#issuecomment-7320850209)). The watcher saw it at
  18:23:25.

## The part: the newest mounting plate

- **Onshape:** the *Mounting plate* document (`53e9cce7…`) was last modified at **17:38:06 UTC today**, 15 minutes before
  the request. Its *Part Studio 1* is now microversion `02734c8f4dd1f49dc126f29b`; the 11-13 export was
  `2e3da59d43f2034b433fce12`.
- **What changed (feature lists, read without a key):** the same 24 features. In *Hinge arm sketch* and *Hing arm 2
  sketch*, each nut hexagon's inscribed circle went from r 3.197 and 2.991 mm to **r 4.0 mm**, with a new 8 mm distance
  across flats. *Arm 1 inset* and *Arm 2 inset* still cut them 3 mm deep (`REMOVE`, blind). So both nut pockets are now
  **8 mm across flats** (about 6.4 and 6.0 mm before).
- **What changed (geometry):** subtracting the new mesh from the 11-13 one leaves only two pieces, 81.5 and 74.9 mm³, one
  at each hinge-arm pocket. Sections along the bolt axis put all of it within 3 mm of each arm's inner face
  (x ±16.1 to ±19.1 mm in the part's own frame), 20–30 mm² across. Nothing was added (new minus old is 0).
- **Export:** 18:05:08–18:05:11 UTC with the repo's keys, 2 counted calls (a 307, then the file); the microversion was the
  same before and after ([log](stl/onshape-export-20261201.json),
  [as exported](stl/mounting-plate-as-exported.stl)). 108.2 × 149.46 × 54.72 mm, 91.489 cm³, watertight, 12,156 triangles.
- **Orientation:** −90° about Y, as on 11-13: the hinge axis and both 28T gears' axes vertical, the −X gear face and the
  plate's −X edge on the bed. 54.72 × 149.46 × 108.2 mm, 1,239 mm² on the bed
  ([`stl/mounting_plate_gears_flat.stl`](stl/mounting_plate_gears_flat.stl), [`stl/orientation.json`](stl/orientation.json)).
  Its bounding box is the 11-13 oriented part's exactly, and the only difference is the two pockets.

## The plates

Both sliced in Bambu Studio 02.08.02.61 on the runner and exported with *Export plate sliced file*. The account's
`DesignerUserId` is blanked in each; the plate G-code is untouched.

| | H2D (not sent) | A1 mini (sent to Thumbelina) |
|---|---|---|
| File | [`mounting_plate_H2D_PLA.gcode.3mf`](mounting_plate_H2D_PLA.gcode.3mf) (`423e306`) | [`mounting_plate_A1mini_PLA.gcode.3mf`](mounting_plate_A1mini_PLA.gcode.3mf) (`0806050`) |
| Printer preset | *Bambu Lab H2D 0.4 nozzle*, left nozzle only | *Bambu Lab A1 mini 0.4 nozzle* |
| Process | *0.20mm Standard @BBL H2D*, 3 walls, 25 % infill | *0.20mm Standard @BBL A1M*, 3 walls, 25 % infill |
| Supports | tree (auto), 30°, build plate only | tree (auto), 30°, build plate only |
| Filament, plate | PLA Basic, 220 °C; textured PEI at 55 °C | PLA Basic, 220 °C; textured PEI at 65 °C |
| Estimate | 3 h 31 min 2 s, **84.79 g**, 541 layers to 108.2 mm | 3 h 52 min 47 s, **84.85 g**, 541 layers to 108.2 mm |
| Plate G-code MD5 | `3e6b61ee8aa0717a65f3233b5b6a7758` | `31c0bb58f10c20d7989b2c548d02e09e` |
| Against an earlier file | all 581 settings equal the 11-17 augers file's | equals the 11-13 gears-flat A1 mini file's except `enable_arc_fitting` (0 here, 1 then; carried over from the H2D preset) |

- **H2D, one nozzle:** custom filament grouping with PLA on the left and nothing on the right
  ([grouping](filament-grouping-left-20261201T181130Z.png)); `filament_maps = 1`. No prime tower in the G-code, and the
  start sequence's tool and temperature commands equal the 11-17 file's. Model and supports extrude between X 128.5 and
  225.8 mm, Y 83.6 and 234.7 mm: inside the left nozzle's area. Auto brim made no brim.
- **Preview:** [H2D slice](slice-preview.png) ([plate thumbnail](plate_1-preview.png)),
  [A1 mini plate thumbnail](plate_1-preview-a1mini.png).

## Thumbelina: the frame, the wait and the Send

![Thumbelina, 18:24:02 UTC](thumbelina-frame-20261201T182402Z.png)

- **Frame, 18:24:02 UTC** (live view). Committed (`866984c`) and posted at the top of the tracking comment at
  18:25:50 UTC. Studio's selected printer matched `A1_MINI_SERIAL`.
- **State:** idle, nozzle 21 °C and bed 21 °C with 0 targets; last job *under_deck_stirrer_v2_x2* *Finished*
  ([Device page](device-page-thumbelina-20261201T182402Z.png)).
- **Nozzle:** **0.4 mm** stainless steel, standard flow ([Printer Parts, 18:24:53](printer-parts-thumbelina-20261201T182453Z.png)).
  **HMS:** none ([HMS](hms-thumbelina-20261201T182504Z.png)).
- **AMS lite:** A1 blue PLA, A2 empty, **A3 black PLA**, A4 white PETG, all RFID ([AMS](ams-thumbelina-20261201T182402Z.png)).
- **Read of the plate: empty.** Mean luma 102/255. The textured PEI plate with its printed outline and nothing on it. The
  stirrer parts that were on it at 18:07 were on the table, left of and behind the bed. A person standing beside the
  printer is blurred.
- **Window:** the 90 s after the post ended at 18:27:20. The thread was polled at 18:27:22 and 18:28:22; no comment after
  Brandon's 18:22:48 one.
- **Second frame, 18:27:45** ([frame](thumbelina-frame-20261201T182745Z.png),
  [Device page](device-page-thumbelina-20261201T182745Z.png)): the plate unchanged and empty (mean absolute difference
  3.6 % over the plate surface, video noise); the person had stepped away. A person far in the background is blurred.
- **18:28:13, Send dialog** ([screenshot](send-dialog-20261201T182813Z.png)): *Thumbelina, the A1 Mini*, "Bambu Lab A1 mini
  0.4mm", PEI plate; PLA mapped to **A3** (black); timelapse **off**, auto bed levelling **on**, flow dynamics calibration
  **on**. Job name *mounting_plate_A1mini_PLA.gcode*.
- **18:28:23, Send.** "Successfully sent". At 18:28:58 Thumbelina was downloading it (72 %) with the bed heating to 65 °C
  ([Device page](device-page-thumbelina-sent-20261201T182858Z.png)); at 18:30:04 it was changing filament, nozzle
  209/220 °C ([Device page](device-page-thumbelina-printing-20261201T183004Z.png)).
- **Same file:** the committed `.gcode.3mf` was opened in Studio (File → Open) and sent from its preview, not re-sliced.

## Progress

| UTC | |
|---|---|
| 18:28:23 | Send |
| 18:28:58 | Downloading (72 %), bed heating to 65 °C |
| 18:30:04 | Changing filament (A3), nozzle 209/220 °C |
| 18:32:22, 18:34:25 | Nozzle cleaning, then calibration |
| 18:36:27 | **Layer 1** |
| 18:48:42 | Layer 15, 8 % |
| 19:35:18 | Layer 91, 27 % |
| 20:19:06 | Layer 184, 46 %: the tree supports reach the overhang |
| 20:43:53 | Layer 298, 57 % |
| 21:08:03 | Layer 375, 68 % |
| 21:57:21 | Layer 482, 89 % |
| 22:20:59 | Layer 541/541 |
| 22:21:54, 22:22:05 | Bed target 0, then nozzle target 0 |
| 22:22:17 | **100 %, *Finished*** ([Device page](device-page-thumbelina-finished-20261201T222324Z.png)); HMS still empty at 22:23:38 |

![Layers 1, 91, 184, 298, 375, 486 and 541](watch/montage-L1-L541.jpg)

*Layers 1, 91, 184, 298, 375, 486 and 541, 18:38–22:21 UTC.*

- The watcher ([`watch/monitor.jsonl`](watch/monitor.jsonl), frames in [`watch/`](watch/)) is byu-vcl's `watch_studio.py`
  (49677cf) with a one-minute thread poll added, as on 11-17 and 11-19. It read the Device page by OCR every 10 s, saved
  a camera frame every 2–4 min, and polled this thread every minute. It ran in five stretches, restarted after each
  GitHub token re-mint.
- OCR misreads are left as logged. For example, the bed's "65 /65" reads as `[1, 64]` or `[65, 165]`. The last stretch
  stopped on a "hard limit" of `nozL=[649, 0]` at 22:22:51: that's "64" plus the degree sign, read as the nozzle cooled
  after the job had finished.
- **People:** in every committed frame, the room above and left of the part is blurred. So is anyone walking past
  (layers 491, 502, 518 and 541). The part itself is not blurred.

## Clean-up

- **Signed out** of the Bambu account at 22:24:01 UTC (Home → account menu → *Log out*). Studio was closed without saving,
  and its config (`~/.config/BambuStudio`, which holds the printers' LAN access codes) and slice cache (`/tmp/bamboo_model`)
  were deleted at 22:24:31.
- **Recording:** [`recording-cut-20261201.mp4`](recording-cut-20261201.mp4) (5 min 17 s, 1920 × 1080). It is cut by
  wall-clock time:
  - 18:01:30–18:03:30 at 4×: the H2D's frame, HMS and nozzles;
  - 18:03:30–18:05:20 at 16×;
  - 18:05:20–18:08:00 at 4×: the H2D and the two A1 minis;
  - 18:08:00–18:19:00 at 12×: slicing;
  - 18:19:00–18:23:30 at 16×: waiting;
  - 18:23:30–18:31:00 at 4×: Thumbelina's frame, the Send and the start;
  - then the print as a timelapse of the recorder's keyframes, with a UTC clock, to 22:23:35.

  It leaves out the login (18:00:29–18:01:12) and the account menu at sign-out (22:23:44–22:24:05). Wherever the camera
  pane shows the room, it is blurred. The raw recording was deleted on the runner. A print run has no YouTube token, so
  nothing was uploaded.
- **GitHub token** re-minted with `scripts/refresh_github_app_token.py` at about 18:50, 19:38, 20:23, 21:10 and 21:59 UTC.
- **Onshape:** 2 counted API calls (the STL export); everything else was read without a key.

## Left for a person

- **Take the mounting plate off Thumbelina's plate** and remove the tree supports. They hold up the top gear and the
  hinge arms, so expect support marks on their undersides. The −X gear's face printed on the bed.
- **Try the hinge nuts in the new 8 mm pockets**: one on the inner face of each hinge arm, 3 mm deep. Nobody has seen the
  part off the plate yet.
- **The H2D still had someone's paused job** (*h2d-corrosion-all-petg*, layer 29/450) when last checked at 18:22 UTC. It
  isn't this repo's job and wasn't touched. Its owner may want to know it was paused.
- **If the H2D is wanted later,** [`mounting_plate_H2D_PLA.gcode.3mf`](mounting_plate_H2D_PLA.gcode.3mf) is ready for its
  left 0.4 mm nozzle (map PLA to the black slot).
