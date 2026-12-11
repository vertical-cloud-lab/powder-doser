# Ideas for the multi-doser poster: what to swap, and what to swap it for

The starting point is the lab's first powder-doser #betterposter ([`original/`](original), billboard:
"AI agents helped us design the best powder dispenser (maybe) but engineers still have job security").
The new poster is about the **three-auger ("multi-") doser** from
[#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204), which Ethan Webster designed with Claude
for a chemist, Philip Lampkin, and which Ethan is presenting at HIYER ([#225](https://github.com/vertical-cloud-lab/powder-doser/issues/225)).
Each idea below says where it comes from: Sterling's comment on
[#227](https://github.com/vertical-cloud-lab/powder-doser/pull/227), Ethan's drafts in [`../three-auger/`](../three-auger),
or Philip's own words (sources in [`README.md`](README.md#what-philip-said)).

**One correction to the brief first.** Philip never asked for a continuous stream of powder or for dosing
overnight. What he asked for is a *schedule of doses*: block copolymers with specific sequences, made by
adding monomer A, waiting about an hour while it polymerizes, then adding monomer B, "repeatedly over several
hours". So the drafts say "on schedule" rather than "a steady stream", and the chemistry animation shows his
schedule. "Go home at night" and "24/7" are our framing; check them with him (see the end of this file).

## 1. The billboard sentence

The billboard is the one sentence someone walking past should take away (byu-vcl#495's poster skill: a
finding, not a topic; 25 words or fewer; the 2–5 words that carry it in bold). The first poster's two-tone
pattern, a white claim then a yellow twist, is kept in both drafts.

**In the drafts**

| Draft | Billboard | Why |
|---|---|---|
| Landscape | Our generatively prototyped multi-doser keeps adding **three powders** to a reaction **on schedule**, *so chemists can **go home at night*** | Sterling's "go home at night", tied to what the doser does for Philip's chemistry. 20 words, 4 in bold |
| Portrait | AI agents helped us design a **three-powder doser** for a **chemist at the University of Utah**, *in **24 days** of GitHub comments* | Sterling's "AI agents helped us design a multi-doser for a chemist at UofU", with the number from #204 (Nov 7 to Dec 1) |

**With the static panels** ([`panels/`](panels/README.md#the-billboard)): the A posters keep the landscape draft's
sentence, now with "Design only · not yet built or tested" under it. The B posters use Edison's: We designed a
**three-powder doser** to ***run overnight*** (8 words), with the same status line; Edison's last two reviews would
print B, because it claims a design rather than a result.

**Other options, by angle**

*Less manual work* (Sterling's list, grounded in Philip's schedule)
- Our generatively prototyped multi-doser for powders allows chemists to go home at night. (Sterling's wording. Short and memorable, but it doesn't say what the doser does.)
- A three-powder doser runs a chemist's dosing program all night, so **nobody weighs out a dose every hour**.
- Growing a long block copolymer means a monomer dose **every hour for hours**; our three-auger doser does it **without a person at the bench**.

*Designed with AI, for a chemist* (Sterling's list and Ethan's process)
- We used generative prototyping to create a **three-feed powder doser** for **chemists at UofU**. (Sterling's. "Chemists" fits: Philip wrote that "the Lessard lab would like to build a few!")
- AI agents designed a three-powder doser in **24 days**, *but a student still checked every step*. (Keeps the first poster's self-deprecating twist.)
- In Philip's words: "generative AI can quickly get you \~80% of the way to a very useful device that changes what chemists can accomplish" ([PR 91](https://github.com/vertical-cloud-lab/powder-doser/pull/91#issuecomment-4845822397), relayed). A chemist saying it is stronger than us saying it; ask him first.

*What it enables* (Sterling's list; each needs the build and a test to earn it)
- Our generatively prototyped multi-doser for powders **enables autonomous chemistry**. Broad, and the poster shows no autonomous chemistry yet. Better after the first run with Philip.
- ...could be **the answer to chemists' prayers**. Fun; better as a video title than a billboard, since it overclaims.
- We adapted powder dosers for **self-driving chemistry labs**. Reads as a topic, not a finding; it works as the formal title (§2).

*Versatile, generalizable, cross-domain*
- The low-cost doser built for **metal powders** has already dosed a **solid monomer inside a chemist's glovebox**. True today: Philip's notes from the 24 Jul trial say "The 1 mL auger with chunky solid norborene monomer worked well" and "Getting the device into and dosing solids within the glovebox wirelessly using Claude as the control agent worked!" ([#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-5074182337)).
- One design, many labs: metal powders into crucibles, monomers into a flask, initiator into test tubes. Philip's other asks (AIBN for frontal polymerization, Grubbs G2 in a glovebox, teaching labs) are in the README.

## 2. The formal title (small, under or beside the billboard)

- Generative prototyping of a three-feed powder doser for self-driving chemistry labs (in both drafts)
- Programmable Multi-Auger Powder Dispenser for Self-Driving Labs (Ethan's draft 2)
- Adapting a low-cost powder doser for self-driving chemistry labs (Sterling's "We adapted powder dosers…")
- A three-auger powder doser for sequence-controlled polymerizations, designed with AI agents
- From one auger to three: AI-assisted design of a multi-powder doser for a synthetic chemistry lab

## 3. Panel by panel

| First poster | In these drafts | Other options |
|---|---|---|
| Billboard and key figure (the one-auger doser) | Key figure: the dosing schedule, by hand (10 blocks, nothing overnight) vs. the doser (24 blocks, day and night), from [animation 1](animations/dosing_schedule.html) | The doser's CAD animation ([`tristar_dosing.mp4`](../../static/videos/tristar_dosing.mp4)) or a photo once it's built |
| The USS Enterprise picture (Star Trek: a franchise image, fine in a talk, risky on a printed poster) | Dropped | Our own render of the doser, or the bottleneck panel |
| "VIDEO DEMO" panel | The YouTube playlist QR (placeholder until the playlist exists; see README) | A QR per animation |
| Why it matters | "Powder dispensing is a major bottleneck", the panel from the second deck ([`figures/bottleneck_panel.png`](figures/bottleneck_panel.png)) | Philip's glovebox point: weighing solids by hand in a glovebox is "a time-intensive pain" |
| (new) The chemist's problem | Philip's quote, a block-copolymer sketch (A block, B block, mixed block) and his numbers | Frontal polymerization with AIBN (0.5–3 mg into 10 mm test tubes, neat): a second chemistry card that needs mg-scale accuracy |
| How AI was used | "We asked AI agents in GitHub comments…": a still of [animation 2](animations/prompt_to_outcome.html), 29 asks and 12.5 h of agent time | Ethan's module figure ([`../three-auger/module_figure.py`](../three-auger/module_figure.py)) |
| The device | The labelled three-auger render over the balance, with the price from [`cost.json`](../three-auger/figures/cost.json) ($860 of parts + a $1,500 balance, against $75,000 for a Quantos) | Ethan's three-column comparison (Quantos → one auger → three augers) |
| Footer | Playlist QR, project-page QR, BYU logo; authors moved under the title with "chemistry advice from Philip Lampkin" | Acknowledgements (funding) if Sterling wants them |

## 4. Check with Philip before printing

The design review in [#228](https://github.com/vertical-cloud-lab/powder-doser/issues/228) ("Philip might join") is a
good moment.

1. **Is he OK being named and quoted** on a printed poster and in public videos? His comments are public, but that
   isn't the same as agreeing to be quoted under his name.
2. **The model reaction.** He offered slides with the experiment twice (24 Jul, 20 Oct); they never reached
   GitHub. The monomers are "A" and "B" until then.
3. **The schedule.** Is about an hour between doses typical? Would the sequence run longer than a working day?
   That's what "go home at night" assumes.
4. **A continuous co-feed.** Would slowly feeding one monomer while another polymerizes (a gradient) be useful?
   That's what a "steady stream" would add; he hasn't asked for it.
5. **Accuracy** for gram-scale monomer doses: his ±0.1 mg figure was for mg-scale initiators and catalysts.
