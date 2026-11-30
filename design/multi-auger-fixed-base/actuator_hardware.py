"""Hardware and the P16 U-bracket for the tri-star's actuators (issue #204, 30 Nov), as CadQuery solids.

Each part is built in its own mate frame, the frame its Onshape mate connector uses (onshape_actuators.py):

  * clevis pin, at the clevis block: origin on the pin axis midway between the lugs, +Z along the pin
    (head on the -Z side).  The lugs are 14.5 mm over both, so the head sits at Z = -7.25 and the nut at +7.25.
  * rear pin, at the U-bracket: origin on the bracket's pin axis midway between its cheeks, +Z along the pin.
    The bracket is 11.5 mm outside, so the head sits at Z = -5.75 and the nut at +5.75.
  * bracket screw, at the leg head's tab: origin at the centre of the bracket's base underside (the pocket
    floor), +Z up into the bracket.  Head on the base sheet (Z = 1.2), nut in the tab's trap (Z = -6.8 to -4.4).

Sizes: ISO 4762 (M4 x 20 socket head), DIN 985 (M4 nyloc), ISO 7380 (M3 x 12 button head), ISO 4032 (M3 nut),
ASME B18.6.3 (#8-32 x 5/8 in pan head), #8-32 nylon-insert lock nut (11/32 in across flats).  The U-bracket is
Actuonix's P16 bracket as l4_details.json gives it: 11.5 outside, 9.1 inside, 7.5 wide, 1.2 sheet, pin 9.1
above its base, dia 4.25 holes.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
UB = json.loads((HERE / "l4_details.json").read_text())["bracket"]["u_bracket"]
OVER_LUGS = 14.5            # clevis block: 2 x 4 mm lugs + 6.5 mm gap
TAB_BELOW_POCKET = 7.0      # leg head: 8 mm tab, 1 mm pocket
TRAP_DEPTH = 2.6            # M3 nut trap under the tab


def _cyl(d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(d / 2).extrude(z1 - z0)


def _hex(af, z0, z1, hole=None):
    w = cq.Workplane("XY").workplane(offset=z0).polygon(6, af / math.cos(math.radians(30))).extrude(z1 - z0)
    if hole:
        w = w.cut(_cyl(hole, z0 - 1, z1 + 1))
    return w


def socket_head(d, L, head_d, head_h, key_af, z_under):
    """Head on the -Z side of z_under, shank toward +Z."""
    head = _cyl(head_d, z_under - head_h, z_under).edges("<Z").chamfer(0.3)
    sock = cq.Workplane("XY").workplane(offset=z_under - head_h - 0.01).polygon(6, key_af / math.cos(math.radians(30))).extrude(0.6 * head_h)
    return head.cut(sock).union(_cyl(d, z_under, z_under + L).faces(">Z").chamfer(0.3))


def pan_head(d, L, head_d, head_h, z_under):
    head = _cyl(head_d, z_under - head_h, z_under).edges("<Z").chamfer(0.6)   # a fillet here made Onshape drop the part
    slot = (cq.Workplane("XY").workplane(offset=z_under - head_h - 0.01).rect(head_d * 0.62, 0.9).extrude(1.0)
            .union(cq.Workplane("XY").workplane(offset=z_under - head_h - 0.01).rect(0.9, head_d * 0.62).extrude(1.0)))
    return head.cut(slot).union(_cyl(d, z_under, z_under + L).faces(">Z").chamfer(0.3))


def button_head_down(d, L, head_d, head_h, z_under):
    """Head on the +Z side of z_under, shank toward -Z (the bracket screw goes in from inside the U)."""
    head = _cyl(head_d, z_under, z_under + head_h).edges(">Z").fillet(head_h * 0.6)
    sock = cq.Workplane("XY").workplane(offset=z_under + head_h - 0.9).polygon(6, 2.0 / math.cos(math.radians(30))).extrude(1.0)
    return head.cut(sock).union(_cyl(d, z_under - L, z_under).faces("<Z").chamfer(0.25))


def nyloc(af, d, m_metal, m_total, z0):
    metal = _hex(af, z0, z0 + m_metal, hole=d * 0.85).edges(">Z or <Z").chamfer(0.3)
    ring = _cyl(af * 0.92, z0 + m_metal, z0 + m_total).cut(_cyl(d * 0.85, z0, z0 + m_total + 1)).edges(">Z").fillet(0.5)
    return metal.union(ring)


def u_bracket():
    """Frame: origin at the pin centre, +X along the pin, +Z from the base up to the pin."""
    o, i, w, h, t, hole = UB["outside"], UB["inside"], UB["width"], UB["pin_above_base"], UB["sheet"], UB["hole"]
    side = (cq.Workplane("YZ").moveTo(-w / 2, -h).lineTo(w / 2, -h).lineTo(w / 2, 0)
            .threePointArc((0, w / 2), (-w / 2, 0)).close().extrude(o / 2, both=True))
    inner = cq.Workplane("YZ").center(0, (-h + t + w) / 2).rect(w + 2, (h - t) + w).extrude(i / 2, both=True)
    b = side.cut(inner)
    b = b.cut(cq.Workplane("YZ").circle(hole / 2).extrude(o, both=True))
    b = b.cut(_cyl(UB["base_hole"], -h - 1, -h + t + 1))
    return b


def parts():
    """(name, solid, colour, frame) for every hardware part; frame is the mate frame it is drawn in."""
    steel, black, nylon, zinc = (0.72, 0.73, 0.75), (0.16, 0.16, 0.17), (0.93, 0.92, 0.86), (0.80, 0.80, 0.76)
    c = OVER_LUGS / 2
    r = UB["outside"] / 2
    t = UB["sheet"]
    return [
        ("M4 x 20 socket head screw", socket_head(4.0, 20.0, 7.0, 4.0, 3.0, -c), black, "clevis pin"),
        ("M4 nyloc nut", nyloc(7.0, 4.0, 3.2, 5.0, c), zinc, "clevis pin"),
        ("8-32 x 5-8 pan head screw", pan_head(4.166, 15.875, 7.9, 2.4, -r), zinc, "rear pin"),
        ("8-32 lock nut", nyloc(8.73, 4.166, 4.0, 6.35, r), zinc, "rear pin"),
        ("M3 x 12 button head screw", button_head_down(3.0, 12.0, 5.7, 1.65, t), black, "bracket screw"),
        ("M3 hex nut", _hex(5.5, -TAB_BELOW_POCKET + TRAP_DEPTH - 2.4, -TAB_BELOW_POCKET + TRAP_DEPTH, hole=2.55)
         .edges(">Z or <Z").chamfer(0.25), steel, "bracket screw"),
    ]


SPACING = 25.0              # the parts sit 25 mm apart along X in the Onshape Part Studio


def export(out_dir: Path):
    out_dir.mkdir(exist_ok=True)
    asm = cq.Assembly(name="Actuator hardware")
    info = []
    for k, (name, w, col, frame) in enumerate(parts()):
        asm.add(w.translate((k * SPACING, 0, 0)), name=name, color=cq.Color(*col))
        bb = w.val().BoundingBox()
        info.append(dict(name=name, frame=frame, offset_x=k * SPACING, colour=col,
                         z=[round(bb.zmin, 3), round(bb.zmax, 3)], volume_mm3=round(w.val().Volume(), 2)))
    asm.export(str(out_dir / "actuator_hardware.step"))
    one = cq.Assembly(name="8-32 pan head screw")        # re-imported on its own: the first import dropped it (30 Nov)
    for k, (name, w, col, frame) in enumerate(parts()):
        if name.startswith("8-32 x"):
            one.add(w.translate((k * SPACING, 0, 0)), name=name, color=cq.Color(*col))
    one.export(str(out_dir / "actuator_hardware_8-32_screw.step"))
    ub = u_bracket()
    cq.exporters.export(ub, str(out_dir / "p16_u_bracket.step"))
    bb = ub.val().BoundingBox()
    info.append(dict(name="P16 U-bracket", frame="pin centre, +Z toward the pin from the base", volume_mm3=round(ub.val().Volume(), 2),
                     box=[round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]))
    return info


if __name__ == "__main__":
    print(json.dumps(export(HERE / "actuator-assembly"), indent=1))
