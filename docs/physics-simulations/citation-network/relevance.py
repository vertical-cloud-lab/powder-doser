#!/usr/bin/env python3
"""Score every cited and citing work of El Kassem et al. (KONA 2021) for relevance to the doser project.

Score (1-5): 5 = a direct precedent or a method the paper has to engage with; 4 = needed for one part of our method;
3 = useful background for a section; 2 = generic background (cite only as standard); 1 = not relevant here.
Topics: doser (auger/feeder/dosing devices), screw (screw-conveyor mechanics), calib (DEM calibration method),
ident (identifiability, non-unique parameter sets), cohesion, rolling (rolling resistance or shape), test (bulk or
flow tests), speedup (coarse-graining, stiffness, GPU), stats (DoE or multivariate statistics), ml, contact, other.
Access: how the work was read for this ranking (see manifest.json and ../edison/).
Writes relevance.json and relevance_table.md from network.json plus the scores below.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
net = json.loads((HERE / "network.json").read_text())

FT_PI_DEC = "full text (Pi, 4 Dec)"
FT_PI_NOV = "full text (Pi, 23 Nov)"
FT_DISS = "full text of the same study (dissertation, Pi, 4 Dec)"
ABS = "abstract only"

# references, in the order of the KONA reference list: (score, topics, why, access)
REFS = {
    1: (3, "rolling", "Compares rolling-resistance models; KONA used EPSD2, our twin a constant-torque model, and the choice moves heap angle and packing", ABS),
    2: (3, "test", "Review of angle-of-repose methods and what sets the angle; reference for fixing one AoR method (#205 test 1, the stand being built)", ABS),
    3: (3, "speedup", "Coarse-graining scaling rules (KONA enlarged grains 6×); needed before fine AM powders are simulated with enlarged grains, which run 32 found risky at our 2.5-grain exit", ABS),
    4: (2, "speedup", "Thesis behind ref. 3", "–"),
    5: (1, "other", "High-shear granulator impeller design", "–"),
    6: (1, "other", "Cone penetration in crushable sand", ABS),
    7: (3, "screw", "Early DEM model of a screw feeder; drawdown depends on particle shape", "abstract only (no PDF; Edison q15 could not open it)"),
    8: (4, "calib, ident", "The standard calibration review: direct measurement against bulk calibration, non-unique parameter sets; frames the inference section", "not read: Elsevier not requested after its bot check, and Edison q14 could not open it (used Coetzee & Scheffler 2023 instead)"),
    9: (2, "contact", "Origin of DEM. The KONA reference list gives it a wrong DOI (a 1969 psychiatry paper)", "–"),
    10: (2, "calib", "Quartz sand calibrated on angle of repose and shear: a two-test calibration of a cohesionless material", ABS),
    11: (4, "doser", "The group's first auger-dosing DEM paper, on several pharmaceutical powders; its content is carried into the dissertation and the KONA paper", "not read: Wiley blocked the browser and Edison q14 could not open it; covered by the dissertation"),
    12: (5, "calib, cohesion", "Same DoE-and-regression calibration on a funnel AoR test for a free-flowing and a cohesive lactose, with SJKR cohesion (50 kJ/m³ for InhaLac 251): the group's only cohesive calibration", FT_PI_NOV),
    13: (1, "stats", "Design-of-experiments textbook", "–"),
    14: (4, "screw, doser", "How screw design (pitch, shaft, flights) sets hopper drawdown and feed; screw-face friction moves flow by up to 30 %; relevant to auger redesign (#204) and to why fill level matters", "Edison q15 read the 2009 conference version (the 2011 paper was not reachable)"),
    15: (1, "other", "Mesh generator", "–"),
    16: (2, "speedup", "GPU DEM (Blaze-DEM); matters only if the twin moves to a GPU for fine powders", "–"),
    17: (1, "other", "Hydraulic fracturing (self-citation)", ABS),
    18: (2, "contact", "Hertz contact", "–"),
    19: (2, "rolling", "Rolling resistance in DEM shear banding", "–"),
    20: (4, "calib, ident", "Calibration from bulk tests (rotating drum, confined compression) by DoE and a search, then validated on a footing test kept out of the fit (<10 % error): a held-out check, on beans", FT_PI_DEC),
    21: (3, "code", "LIGGGHTS, the code both KONA and our twin use", "–"),
    22: (4, "test", "Static and dynamic flow tests on the same powders; the reference for expecting only partial agreement between doser-inferred properties and held-out tests", "not read (Elsevier not requested after its bot check)"),
    23: (3, "test, rolling", "DEM against experiment for sandpiles of spheres; rolling friction is what reproduces the heap", "–"),
    24: (2, "test", "Shape factors of FCC catalyst powders", "–"),
    25: (4, "speedup", "How far particle stiffness can be lowered before bulk responses change. Citing works put the safe floor near 10⁷ Pa; our twin uses E = 2×10⁵ Pa, so a stiffness convergence check is owed", "Edison q15, from citing works (original not reachable)"),
    26: (4, "test", "Automated low-stress heap, drum, tapping and shear tests (GranuHeap, GranuDrum, GranuPack); the commercial analogues of #205's in-house tests", "not read (repository copy not reachable)"),
    27: (1, "other", "Material data (steel)", "–"),
    28: (1, "other", "Material data (glass)", "–"),
    29: (2, "calib", "Single-particle against bulk properties of a spray-dried powder", ABS),
    30: (3, "calib", "Sand-pile calibration transferred to rotating drums was 'not wholly successful' quantitatively; a warning for held-out checks", FT_PI_DEC),
    31: (2, "contact", "Mindlin tangential contact", "–"),
    32: (3, "screw", "DEM of solids inflow and conveying in single-screw extruders, against throughput", "–"),
    33: (1, "other", "Poroelasticity solver (self-citation)", "–"),
    34: (4, "screw", "DEM of a screw conveyor (38 mm, 600-1400 rpm, 30-70 % fill, 0-90° upward): flow falls about linearly with upward tilt to 60°, scales with fill, no single speed power law; DEM 16-24 % low at 30-60°", "Edison q15 read the full text"),
    35: (3, "screw", "DEM against laboratory screw-conveyor experiments", "abstract only (no PDF; Edison q15 could not open it)"),
    36: (2, "screw", "Screw conveyor-mixers", "–"),
    37: (1, "other", "Brittle fracture (self-citation)", ABS),
    38: (2, "calib", "Soil angle of repose by the lifting-cylinder method", ABS),
    39: (4, "screw", "Closed-form volumetric efficiency of enclosed screws ('vortex' motion): mass flow = bulk density × efficiency × area × pitch × speed; the screw model run 24 left out, and a candidate prior mean (with a clearance-leakage term added)", "Edison q15, equations from later reproductions (original not reachable)"),
    40: (5, "calib, cohesion, ident", "Cohesive calibration on the pull-up AoR test. The final cohesive angle was too variable to use (40-84° for wet sand), so they fit how the column bends and when it first collapses, with SJKR: sliding, rolling friction and cohesion energy chosen together; no uncertainty", "Edison q14 read the full text"),
    41: (5, "ident, calib", "Why one test admits many parameter sets (an isoline of sliding and rolling friction), and how a second test picks one; the same identifiability problem as the tilt sweep (run 29)", "Edison q14, from citing works (original not reachable)"),
    42: (3, "screw", "First 3D DEM of horizontal and vertical screw conveyors; flags the screw-casing clearance as important", "ASCE blocked the browser; Edison q15 from citing works"),
    43: (2, "rolling", "Particle shape in a high-shear mixer", "–"),
    44: (2, "stats", "Multivariate (PLS) design space for roller compaction: the toolbox the 2020 JDDST study used", "–"),
    45: (1, "stats", "Design-of-experiments web primer", "–"),
    46: (1, "stats", "D-optimal design (bachelor's thesis)", "–"),
    47: (1, "other", "Geogrid pull-out", "–"),
    48: (4, "rolling", "Rolling friction as a stand-in for particle shape, as in our twin and run 15, and where it stops working", "not read (Elsevier not requested after its bot check)"),
    49: (3, "test, calib", "DEM of the FT4 rheometer: static and rolling friction set the flow energy, cohesion matters too; for an FT4 held-out check", ABS),
    50: (3, "calib, stats", "Statistical sensitivity of bulk outputs to DEM inputs", "abstract only (its DOI redirected to ScienceDirect, which showed its bot check)"),
    51: (2, "test", "Overview of pharmaceutical powder flow properties. The KONA reference list gives it a wrong DOI (a urology paper)", "–"),
    52: (3, "test, rolling", "Angle of repose of spheres against sliding and rolling friction, size and container width; a check on run 32's DEM AoR path", "Edison q15, qualitative only (original not reachable)"),
    53: (2, "other", "Review of DEM theory", ABS),
    54: (2, "other", "Review of DEM applications", "–"),
}

CITING = {
    "10.1016/j.jddst.2020.101950": (5, "doser, stats", "10 powders, 30 attributes measured on the same lots, 72 dosing runs, PCA and regression; the closest precedent for runs 32-34. Predicting a new powder from its attributes 'did not work well' with 10 powders", FT_DISS),
    "10.1016/j.powtec.2020.10.067": (4, "calib, ml", "Multi-objective reinforcement learning on static and dynamic AoR, pretrained on 10,648 proxy simulations, then 7-13 DEM runs per new material; a draw-down test held out of the fit transferred well. Amortised calibration across materials, as our emulator aims to do, but a point estimate without uncertainty", "Edison q14 read the author's thesis (2023), chapter 5"),
    "10.1002/nag.3196": (1, "other", "Neural-network poromechanics (cites the group's DEM)", ABS),
    "10.1080/10837450.2021.1901915": (4, "doser", "Vertical loss-in-weight auger feeder for cohesive powders; 5 powders incl. magnesium stearate and micronised paracetamol; feed rate falls as the bed empties; future work: closed-loop speed control, container exchange", FT_PI_DEC),
    "10.2320/matertrans.m-m2021806": (4, "doser, calib", "Calibrates DEM from a vibration feeder's own response by a genetic algorithm, with run time as a second objective; e-waste items, not powders", FT_PI_NOV),
    "10.1016/j.powtec.2021.01.029": (3, "calib, ml, speedup", "A neural network maps dynamic AoR and void fraction to friction for coarse-grained complex shapes, checked on a static AoR left out of training", ABS),
    "10.3390/min11090978": (1, "other", "Ore sampler DEM", ABS),
    "10.11606/d.3.2022.tde-31102022-112806": (1, "other", "Ore sampler DEM (thesis)", ABS),
    "10.14356/kona.2024017": (2, "other", "Review of DEM of segregation", ABS),
    "10.1002/9783527835935.ch7": (2, "doser, calib", "Book chapter on DEM of pharmaceutical powder handling, including calibration", ABS),
    "10.14356/kona.2024016": (2, "calib", "DoE on DEM inputs in a rotating disc; wall friction dominates", ABS),
    "10.21660/2023.106.g12219": (2, "calib", "Granular avalanches, calibrated on velocity as well as deposit", ABS),
    "10.3390/min13111460": (1, "other", "Ore sampler DEM", ABS),
    "10.1016/j.powtec.2024.120413": (2, "doser", "Stirrer and mixer design for pharmaceutical powders (Salloum, Brinz)", ABS),
    "10.1063/5.0255757": (2, "doser", "Analytical model of a vibrating sieve dispenser for fine powders", "AIP blocked the browser; abstract"),
    "10.1016/j.autcon.2024.105617": (1, "other", "Lunar regolith bucket drum", "–"),
    "10.1016/j.powtec.2025.121261": (2, "doser", "Mixing in a capsule filler's powder chamber (Gallego, Salloum, Brinz)", "–"),
    "10.3390/polym17202748": (3, "calib", "LDPE pellets calibrated on four tests with a genetic algorithm and speed-ups", FT_PI_NOV),
    "10.54097/wvbec931": (2, "screw", "DEM of a vertical fine screw for TiO2, lime and fertiliser; recommends 60-120 rpm for small screws", "abstract (no PDF link on the page)"),
    "10.1016/j.apt.2025.105162": (1, "other", "Vacuum rotary kiln geometry", "–"),
    "10.1016/j.partic.2026.07.019": (3, "calib", "Polyhedral pharmaceutical granules, multi-response optimisation with validation", "abstract only (Elsevier not requested after its bot check; Edison q14 could not open it)"),
    "10.3390/pr14233910": (2, "calib", "Bibliometric review of DEM parameters for agricultural materials; notes ML-assisted calibration is growing (cites KONA; new since 23 Nov)", ABS),
}
NEW_CITING = {"10.3390/pr14233910": dict(year=2026, title="Discrete Element Method for Agricultural Particulate Systems: A Bibliometric and Critical Review of Modelling Parameters",
                                         venue="Processes", authors=["Maria Tănase", "Daniela-Andreea Zamfir", "Sorin Ștefan Biriș", "Atanas Zdravkov Atanasov"])}


SURNAMES = {"Bilal El Kassem": "El Kassem B.", "Carlos Joshua García Montagut": "García Montagut C.J.",
            "Marcos I. Díaz Muñoz": "Díaz Muñoz M.I."}


def cited_name(full: str) -> str:
    """'Jun Katagiri' -> 'Katagiri J.', in the style of the KONA reference list."""
    if full in SURNAMES:
        return SURNAMES[full]
    *given, last = full.split()
    return last + " " + "".join(g[0] + "." for g in given)


def short_ref(r: dict) -> tuple[str, str, int | None]:
    u = r.get("unstructured") or ""
    first = u.split(",")[0].strip() if u else ""
    title = r.get("title") or u
    year = r.get("year")
    if year is None and (m := re.search(r"\((\d{4})\)\.?$", u)):
        year = int(m.group(1))
    return first, title, year


rows = []
for i, r in enumerate(net["references"], start=1):
    sc, top, why, acc = REFS[i]
    first, title, year = short_ref(r)
    doi = r.get("doi")
    if i == 9:
        doi = "10.1680/geot.1979.29.1.47"
    if i == 51:
        doi = None
    url = None
    if i == 20:  # thesis without a DOI; open access in Edinburgh's repository
        title, url = "Calibration of DEM models for granular materials using bulk physical tests (PhD thesis, University of Edinburgh)", "https://era.ed.ac.uk/handle/1842/4655"
    rows.append(dict(role="cited", n=i, year=year, first_author=first, title=title, doi=doi, url=url, score=sc, topics=top, why=why, access=acc))
cit = {c["doi"].lower(): c for c in net["citing"]}
cit.update({k: v for k, v in NEW_CITING.items()})
for doi, (sc, top, why, acc) in CITING.items():
    c = cit[doi]
    au = c.get("authors") or []
    first = cited_name(au[0]) if au else ""
    rows.append(dict(role="citing", n=None, year=c.get("year"), first_author=first, title=c.get("title"), doi=doi, score=sc,
                     topics=top, why=why, access=acc))
assert len(REFS) == 54 and len(CITING) == 22

rows.sort(key=lambda x: (-x["score"], x["role"], -(x["year"] or 0)))
(HERE / "relevance.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
L = ["# Every cited and citing work of El Kassem et al. (KONA 2021), scored for relevance", "",
     "Generated by [`relevance.py`](relevance.py); the reasoning is in [`RELEVANCE.md`](RELEVANCE.md). Score 5: a direct "
     "precedent or a method the paper must engage with; 4: needed for one part of our method; 3: useful background; "
     "2: generic background; 1: not relevant here. *Cited* = in KONA's reference list (number as there); *citing* = "
     "cites KONA.", "",
     "| score | role | year | first author | title | topics | why it matters (or not) | how it was read |",
     "|---|---|---|---|---|---|---|---|"]
for x in rows:
    t = x["title"].replace("|", "/")
    link = f"[{t}](https://doi.org/{x['doi']})" if x["doi"] else (f"[{t}]({x['url']})" if x.get("url") else t)
    role = f"cited ({x['n']})" if x["role"] == "cited" else "citing"
    L.append(f"| {x['score']} | {role} | {x['year'] or ''} | {x['first_author']} | {link} | {x['topics']} | {x['why']} | {x['access']} |")
(HERE / "relevance_table.md").write_text("\n".join(L) + "\n")
from collections import Counter
print(Counter(x["score"] for x in rows), len(rows))
