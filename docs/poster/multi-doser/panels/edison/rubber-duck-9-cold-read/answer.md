## 1. Five seconds — glance only

The poster proposes a three-powder doser that would keep chemistry experiments running overnight, but it has not been built or tested; my eye went first to the big left-hand headline, then to the “By hand” versus “With the doser” illustration beneath it. (`glance_600px.png`)

## 2. Thirty seconds — full poster

- **Cost:** The design’s parts and balance are estimated to cost much less than the three commercial systems shown. The evidence is a price breakdown and three vendor estimates, not a matched comparison.
- **Chemistry:** Dose order can affect polymer-chain order. A chemist’s quote, literature citations and a worked example explain why; there’s no measured polymer shown.
- **Design process:** An AI-assisted workflow went from a request to a three-auger design in 24 days. The card shows the request, an early concept and a comment timeline.
- **Hardware:** Three feeders would dispense into one beaker on one balance without hand-swapping feeders. A design render shows the layout; the overnight cartoon shows the intended use.

I’d read **Hardware** first. I wanted to see what the machine actually was and whether I was looking at a render or a built device. (`poster_100ppi.png`)

## 3. Claims and limits

| Where | What’s claimed | How sure does the poster say it is? |
|---|---|---|
| **Overnight panel** | Designed for three powders and overnight dosing. The 8 a.m.–8 a.m. example shows one dose of A or B each hour, with manual dosing stopping after work and restarting at 8 a.m.; a person loads the proposed doser, which would keep dosing overnight. The hour comes from Philip Lampkin’s example in issue #117. | Clearly a design and an example, not a test. “By hand stops after work” is one staffing scenario. The cartoon shows dosing, not an entire experiment running unattended. |
| **Cost** | Powder dispensing is a bottleneck. Vendor estimates: CHRONECT XPR **$300,000**; MTI robotic dosing line **$100,000**; Mettler Toledo Quantos **$75,000**. Proposed doser: **$2,360** = **$860** in parts priced Dec. 1, 2026 + **$1,500** balance. | The bottleneck has a review citation, not local throughput data. The prices are estimates, and the caption says capabilities differ. The headline still invites an apples-to-apples comparison or a reading of $2,360 as the full build cost; labor and integration aren’t specified. |
| **Chemistry** | In living polymerization, dosing order **can** become chain order. Example: **0 h** A 3 g; **1 h** B 3 g; **2 h** C 2 g; **3 h** A and B 1 g each; **4 h** A 2 g. The pictured chain is A block → B block → C block → mixed A+B → A block. | The general claim is qualified and cited. The example is explicitly not data or to scale, and assumes each dose is used up before the next. Neither the hour nor the masses are shown to produce this chain; the mixed dots could look like a specific sequence prediction. |
| **Design process** | Issue #204, **Nov. 7–Dec. 1, 2026**: a request to combine **2–3** existing dispensers without auger swaps led to a **three-auger design in 24 days** with an AI agent. First concept after **45 min**; **29** comments to `@claude` (one dot each; the chemist’s is marked); **27** finished agent runs totaling **12 h 33 min**. | These are project-history counts and times, not device results. The 45 min is to a concept, not the final design. Agent runtime isn’t human effort or evidence of a speedup. “Generative prototyping” made me wonder if a physical prototype existed. |
| **Hardware** | One auger per powder; each tilts, turns and taps to dispense into one beaker on one balance to weigh each dose, without hand-swapping augers. The December 2026 image is computer-aided design (CAD) from issue #204. | “Design render · not yet built” is clear, but the present-tense verbs sound like demonstrated operation. The render doesn’t establish reliable flow or dose accuracy. |
| **Footer** | The QR code leads to the project page, CAD and code. | That’s what the caption says; I didn’t follow it. |

No hedge felt excessive. “Not yet built” and “example, not data” qualify different things. On Hardware, the problem is that the caveat comes *after* the result-like headline. (`poster_100ppi.png`)

## 4. Confusions

- **“Three-feed,” “auger,” “self-driving lab,” “generative prototyping”:** I guessed three separate powder paths, screw feeder, automated experiment setup and AI-assisted drafting. Does the screw tilt and tap, or does the whole feeder?
- **A/B/C and the dots:** I guessed these are placeholder powders or monomers. Dots mean *doses* on the left but *units in a chain* on the right. C appears in the recipe and render but not in the overnight example.
- **“Living polymerization,” “block,” and arrows:** I guessed the chain stays able to grow and a block is a stretch of one kind of unit. I read the arrows as mapping doses to chain regions, but couldn’t tell if the A+B pair meant simultaneous delivery or if the mixed dot order was literal. I read 5 h as just the axis endpoint.
- **Graphics:** I read the toothed price-bar ends as styling, not uncertainty. I took the orange arrow to point to the 45-minute concept and the larger render to show the later design. In that render I couldn’t tell where the outlet ends and the beaker begins. (`poster_100ppi.png`)

## 5. Questions I’d ask, most wanted first

1. What would count as a successful unattended overnight run, and what happens after a clog, missed dose or wrong mass?
2. What powders, dose range and mass tolerance are you designing for? How would one balance verify the two A+B masses separately?
3. Is there a real recipe driving these requirements? How would you know the previous addition was used up?
4. What’s excluded from $2,360, and what can the commercial systems do that this design isn’t meant to do?
5. What survived from the first AI-generated concept, and what did people have to redesign? (`poster_100ppi.png`)

## 6. VERDICT — change before printing

1. **Replace the Hardware headline:** “Design: three screw feeders dispense into one beaker on one scale, with no feeder swaps between powders.”
2. **Replace the Cost headline:** “Powder dispensing can be a bottleneck. Our design: $2,360 estimated for parts and balance. Three commercial systems: $75k–$300k in vendor estimates, with different capabilities.”
3. **Replace the caption under the chemistry chain:** “Illustration only: A, B and C stand for different monomers. This sketch assumes each addition is consumed before the next. The dots show possible regions along a chain, not a predicted sequence or measured result.” (`poster_100ppi.png`)

[Review copy](poster_review.md)

- **Review choice:** I treated citations, issue numbers and the QR code as things the poster displays, not as evidence I independently checked.
