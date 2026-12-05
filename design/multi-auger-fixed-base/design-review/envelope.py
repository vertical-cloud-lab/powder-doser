"""The station's envelope, for the glovebox question in README.md (issue #228).

Reads Ethan's assembly as the Onshape API returned it on 4 Dec, the leg unit's STL export
(../leg-unit/leg_unit_onshape.stl: head, tube and foot in the leg frame, the tube drawn at one
setting) and #204's stand study (../stands.json), and writes envelope.json. No CAD packages, no
Onshape calls: python envelope.py
"""
import json
import math
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSEMBLY = HERE / "assembly_definition_2026-12-04.json"
LEG_STL = HERE.parent / "leg-unit" / "leg_unit_onshape.stl"
STANDS = HERE.parent / "stands.json"

# MBraun's UNILAB datasheet (a copy hosted by DePaul University), as one example of a lab glovebox:
# https://condor.depaul.edu/jmaresh/instruments/Instruments/Glove%20Box/Unilab.pdf
UNILAB = {
    "inside_mm": {"width": [1200, 1950], "height": 920, "depth": 780},
    "main_antechamber_mm": {"diameter": 390, "length": 600},
    "glove_port_diameter_mm": 220,
    "source": "https://condor.depaul.edu/jmaresh/instruments/Instruments/Glove%20Box/Unilab.pdf",
}


def stl_vertices(path):
    data = path.read_bytes()
    if data[:5] == b"solid" and b"facet" in data[:400]:
        return [tuple(map(float, ln.split()[1:4])) for ln in data.decode(errors="ignore").splitlines()
                if ln.strip().startswith("vertex")]
    n = struct.unpack("<I", data[80:84])[0]
    out = []
    for i in range(n):
        f = struct.unpack("<12fH", data[84 + 50 * i: 134 + 50 * i])
        out += [f[3:6], f[6:9], f[9:12]]
    return out


def main():
    asm = json.loads(ASSEMBLY.read_text())
    names = {i["id"]: i["name"] for i in asm["rootAssembly"]["instances"]}
    occ = {names[o["path"][0]]: o["transform"] for o in asm["rootAssembly"]["occurrences"] if len(o["path"]) == 1}

    legs = stl_vertices(LEG_STL)
    drawn_setting = -min(v[2] for v in legs)  # the foot's underside, below the shelf's underside, as drawn

    # Each leg head is placed by a rotation about z; its tube and foot sit lower by however far the
    # telescoping tube is pulled out relative to the drawing.
    pts, settings = [], []
    for k in (1, 2, 3):
        h, t = occ[f"Leg head <{k}>"], occ[f"Leg tube <{k}>"]
        assert abs(h[10] - 1) < 1e-6 and abs(t[10] - 1) < 1e-6, "expected rotations about z only"
        settings.append(drawn_setting + (h[11] - t[11]) * 1000)
        for x, y, _ in legs:
            pts.append((h[0] * x + h[1] * y, h[4] * x + h[5] * y))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    r_max = max(math.hypot(*p) for p in pts)

    # How far the auger caps are from a glovebox's front wall, with the station pushed against it, facing
    # either way along y (one leg towards you, or two). Cap origins as drawn, at the assembly's 19.1 deg.
    caps_y = [occ[f"auger_cap <{k}>"][7] * 1000 for k in (1, 2, 3)]
    far_cap = {"two_legs_in_front": round(max(c - min(ys) for c in caps_y)),
               "one_leg_in_front": round(max(max(ys) - c for c in caps_y))}

    stands = json.loads(STANDS.read_text())
    s1 = stands["S1"]
    top_90 = s1["overall_height_mm"]["at_90"] - s1["height_mm"]  # auger caps above the shelf's underside, a module at 90 deg
    top_0 = s1["overall_height_mm"]["at_0"] - s1["height_mm"]

    setting = round(settings[0], 1)
    out = {
        "leg_setting_mm": {
            "drawn_in_stl": round(drawn_setting, 1),
            "in_assembly_2026-12-04": [round(s, 1) for s in settings],
            "range": [310, 400],
            "note": "the shelf's underside above the bench; 10 mm steps (../README.md, leg unit)",
        },
        "plan_mm": {
            "feet_circle_diameter": round(2 * r_max, 1),
            "box_in_assembly_frame": [round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1)],
            "far_cap_from_front_wall": far_cap,
        },
        "height_mm": {
            "caps_above_shelf_underside_at_90": top_90,
            "caps_above_shelf_underside_at_0": top_0,
            "overall_at_90_as_set": round(setting + top_90),
            "overall_at_0_as_set": round(setting + top_0),
            "overall_at_90_range": [310 + top_90, 400 + top_90],
            "source": "../stands.json (#204's stand study, same modules and hinge height)",
        },
        "largest_pieces_mm": {
            "base": "320.5 x 280.2 x 52.25 (../README.md)",
            "leg_head": "281.8 x 226.1 x 64 (../leg_unit.json)",
            "leg_tube": "20 x 20 x 280",
            "hr250az_balance": "198 x 294 x 315 (A&D)",
        },
        "example_glovebox_unilab": UNILAB,
    }
    (HERE / "envelope.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
