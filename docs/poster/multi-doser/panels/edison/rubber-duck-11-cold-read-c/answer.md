## 1. Five seconds — glance only

The poster is about a design, not yet built or tested, for a three-powder doser that would keep a chemistry experiment running overnight; my eye went first to the big white-and-yellow headline on the purple left panel, then to the by-hand versus overnight pictograms below it. (`glance_600px.png`)

## 2. Thirty seconds — full poster

I’d read the **three-auger card** first: the labeled rendering answers my immediate question, “Where do the three powders go?” The poster argues that dosing schedules matter (colored chain sketches), that powder dispensing is a bottleneck (equipment photos, prices and a jam photo), that an AI agent helped iterate the design (three prompt-to-model pairs), and that the layout could keep dosing after hours (a rendering and a day/night cartoon, not an overnight run). (`poster_100ppi.png`)

## 3. Claims and limits

| What’s printed | How sure is it? |
|---|---|
| A three-powder doser is designed for self-driving labs and intended to run overnight. The 8 AM–8 AM timeline shows alternating A/B doses each hour: by hand, dosing stops after work until 8 AM; with the doser, someone loads the powders and dosing continues unattended. | **Not built or tested** is clear. “Would” marks the proposed run, but the timeline isn’t labeled as an example, and “stops after work” sounds universal. |
| In living polymerization, the schedule “sets” the polymer, “so chemists dose by hand, hour by hour.” All at once gives a mixed chain; one after another gives three blocks; hourly turns from 0 to 5 h give repeating blocks. | The sketches look illustrative, but “Polymer chain it makes” sounds guaranteed. No reaction or chain measurements are shown, nor evidence that hourly hand dosing is necessary or typical. |
| Scientists are building autonomous labs; powder dispensing is a major bottleneck even with large budgets. Systems are marked **$75k, $100k and $300k**. The AutoTrickler v4 is pictured alongside “Rotation-only,” **$500 + $1,500 (scale)**, and “Jamming (fine powders).” | Photos and price tags, not a benchmark. No price basis, matched capabilities, or jam conditions or frequency. The jam photo doesn’t establish how widespread the problem is or whether the new design avoids it. |
| An AI agent turned “each” plain-language prompt into a computer-aided design (CAD) model, each informing the next: combine **2–3** existing setups on one base → “Tri-star, **45 min later**”; ask for clearance → stand; ask for an adjustable tripod leg unit → leg units in Onshape. | Three examples, not the full workflow. “Prototyped” can sound like hardware. The 45 minutes looks like one elapsed time, with no start point or human effort specified. No clearance dimension is given. |
| **Three augers**, one per powder (A/B/C), feed **one beaker on one balance**, so nobody swaps augers by hand. Price: **$860 + $1,500 (scale)**. | The layout is shown, not its operation. “Nobody swaps” reads like an achieved result. The price isn’t labeled as an estimate, quote or spend; the neighboring prices invite a comparison the poster doesn’t substantiate. |

“Design only” and “not yet built” repeat a little, but I’d keep the caveat where readers might start at different cards. The result-like wording is the bigger problem. (`poster_100ppi.png`)

## 4. Confusions

- **Living polymerization:** I guessed the chains can keep growing as you add ingredients. I read the bumps as doses, the colored beads as chain units, and the open circle as the growing end. Is C simply unused in the overnight example?
- **Auger / rotation-only:** I guessed each tube contains a screw feeder and the comparison device spins without another feed motion. I couldn’t tell exactly where the jam was, or which central cylinder in the rendering is the beaker versus the outlet or enclosure.
- **Generative prototyping / AI agent:** I guessed software was creating or editing models, but couldn’t tell what it did versus what people did. Black arrows looked like prompt → model, orange arrows like model → next prompt, “Tri-star” like the three-arm layout, and Onshape like the CAD tool. “Self-driving” could mean a timer or a system that adjusts based on measurements. (`poster_100ppi.png`)

## 5. Questions I’d ask, most wanted first

1. What dose sizes, mass errors and missed doses would count as a successful overnight run? How would it detect or recover from a jam unattended?
2. What real reaction needs this schedule, and how would you check whether it made the intended chain?
3. What does $860 include, and which pictured system does the same job?
4. What did the AI do without human editing, and what does the 45-minute clock include? (`poster_100ppi.png`)

## 6. Verdict — change before printing

1. Replace the chemistry card’s three-line headline with: **“In living polymerization, growing chains can add more units. These sketches show how dosing schedules might change the order of those units; they are not measurements.”**
2. Replace the AI card heading with: **“Three examples of AI-assisted CAD design: each model informed the next prompt.”**
3. Replace the price line under the doser rendering with: **“Proposed doser: $860 + $1,500 for the balance. Listed costs only; no like-for-like comparison shown.”** (`poster_100ppi.png`)

[Review copy](poster_first_reader_review.md)

- **Review choices:** I recorded the glance response before opening the full poster. I used only the two images and treated schematics and renderings as illustrations, not performance data.
