# The chemistry panel: options, and published figures to borrow ideas from

The poster's top-left panel has to say, in five seconds, why a chemist wants powders dosed on a schedule.
Philip Lampkin's case (see [`../SOURCES.md`](../SOURCES.md)): dose solid monomers into a living polymerization
"once, then wait an hour, then dose the other", repeatedly over several hours, to make long block copolymers with
specific sequences, plus "mixed" blocks when two powders go in together.

## Six ways to draw it

All six are drawn at the panel's print size (13.4 × 7.05 in, every word 28 pt or more) by
[`../make_chem_variants.py`](../make_chem_variants.py) and checked by `../../panels/build_panels.py`. All are
illustrations of the idea, not data. On the poster now: **v3**.

| | Idea | Message | Inspired by |
|---|---|---|---|
| [v1](../../panels/out/chem_v1.png) | Doses on a clock, the chain underneath | Each dose becomes the next block of every growing chain | Philip's "dose once, then wait an hour" |
| [v2](../../panels/out/chem_v2.png) | Four flasks, one dose apart | Every chain in the flask grows the same new block | sequential-addition schemes, e.g. Gringolts et al. 2019, Scheme 1 (below) |
| [v3](../../panels/out/chem_v3.png) | Same powders, three schedules, three chains | The dosing schedule sets the polymer | Szczepaniak et al. 2024 (below) |
| [v4](../../panels/out/chem_v4.png) | By hand vs. around the clock, as chain length | A program that runs overnight makes longer sequences | the plum column's pictograph |
| [v5](../../panels/out/chem_v5.png) | Stacking rings | The same as v3, as a toy anyone recognises | Szczepaniak et al. 2024, TOC graphic (below) |
| [v6](../../panels/out/chem_v6.png) | Draw it → program it → dose it | Dose size sets block length; the schedule sets their order | Walsh et al. 2020, Fig. 1 (below) |

v4 is the weakest scientifically: whether chain ends stay alive for a whole night depends on the chemistry, and
Philip only said "several hours". v1, v3, v5 and v6 only need what he said.

## Published figures (open access, CC BY 4.0, reproduced unchanged for discussion)

| File | What it shows | Why it's here | Source |
|---|---|---|---|
| [`bjoc2019_multiblock_romp_scheme1.jpg`](literature/bjoc2019_multiblock_romp_scheme1.jpg) | Multiblock copolymer by sequential ROMP: two norbornene monomers added in turn (M2, M1, M2) to one catalyst | **The targeted chemistry**, as a chemist draws it: living ROMP of norbornene-type monomers, one addition per block | Gringolts, Denisova, Finkelshtein & Kudryavtsev, "Olefin metathesis in multiblock copolymer synthesis", *Beilstein J. Org. Chem.* 15, 218 (2019), [10.3762/bjoc.15.21](https://doi.org/10.3762/bjoc.15.21), Scheme 1 (replotted there from its ref. 51) |
| [`jacs2024_multiblock_stacking_toc.jpg`](literature/jacs2024_multiblock_stacking_toc.jpg) | Monomers as the pieces of a ring-stacking toy, each peg a multiblock copolymer | A non-chemist gets "order of addition = order in the chain" at once (our v5) | Szczepaniak, Kapil, Adida, Kim, Lin, Yilmaz, Murata & Matyjaszewski, "Solid-Phase Synthesis of Well-Defined Multiblock Copolymers by Atom Transfer Radical Polymerization", *J. Am. Chem. Soc.* 146, 22247 (2024), [10.1021/jacs.4c03675](https://doi.org/10.1021/jacs.4c03675), table-of-contents graphic |
| [`jacs2024_pentablock_fig5.jpg`](literature/jacs2024_pentablock_fig5.jpg) | Five monomers added one cycle at a time; the chain grows one coloured block per cycle | The chain drawn growing step by step, colour = monomer | same paper, Fig. 5 |
| [`acsml2025_onoff_multiblock_toc.jpg`](literature/acsml2025_onoff_multiblock_toc.jpg) | A switch (ON/OFF) during one pot gives a multiblock-like chain | A timed action during the reaction writes the sequence | Sobotta, van Ravensteijn & Voets, "Sequence-Controlled Neutral-Ionic Multiblock-Like Copolymers through Switchable PIESA in a One-Pot Approach", *ACS Macro Lett.* 14 (2025), [10.1021/acsmacrolett.5c00108](https://doi.org/10.1021/acsmacrolett.5c00108), TOC graphic |
| [`walsh2020_fig1.jpg`](literature/walsh2020_fig1.jpg) | (a) earlier ways to shape a polymer's molecular-weight distribution; (b) draw the distribution you want, a computer-controlled flow reactor makes it | "Design → program → polymer", with a hand drawing the target (our v6); their reactor ran ROMP of a norbornene with Grubbs G3, among others | Walsh, Schinski, Schneider & Guironnet, "General route to design polymer molecular weight distributions through flow chemistry", *Nat. Commun.* 11, 3094 (2020), [10.1038/s41467-020-16874-6](https://doi.org/10.1038/s41467-020-16874-6), Fig. 1. (Their Fig. 2, the reactor with a hand-drawn design → flow-rate program → result, is reprinted from *Macromolecules* 2019 under ACS copyright, so it isn't copied here: [view it](https://www.nature.com/articles/s41467-020-16874-6/figures/2).) |
| [`marc2025_human_ai_levels_fig1.jpg`](literature/marc2025_human_ai_levels_fig1.jpg) | Six levels of a polymer lab, from "Level 0, manual lab" to "Level 5, AI scientist-guided SDL", each as a cartoon | The by-hand → automated transition, told as a ladder | Dadfar, Alemdag & Kabay, "The Alchemist, the Scientist, and the Robot: Exploring the Potential of Human-AI Symbiosis in Self-Driving Polymer Laboratories", *Macromol. Rapid Commun.* 46, e00380 (2025), [10.1002/marc.202500380](https://doi.org/10.1002/marc.202500380), Fig. 1 |
| [`marc2025_sdl_workflow_fig2.jpg`](literature/marc2025_sdl_workflow_fig2.jpg) | A self-driving polymer-synthesis loop with a person setting goals | How reviews draw the closed loop | same paper, Fig. 2 |
| [`szymanski2023_alab_fig1.jpg`](literature/szymanski2023_alab_fig1.jpg) | The A-Lab: computation → recipes → robotic synthesis, with **powder dosing** as its own station, and photos | Powder dosing named as a step of an autonomous lab | Szymanski et al., "An autonomous laboratory for the accelerated synthesis of novel materials", *Nature* 624, 86 (2023), [10.1038/s41586-023-06734-w](https://doi.org/10.1038/s41586-023-06734-w), Fig. 1 |

Licence for all eight: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (each article's own licence, checked in
Europe PMC). Copies are the PubMed Central web versions, except the two *Nature*-family figures, which are the
publisher's full-size images. They are here to discuss ideas; if one goes on the poster, it needs its credit line.

### Three more, found by the Edison literature search

Edison's search (query, answer and full record in
[`../../panels/edison/chem-motivation-figures/`](../../panels/edison/chem-motivation-figures)) ranked figures for how well
they would motivate this panel in five seconds. These three are open access; the copies are the figure images Edison cut
from the published PDFs, unchanged, each under its own licence (two of them non-commercial):

| File | What it shows | Why it's here | Source and licence |
|---|---|---|---|
| [`polymchem2014_automated_sequential_additions_scheme1.png`](literature/polymchem2014_automated_sequential_additions_scheme1.png) | An automated synthesizer adds one monomer after another to the same vial (BMA → MMA → DEGMA → BzMA), sampling at set times, to make ABCD and CBABC multiblocks in one pot | **The closest precedent for the doser** (Edison's first pick): scheduled, unattended additions to one vessel, drawn as a row of vials and arrows, much like our v2 | Haven, Guerrero-Sanchez, Keddie, Moad, Thang & Schubert, "One pot synthesis of higher order quasi-block copolymer libraries via sequential RAFT polymerization in an automated synthesizer", *Polym. Chem.* 5, 5236 (2014), [10.1039/C4PY00496E](https://doi.org/10.1039/C4PY00496E), Scheme 1. CC BY-NC 3.0 |
| [`natcommun2024_in_a_given_order_fig1.png`](literature/natcommun2024_in_a_given_order_fig1.png) | Three ways to grow a polymer on a protein; in (c), monomers added "in a given order" build a multiblock chain, and a checklist shows what each route achieves | Coloured beads and four words, "in a given order", say what our v1 and v3 say | Li et al., "Sequence-encoded bioactive protein-multiblock polymer conjugates via quantitative one-pot iterative living polymerization", *Nat. Commun.* 15 (2024), [10.1038/s41467-024-51122-1](https://doi.org/10.1038/s41467-024-51122-1), Fig. 1. CC BY-NC-ND 4.0 |
| [`angew2025_lessard_layered_resins_fig6.png`](literature/angew2025_lessard_layered_resins_fig6.png) | A polymerization front runs down a tube of three stacked norbornene-type resins in 85 s and leaves a material whose molecular weight steps from layer to layer | **From Philip's own group** (Lessard lab, University of Utah): programme the composition and you programme the polymer, here in frontal ROMP rather than in a flask | Stewart, Ivannikava, Massouh & Lessard, "Molecular weight control in frontal ring-opening metathesis polymerization", *Angew. Chem. Int. Ed.* (2025), [10.1002/anie.202510071](https://doi.org/10.1002/anie.202510071), Fig. 6. CC BY |

Edison found no Lessard-group paper on dosing monomers into a solution polymerization over hours; the group's published
work is on frontal ROMP. So the hourly dosing program is Philip's use case, not a published result, and the panel's
drawing stays labelled as idealized.

Edison's other top picks, not open access or with the licence unconfirmed, so linked only:

- Blosch, Scannelli, Alaboalirat & Matson, "Complex polymer architectures using ring-opening metathesis polymerization:
  synthesis, applications, and practical considerations", *Macromolecules* 55, 4200 (2022),
  [10.1021/acs.macromol.2c00338](https://doi.org/10.1021/acs.macromol.2c00338), Fig. 2: a living ROMP chain extended into
  di-, tri- and multiblocks, one monomer at a time (its second pick).
- Abolhasani & Kumacheva, "The rise of self-driving labs in chemical and materials sciences", *Nat. Synth.* 2, 483 (2023),
  [10.1038/s44160-022-00231-0](https://doi.org/10.1038/s44160-022-00231-0), Fig. 1: separate tasks at the bench, then
  the same work joined up by robots and planning software (its third pick).
- Tom et al. (Sterling is a co-author), "Self-driving laboratories for chemistry and materials science", *Chem. Rev.* 124,
  9633 (2024), [10.1021/acs.chemrev.4c00055](https://doi.org/10.1021/acs.chemrev.4c00055), Figs. 1 and 2 (CC BY-NC-ND 4.0):
  levels of autonomy, and lab hardware; the text says powders are harder to dispense than liquids.
- Seifrid et al., "Autonomous chemical experiments: challenges and perspectives on establishing a self-driving lab",
  *Acc. Chem. Res.* 55, 2454 (2022), [10.1021/acs.accounts.2c00220](https://doi.org/10.1021/acs.accounts.2c00220), Fig. 1:
  the design-make-test-analyse loop; the text calls dispensing solids a significant obstacle for robots.

### Worth a look, but not open access (links only)

- Lutz, Ouchi, Liu & Sawamoto, "Sequence-controlled polymers", *Science* 341, 1238149 (2013),
  [10.1126/science.1238149](https://doi.org/10.1126/science.1238149): the review that frames sequence like a protein's.
- Bates et al., "Multiblock polymers: panacea or Pandora's box?", *Science* 336, 434 (2012),
  [10.1126/science.1215368](https://doi.org/10.1126/science.1215368): why more blocks change properties.
- Gentekos, Sifri & Fors, "Controlling polymer properties through the shape of the molecular-weight distribution",
  *Nat. Rev. Mater.* 4, 761 (2019), [10.1038/s41578-019-0138-8](https://doi.org/10.1038/s41578-019-0138-8): metered
  addition over time as a design tool.
- Gody, Maschmeyer, Zetterlund & Perrier, "Rapid and quantitative one-pot synthesis of sequence-controlled polymers by
  radical polymerization", *Nat. Commun.* 4, 2505 (2013), [10.1038/ncomms3505](https://doi.org/10.1038/ncomms3505):
  iterative one-pot additions to a multiblock.
