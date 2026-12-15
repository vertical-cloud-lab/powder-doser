# Why the powder doser?

*Written for [#160](https://github.com/vertical-cloud-lab/powder-doser/issues/160), where Ethan Webster asked on
15 Dec 2026: "How would you define the why for this project?" Every claim links to its source. Most of the sources
are on open pull requests, so the links are pinned to commits.*

## The why in one sentence

> **Self-driving labs can choose experiments faster than anyone can weigh out the powders to run them.**

The why is the problem, not the device. In labs where every experiment starts as a set of weighed powders (new
alloys, and many polymers), weighing is the step that still needs a person. So the experiments run at a person's
pace, and they stop when people go home. The doser exists to take the person out of that step, and to do it cheaply
enough that every powder can have its own auger.

In three beats, for the start of a talk:

1. **Problem.** Every candidate alloy in our workflow starts as weighed powders, and weighing is still mostly done by
   hand, even in self-driving labs ([hardware paper, introduction](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L168)).
2. **Gap.** Commercial dosers exist, but they cost tens to hundreds of thousands of dollars, they are built for
   pharmaceutical work, and none is open. The cheap ones jam on fine metal powders.
3. **Payoff.** At under $200 a channel plus a balance, a lab can give each powder its own auger, so powders never
   share a surface, and the doser can keep going after people leave, run by an AI agent.

## Finding the why: keep asking "so what?"

A why is something a person outside the project would care about. One way to find it is to start from what the design
does and keep asking "so what?" until the answer would matter to someone walking past the poster.

**The tri-auger.** Three augers on one base → *so what?* → nobody has to swap augers → *so what?* → three powders
can be dosed on a schedule with nobody there → *so what?* → **a chemist can run a polymer synthesis that takes hours
without coming back every hour, and it could carry on overnight.**

**The project.** A printed auger doser over a balance → *so what?* → an optimizer's recipe can be weighed without a
person → *so what?* → **the loop that searches for new alloys can run at the machine's pace, evenings and weekends
included.** Sterling put it this way when the team committed to the doser: a workweek has 40 hours, but a week has 168
([11 May meeting, 46:09](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/powder-doser-transcript-2026-05-11.txt#L170)).

In the 4 Dec poster review, the first draft's introduction said the new design means less manual work, such as
swapping augers ([00:31](https://github.com/vertical-cloud-lab/powder-doser/blob/20d9501/docs/poster/2026-12-04-poster-review-transcript.md#L108)).
That is true, but it stops two rungs short: it says what the design improves, not why anyone needs it. Sterling's
advice was to lean on the chemistry ([24:42](https://github.com/vertical-cloud-lab/powder-doser/blob/20d9501/docs/poster/2026-12-04-poster-review-transcript.md#L236)),
and poster C's billboard, "…could allow chemists to go home at night", reaches the top rung.

## The why at each level

| Level | The why | Source |
|---|---|---|
| **The field** | Self-driving labs pair robots with algorithms that choose the next experiment, and they have sped up discovery in chemistry and materials science by an order of magnitude or more. Their software and liquid-handling robots are mature, but most either work only with liquids or have a person weigh the powders. Where the powders *are* the experiment, weighing many powders accurately sets the pace of the whole workflow. | [Hardware paper, introduction](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L168) |
| **Our lab** | The lab's loop for new alloys: an optimizer picks a composition, the doser weighs the powders into the atomizer's cup, ultrasonic atomization melts them into new alloy powder, and L-PBF prints it. Dosing is the manual step at the front: part (a) of the figure below, under "Gap: reliable automated powder dispensing". | [NASA proposal, introduction](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/proposals/byu-nasa-space-grant-2026/proposal.tex#L65-L170) |
| **The doser** | Cheap and open, so that every powder can have its own auger. Powders never touch a shared surface, the parts that powder touches can be thrown away and reprinted, a failed channel can be replaced within a day, and channels can be multiplied. | [11 May, 05:18](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/powder-doser-transcript-2026-05-11.txt#L85); [hardware paper, "Building one"](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L386) |
| **The multi-doser (carousel)** | 15 or more powders loaded at once, so an alloy campaign never stops for an auger swap: "here's our new run — we want 8 out of 16 to be dispensed in this run" (16 elements was the count in the proposal Sterling had just submitted). Longer term, up to 200 powder types on hand within three to five years, picking three to five at a time. | [11 May, 44:51–45:42](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/powder-doser-transcript-2026-05-11.txt#L168-L169); [#128](https://github.com/vertical-cloud-lab/powder-doser/issues/128) |
| **The tri-auger** | Philip Lampkin (a postdoc in the Lessard group, Chemistry, University of Utah) wants to grow block copolymers dose by dose: 0.25–5 g of a solid monomer, wait about an hour for it to polymerize, then dose the next, "repeatedly over several hours". By hand, someone has to come back every hour, and in a glovebox each weighing means gloving in, which swings the box's pressure. The carousel won't fit in a glovebox; three augers on one base over one balance might, carried in as pieces. Philip said two powders would do for a first demonstration. | [#117, 2 Jul](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-4869135295) and [20 Oct](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-6298772227); [poster review, 16:07 and 24:42](https://github.com/vertical-cloud-lab/powder-doser/blob/20d9501/docs/poster/2026-12-04-poster-review-transcript.md#L178); [design review, glovebox section](https://github.com/vertical-cloud-lab/powder-doser/blob/06a77e4/design/multi-auger-fixed-base/design-review/README.md#glovebox-or-bench-open-question) |

The carousel and the tri-auger have different whys, and a talk on either should say which. The carousel is about
*many* powders for the lab's own alloy campaigns. The tri-auger is about *a few* powders on a timer, in a space as
small as a glovebox, for a collaborator's chemistry. The design review's decision D5 also considers filling the lab's
own atomizer cups, which would need a funnel or one powder at a time; that use would tie the tri-auger back to the
alloy loop.

![The lab's alloy loop. (a) Powder dosing, labelled "Gap: reliable automated powder dispensing", feeds the induction crucible of (b) the ultrasonic atomizer, whose powder goes to (c) laser powder bed fusion, to make parts like (d) an aerospace bracket.](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/nasa-space-grant-am-alloy-workflow.png?raw=true)

## Two research whys that ride along

Each is a TMS 2027 talk, and each is a question the doser lets the lab ask.

- **Generative prototyping** (Luke's talk, and Ethan's poster). Can AI agents help design a real instrument, with
  motors, electronics and firmware, rather than a single bracket? The NASA proposal framed this as "an honest study of
  the capabilities and current limitations of agentic AI". The answer so far, from the single doser: AI was most
  effective as a modelling assistant rather than an autonomous design agent
  ([hardware paper, conclusions](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L422)).
- **Dosing as a measurement** (Will's talk). Every new powder has to be calibrated before it can be dosed, so the
  calibration happens anyway. If its records track how the powder flows, measuring the powder comes almost for free:
  "Dose records, which every automated dosing workflow produces, can therefore double as a low-cost check of feedstock
  flow" ([optimization draft, abstract](https://github.com/vertical-cloud-lab/powder-doser/blob/9f26e48/paper/optimization/main.tex#L79)).

## "Why didn't you just buy one?"

Sam asked this in the meeting where the team committed to the doser: "If this exists, then what are we doing? Are we
trying to get cheaper, or trying to get more? What's our new angle?"
([11 May, 10:41](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/powder-doser-transcript-2026-05-11.txt#L91)).
Sterling's answer was that the systems that exist cost a lot, aren't tailored to the lab's workflow or powders, and
use only an auger, without the vibration the team wanted
([11:00](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/powder-doser-transcript-2026-05-11.txt#L92)).
The numbers since then:

| Option | Price | What doesn't fit |
|---|---|---|
| Mettler-Toledo CHRONECT XPR: robot arm, up to 160 powders, usually inside a glovebox | ballpark **$400,000** for the whole system ([#32, May 2026](https://github.com/vertical-cloud-lab/powder-doser/issues/32#issuecomment-4567121138)) | The price |
| Labman's arm and carousel, with the same Mettler doser | ballpark **$330,000** (same comment) | The price |
| Quantos benchtop doser | **$75,000** on the lab's posters; $30,000–50,000 standalone by the [background review's](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/paper/background/01-powder-dispensing-commercial-landscape.md) estimate | Proprietary dosing heads that are disposable or limited in reuse; built around pharmaceutical work; precision falls off sharply below 10 mg ([NASA proposal](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/proposals/byu-nasa-space-grant-2026/proposal.tex#L98-L105)) |
| Autotrickler v4, made for reloading ammunition | **$500** plus a $1,500 balance | Rotation only. The lab tested one: "simply unusable for fine, cohesive metal powders such as silicon" ([NASA proposal](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/proposals/byu-nasa-space-grant-2026/proposal.tex#L108-L111)) |
| Our single doser | **under $200** plus a balance | Built, and tested on 13 powders |
| The tri-auger station | **about $860** plus a $1,500 balance | From the CAD's bill of materials ([PR #229](https://github.com/vertical-cloud-lab/powder-doser/pull/229)); not built yet |

Commercial heads are more accurate, especially for small doses. The case for the doser is "good enough at gram scale, at about a
hundredth of the price, open, and one auger per powder", not "better". The paper makes the same argument: "Even where
commercial instruments are more accurate, a cost gap of two orders of magnitude changes what a laboratory can do"
([Building one](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L386)).

## Why now

- **The rest of the self-driving lab is ready.** Planning algorithms and liquid robots are mature, so powders are the
  gap ([hardware paper](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L168)).
- **Printed instruments are good enough.** Open-source, 3D-printed instruments have reached research-grade performance
  at 1–10% of the commercial price ([hardware paper](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L170)).
- **AI agents shorten the design loop.** The tri-star's first concept came back 45 minutes after Ethan's prompt
  (poster C's prompt chain). Speed like that is what makes it worth building a custom instrument for one
  collaborator's chemistry.

## What the why can stand on today

- **The single doser works at gram scale.** It costs under $200 plus a balance. Every 1 g dose on 7 of the 13 powders
  tested landed within ±5% of the target. With the stepped-tilt procedure, 87 of 103 repeated doses landed within
  ±5%, including all 20 of the 2 g AlSi10Mg doses, 11 of them within ±1 mg, in a median of 47 s
  ([hardware paper, stepped tilt](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L367)).
- **It is already part of the alloy loop.** It weighed 7.993 g of AlSi10Mg for an 8 g atomizer charge, and filled
  three Al 4047 containers to within 2.5 mg of their targets, with some hand-driven steps
  ([hardware paper, alloy workflow](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex#L372)).
- **It has run in Philip's glovebox,** controlled by Claude from a GitHub issue, on 24 Jul. The trial was qualitative:
  static made salt cling to the auger, and vibration loosened the nuts
  ([#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-5074182337)).
- **Another lab wants copies.** After that trial, Philip wrote that "the Lessard lab would like to build a few!"
  (same comment). That is the open-hardware why, in one line.
- **Philip's monomer doses fit what it already does well.** Philip asked for 0.25–5 g per dose. Most of that range is
  where the doser does best (the 1–2 g results above). The 0.5–3 mg initiator doses Philip asked about first are far
  below the smallest doses it has been tested on (50 mg).
- **Calibration can run unattended.** Bayesian optimization found settings that dosed 0.5 g of salt in a median of
  78 s with a median error of 1.8 mg, against 245 s and 4.6 mg for settings the team tuned by hand
  ([optimization draft, abstract](https://github.com/vertical-cloud-lab/powder-doser/blob/9f26e48/paper/optimization/main.tex#L73)).

## Keep out of the why for now

- **Dosing several powders without a person.** The carousel and the tri-auger exist only in CAD. The tri-auger had its
  design review on 8 Dec and hasn't been printed.
- **Overnight synthesis.** Nobody has run one. Philip said "several hours", and whether polymer chains stay alive
  overnight depends on the chemistry. "Could allow chemists to go home at night" is a "could", and should stay one.
- **±1 mg as routine, doses of a few milligrams, and a measured lack of cross-contamination.** One auger per powder prevents
  cross-contamination by design, but nobody has measured it.
- **A measured baseline for weighing by hand.** I couldn't find one in the repository, the paper or its SI: nobody
  has timed a person weighing the same doses with a spatula, on the bench or in a glovebox. The why rests on that
  comparison, so it is the cheapest experiment that would turn the why into a number. For example, time a person doing
  ten 1 g doses to ±5% against the doser doing the same, and ask Philip how long one glovebox weighing takes, from
  gloving in to a stable reading.

## How the why has changed

| When | The why at the time | Source |
|---|---|---|
| Apr 2026, POSE hackathon | Can a printed, rotating tube dispense a cohesive powder at all? | [POSE tube with xanthan gum](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/POSE_tube_xanthan_gum.png) |
| 8 May, NASA Space Grant proposal | Powder dosing is the manual bottleneck in finding new AM aerospace alloys; and an honest test of agentic AI on a real instrument | [Proposal](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/proposals/byu-nasa-space-grant-2026/proposal.tex#L65-L170) |
| 11 May, commitment meeting | Sam's "what's our new angle?": cheaper (under $10,000 for 30 powders was Sterling's target), suited to our powders, one auger per powder, more channels, and runs on evenings and weekends | [Transcript](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/powder-doser-transcript-2026-05-11.txt#L91-L92) |
| Jul–Oct, Philip at Utah | The same doser fits synthetic chemistry: air-sensitive solids in a glovebox ("advantages beyond cost"), then block copolymers dosed on a schedule | [#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117) |
| Nov, the two papers | "An open-source powder doser for autonomous alloy discovery, designed by engineers and modelled by AI agents"; dose records double as a check of powder flow | [Hardware paper](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex), [optimization draft](https://github.com/vertical-cloud-lab/powder-doser/blob/9f26e48/paper/optimization/main.tex) |
| Dec, the tri-auger poster | "Our generatively prototyped three-auger powder dispenser could allow chemists to go home at night" | [Poster C](https://github.com/vertical-cloud-lab/powder-doser/blob/20d9501/docs/poster/multi-doser/landscape-c/poster-hiyer.png) |

## Wording to reuse

- **Billboard (10 seconds).** "Our generatively prototyped three-auger powder dispenser could allow chemists to go
  home at night." This is on poster C now.
- **At the poster (30 seconds).** "Chemists we work with at the University of Utah want to grow polymers one block
  at a time: add a few grams of one powder, wait an hour, add the next, for hours, sometimes inside a glovebox. By
  hand, someone has to come back every hour, so the experiment stops when they go home. A commercial powder doser costs about $75,000, and the
  cheap ones jam on fine powders. Our lab's single-auger doser costs under $200 plus a balance. With an AI agent, I
  adapted it into three augers over one balance, designed to be small enough for a glovebox, so the schedule could
  keep running overnight."
- **One slide for the whole project.** Title: "Self-driving labs still weigh powders by hand." Figure: the alloy-loop
  figure above, whose top label already reads "Gap: reliable automated powder dispensing". Three lines: every alloy
  experiment starts as weighed powders; commercial dosers cost tens to hundreds of thousands of dollars and aren't
  open; at under $200 a channel, every powder gets its own auger.

## Before you use these

- Philip's chemistry is described here as written on #117. Check the hourly schedule and the glovebox with Philip
  before presenting them as the Lessard group's plan. Poster C's `SOURCES.md` also says to ask Philip, before
  printing, about being an author and being quoted.
- The vendor prices are ballparks from May 2026, as posted in #32. Sterling asked that the quotes themselves not be
  posted.
