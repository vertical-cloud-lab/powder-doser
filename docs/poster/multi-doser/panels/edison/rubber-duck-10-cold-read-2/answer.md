### 1. Five seconds — glance only
The team designed a three-powder doser to keep chemistry experiments running overnight, but hasn’t built or tested it. My eye went to the big white headline on purple, then to the yellow **“run overnight,”** then down to the by-hand versus doser pictures. (`glance_600px.png`)

### 2. Thirty seconds — full poster
I’d read **04 Hardware** first: the rendering answers what a three-powder doser actually looks like. **01 Cost** makes the low-cost case with three vendor estimates and a parts-plus-balance estimate. **02 Chemistry** uses a chemist’s quote and a chain cartoon to explain why timed doses might matter. **03 Design process** uses a GitHub comment, early rendering, and timeline to show how the team used an artificial intelligence (AI) agent. The purple panel shows the intended use, not an overnight run. (`poster_100ppi.png`)

### 3. Claims and limits

| Where | Claim and how sure the poster says it is |
|---|---|
| **Purple panel** | Example: hourly doses of A or B from 8 a.m. to 8 a.m.; hand dosing stops after work, whereas a person loads the doser and it takes the night shift. The one-hour wait comes from Lampkin’s example (issue #117). Clearly **not test data**, **not built or tested**. “Would continue” still sounds like a promise; “by hand stops after work” assumes no night staffing. |
| **01 Cost** | Powder dispensing is a bottleneck in automated labs: a paper is cited, but no bottleneck data are shown. Vendor estimates from the lab’s first poster: CHRONECT XPR **$300,000**, MTI **$100,000**, Quantos **$75,000**. Design estimate: **$2,360 = $860 parts + $1,500 balance**, priced Dec 1, 2026. The card says capabilities differ, but the headline compares commercial systems with a parts estimate, not the cost of delivering equivalent performance. |
| **02 Chemistry** | In living polymerization, dose order **can** become chain order. The example maps **A 3 g at 0 h, B 3 g at 1 h, C 2 g at 2 h, A+B 1 g each at 3 h, A 2 g at 4 h** (axis ends at **5 h**) to A, B, C, mixed A+B, then A blocks. A chemist’s quote and two references motivate it. Explicitly **not data**, not to scale, and assumes each dose is used up before the next. The neat mixed segment still looks more predictable than the poster establishes. |
| **03 Design process** | Issue #204, **Nov 7–Dec 1, 2026**: AI-assisted three-auger design in **24 days**. The student asks for **2–3** existing setups on one base with no manual swaps; first concept **45 min** after the first comment; **29** comments to `@claude`, one dot each; **27** finished runs totaling **12 h 33 min**. These are reported workflow timings, not a speed benchmark or a build. The “chemist’s comment” dot comes after the first comment, so the “chemist’s need → design” handoff isn’t obvious. |
| **04 Hardware** | **Three augers, one per powder**, would each tilt, turn and tap out a dose into **one beaker on one balance** to weigh each dose without swapping augers by hand. The December 2026 computer-aided design (CAD) render shows the layout, not dosing or weighing performance. |
| **Credits and footer** | Credits identify the BYU mechanical engineering team and Philip Lampkin at the University of Utah as chemistry adviser. The QR code promises the project page, CAD and code; I didn’t follow it. |

I wouldn’t cut the repeated caveats: the examples and the realistic render each need their own label. (`poster_100ppi.png`)

### 4. Confusions
- **“Generative prototyping”** sounded like a physical prototype; I guessed it meant AI-assisted CAD. **“Self-driving lab”** could mean scheduled automation or a lab that chooses its own experiments.
- I read **augers** as screw feeders and **balance** as a scale. I couldn’t tell what tilts, what does the tapping, or which part of the render is the beaker rather than surrounding hardware.
- I guessed **A/B/C** are different powders and, in the cartoon, chemical building blocks. The purple schedule has no C. Do the two marks at 3 h mean simultaneous or sequential doses? I read the arrows as “this dose contributes to this block,” not measured incorporation. **Living polymerization** and **block** need a gloss: chains that can keep growing, and a stretch made from a particular building block.
- I guessed the orange arrow means “prompt to first CAD concept.” I couldn’t tell how a comment relates to an agent run or how much the students changed. (`poster_100ppi.png`)

### 5. Questions I’d ask, most wanted first
1. What overnight test would convince you it works—with which powders, at what accuracy, and what happens if a dose jams or is missed?
2. How would one scale verify each powder in the A+B step? Would the feeds run together or in sequence?
3. What would a complete working setup cost, and which commercial system is the fairest comparison?
4. In a real reaction, how would you know when to dose again and verify the resulting chain structure?
5. What did the AI agent produce on its own, and what did the students correct? (`poster_100ppi.png`)

### 6. VERDICT — change it before printing
1. Replace **“would continue overnight”** with **“planned: hourly doses through the night.”** Keep the design-only line.
2. Replace the cost headline with **“Estimated parts + balance: $2,360. Three commercial systems: $75,000–$300,000 in vendor estimates; capabilities differ.”** Move the bottleneck claim and its citation out of the price headline.
3. Replace the chemistry caption with **“Illustration, not a measured chain: if each dose is used up before the next, the dosing order can shape which sections form. The A+B section does not predict the order of individual units. Not to scale.”** (`poster_100ppi.png`)

[Full review](poster_readthrough/poster_readthrough.md)

**Review decision**
- I recorded step 1 before opening the full image. I treated the printed references and links as pointers, not as evidence I independently checked.
