"""The Adafruit 412 tap solenoid, drawn from Adafruit's own drawing (issue #204, 1 Dec 2026).

Ethan asked for the solenoid on the poster render to look like the real part, spring included.  Adafruit's
drawing for #412 (hardware/vendor-files/adafruit-412-jf-0530b-solenoid/datasheets/412_C514-B_diagram.pdf) is the
manufacturer's TAU0730TM-14 open-frame push solenoid: 12 V, 40 ohm, 4.9 mm stroke, red and black 24 AWG leads.
Its sizes (mm), as drawn in the energised state:

  frame      a U of 1.5 mm steel, 17 across the two walls (+0.25/-0.10) x 14 deep x 29.7 long; one wall carries two
             ears with slotted holes, 18.2 apart across the frame and 16 apart along it (8 and 24 from the push end)
  coil       red, about 12 across, between two bobbin flanges; open on both sides of the frame
  plunger    the armature, 6.9 across, comes out of the spring end; an E-clip (for a 5 mm groove) on it holds the
             return spring (0.44 mm wire, 11.6 mm free) against the frame; a 3 mm push rod comes out of the other
             end with a brass cap, 5 across and 10 long, screwed on
  lengths    51.9 overall when energised; the cap ends 15.4 beyond the frame, 4.9 of it stroke

Drawn here at rest (not energised): the spring has pushed the plunger 4.9 mm back, so the cap sits against the
frame's push end and the spring is 8.8 mm long.

Local frame: origin on the plunger axis at the frame's push-end face; +z toward the spring end; the eared wall
at +x (its outer face at x = 8.5); the ears at (y +9.1, z 8) and (y -9.1, z 24), so the leads (on the +y side)
come out over the near ear.

TO_PR170 puts it on #203's tap bracket in PR #170's frame (tap-bracket/tap-bracket-pr170.step): the eared wall
flat on the bracket's side plate (y = 98.19), the ears' holes on the bracket's (x 33.23 / 49.23, z 51.80 / 33.60),
and the push end's 0.5 mm boss on the bracket's front wall (x = 24.75).  That puts the plunger axis 8.5 mm from
the side plate (y = 89.69); Ethan's simplified solenoid, which the bracket was drawn round, has it 7.0 mm away.
"""
from __future__ import annotations

import math

import numpy as np

# sizes (mm) from Adafruit's drawing
W, D, L = 17.0, 14.0, 29.7          # frame: across the walls, deep, long
T = 1.5                              # sheet
EARS = ((9.1, 8.0), (-9.1, 24.0))    # (y, z) of the ear holes, on the +x wall
EAR_R = 4.2
COIL_D = 12.0
ARM_D = 6.9                          # armature (plunger)
ROD_D = 3.0                          # push rod
CAP_D, CAP_L = 5.0, 10.0             # brass cap
STROKE = 4.9
BOSS_D, BOSS_H = 4.6, 0.5            # the push end's boss ("Max 0.5")
SPRING_WIRE, SPRING_MEAN_D, SPRING_TURNS = 0.44, 8.4, 8.0
ECLIP_OD, ECLIP_ID, ECLIP_T = 11.0, 5.0, 0.7
LEAD_D = 1.1

# energised positions (drawing) and the rest offset
ENERGISED = dict(cap_end=-15.4, head_top=36.5, eclip=(33.6, 34.3), arm_bottom=10.0)
REST = STROKE                        # everything on the plunger moves +4.9 in z at rest

# colours (0-1 RGB) and whether each piece is metal
STYLE = {
    "frame": ((0.80, 0.81, 0.83), True),
    "bobbin": ((0.92, 0.91, 0.87), False),
    "coil": ((0.70, 0.11, 0.10), False),
    "armature": ((0.88, 0.89, 0.90), True),
    "push_rod": ((0.86, 0.87, 0.88), True),
    "cap": ((0.80, 0.65, 0.30), True),
    "eclip": ((0.12, 0.12, 0.13), True),
    "spring": ((0.83, 0.84, 0.86), True),
    "lead_red": ((0.78, 0.09, 0.07), False),
    "lead_black": ((0.09, 0.09, 0.10), False),
    "ear_screw": ((0.17, 0.17, 0.18), True),
    "ear_nut": ((0.74, 0.75, 0.77), True),
}
PLATE_T = 1.21                       # #203's side plate, which the ears screw to (y 98.19-99.40 in PR #170's frame)

# local -> PR #170 frame (see the docstring)
TO_PR170 = np.array([[0.0, 0.0, 1.0, 25.25],
                     [1.0, 0.0, 0.0, 98.19 - W / 2],
                     [0.0, 1.0, 0.0, 42.70],
                     [0.0, 0.0, 0.0, 1.0]])


# --------------------------------------------------------------------------- #
# solids (CadQuery)
# --------------------------------------------------------------------------- #
def _cyl(d, z0, z1, x=0.0, y=0.0):
    import cadquery as cq
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def frame_solid():
    """The U (push-end plate and two walls) with the eared wall, the spring-end plate and the push-end boss."""
    import cadquery as cq
    # U: profile in the x-z plane, extruded 14 deep (y)
    outer = (cq.Workplane("XZ").center(0, L / 2).rect(W, L).extrude(D / 2, both=True)
             .edges("|Y and <Z").fillet(2.0))
    inner = cq.Workplane("XZ").center(0, (L + T) / 2 + 0.01).rect(W - 2 * T, L - T + 0.02).extrude(D, both=True)
    u = outer.cut(inner)
    # ears on the +x wall: a tongue out to each hole and a round lobe, with a slotted hole
    for y, z in EARS:
        s = math.copysign(1.0, y)
        tongue = (cq.Workplane("YZ").workplane(offset=W / 2 - T)
                  .center((D / 2 + abs(y)) / 2 * s, z).rect(abs(y) - D / 2 + 0.6, 2 * EAR_R).extrude(T))
        lobe = cq.Workplane("YZ").workplane(offset=W / 2 - T).center(y, z).circle(EAR_R).extrude(T)
        u = u.union(tongue).union(lobe)
        slot = (cq.Workplane("YZ").workplane(offset=W / 2 - T - 1).center(y, z)
                .slot2D(4.4, 3.2, angle=90).extrude(T + 2))
        u = u.cut(slot)
    # spring-end plate between the walls, with the rivet tabs of the walls poking through it
    top = cq.Workplane("XY").workplane(offset=L - T).rect(W - 2 * T, D).extrude(T)
    top = top.cut(_cyl(ARM_D + 0.5, L - T - 1, L + 1))
    u = u.union(top)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tab = (cq.Workplane("XY").workplane(offset=L).center(sx * (W / 2 - T / 2), sy * 3.6)
                   .rect(T, 2.6).extrude(0.8))
            u = u.union(tab)
    # push-end hole and boss
    u = u.cut(_cyl(ROD_D + 0.4, -1, T + 1))
    boss = _cyl(BOSS_D, -BOSS_H, 0.0).cut(_cyl(ROD_D + 0.4, -1, 1))
    return u.union(boss)


def bobbin_solid():
    flange = lambda z0, z1: _cyl(COIL_D + 0.6, z0, z1).cut(_cyl(ARM_D + 0.5, z0 - 1, z1 + 1))  # noqa: E731
    return flange(T, T + 0.6).union(flange(L - T - 1.3, L - T))


def coil_solid():
    return _cyl(COIL_D, T + 0.6, L - T - 1.3).cut(_cyl(ARM_D + 0.5, 0, L))


def armature_solid(z_shift):
    """The armature: from inside the coil out through the spring end; the E-clip groove and a tapped hole on top."""
    import cadquery as cq
    z0, z1 = ENERGISED["arm_bottom"] + z_shift, ENERGISED["head_top"] + z_shift
    a = _cyl(ARM_D, z0, z1).faces(">Z").chamfer(0.4)
    g0, g1 = ENERGISED["eclip"][0] + z_shift - 0.05, ENERGISED["eclip"][1] + z_shift + 0.05
    groove = _cyl(ARM_D + 1, g0, g1).cut(_cyl(5.0, g0 - 1, g1 + 1))
    a = a.cut(groove)
    a = a.cut(cq.Workplane("XY").workplane(offset=z1 - 5.0).circle(1.25).extrude(5.1))       # M3 tapped hole
    return a


def push_rod_solid(z_shift):
    cap_top = ENERGISED["cap_end"] + CAP_L + z_shift
    return _cyl(ROD_D, cap_top - 6.0, ENERGISED["arm_bottom"] + z_shift + 4.0)


def cap_solid(z_shift):
    z0 = ENERGISED["cap_end"] + z_shift
    return _cyl(CAP_D, z0, z0 + CAP_L).edges().chamfer(0.35)


def eclip_solid(z_shift):
    """DIN 6799 for a 5 mm groove, simplified: a flat ring (11 across, 5 inside) open on the -y side, with two
    notches that give it its E shape."""
    import cadquery as cq
    z0, z1 = ENERGISED["eclip"][0] + z_shift, ENERGISED["eclip"][1] + z_shift
    ring = _cyl(ECLIP_OD, z0, z1).cut(_cyl(ECLIP_ID, z0 - 1, z1 + 1))
    box = lambda cx, cy, w, h: (cq.Workplane("XY").workplane(offset=z0 - 1).center(cx, cy)  # noqa: E731
                                .rect(w, h).extrude(z1 - z0 + 2))
    ring = ring.cut(box(0.0, -ECLIP_OD / 4 - 0.5, ECLIP_ID - 0.6, ECLIP_OD / 2 + 1))      # the opening
    for sx in (-1, 1):                                                                 # the E's notches
        ring = ring.cut(_cyl(1.6, z0 - 1, z1 + 1, sx * (ECLIP_ID / 2 + 0.55), 1.2))
    return ring


# --------------------------------------------------------------------------- #
# meshes (trimesh) for the spring and the leads: tubes along a centre line
# --------------------------------------------------------------------------- #
def tube_mesh(path, d, sides=14):
    """A round tube of diameter d along the polyline `path` (N x 3), with flat end caps."""
    import trimesh
    P = np.asarray(path, float)
    n = len(P)
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    # parallel-transport frame
    ref = np.array([0.0, 0.0, 1.0]) if abs(t[0][2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    nrm = np.cross(t[0], ref)
    nrm /= np.linalg.norm(nrm)
    N = [nrm]
    for i in range(1, n):
        v = N[-1] - (N[-1] @ t[i]) * t[i]
        N.append(v / np.linalg.norm(v))
    N = np.array(N)
    B = np.cross(t, N)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = (np.cos(ang)[None, :, None] * N[:, None, :] + np.sin(ang)[None, :, None] * B[:, None, :]) * d / 2
    V = (P[:, None, :] + ring).reshape(-1, 3)
    F = []
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            c, e = a + sides, b + sides
            F += [[a, b, e], [a, e, c]]
    c0, c1 = len(V), len(V) + 1
    V = np.vstack([V, P[0], P[-1]])
    for j in range(sides):
        F.append([c0, (j + 1) % sides, j])
        k = (n - 1) * sides
        F.append([c1, k + j, k + (j + 1) % sides])
    m = trimesh.Trimesh(V, np.array(F), process=True)
    m.fix_normals()
    return m


def spring_path(z0, z1, turns=SPRING_TURNS, mean_d=SPRING_MEAN_D, wire=SPRING_WIRE, closed=1.0, pts_per_turn=48):
    """A compression spring's centre line from z0 to z1: `closed` turns at each end at the wire's pitch (ground
    ends), the active turns between them at an even pitch."""
    active = turns - 2 * closed
    th = np.linspace(0.0, turns * 2 * np.pi, int(turns * pts_per_turn) + 1)
    u = th / (2 * np.pi)
    z_lo, z_hi = z0 + wire / 2, z1 - wire / 2
    p_closed = wire
    p_active = (z_hi - z_lo - 2 * closed * p_closed) / active
    z = np.where(u < closed, z_lo + u * p_closed,
                 np.where(u > turns - closed, z_hi - (turns - u) * p_closed,
                          z_lo + closed * p_closed + (u - closed) * p_active))
    r = mean_d / 2
    return np.c_[r * np.cos(th), r * np.sin(th), z]


def lead_path(x):
    """A lead: out of the coil on the +y side, along it, out past the spring end and up."""
    from scipy.interpolate import splev, splprep
    y0 = COIL_D / 2 + LEAD_D / 2 + 0.05
    ctrl = np.array([[x, COIL_D / 2 - 0.5, 11.0], [x, y0, 12.5], [x, y0, 20.0], [x, y0, 31.0],
                     [x, y0 + 0.8, 35.0], [x, y0 + 3.5, 38.5], [x, y0 + 8.0, 41.0], [x, y0 + 14.0, 42.5]])
    tck, _ = splprep(ctrl.T, s=0, k=3)
    return np.array(splev(np.linspace(0, 1, 160), tck)).T


# --------------------------------------------------------------------------- #
# the whole solenoid
# --------------------------------------------------------------------------- #
def pieces(energised=False):
    """[(name, trimesh, colour, metal)] in the local frame."""
    import render_actuators as RA
    zs = 0.0 if energised else REST
    tag = "e" if energised else "r"
    solids = [("frame", frame_solid()), ("bobbin", bobbin_solid()), ("coil", coil_solid()),
              ("armature", armature_solid(zs)), ("push_rod", push_rod_solid(zs)), ("cap", cap_solid(zs)),
              ("eclip", eclip_solid(zs))]
    out = []
    for name, s in solids:
        m = RA.tess(s, 0.02, 0.15, f"sol412:{name}:{tag}")
        out.append((name, m) + STYLE[name])
    z_spring_top = ENERGISED["eclip"][0] + zs
    out.append(("spring", tube_mesh(spring_path(L, z_spring_top), SPRING_WIRE, 10)) + STYLE["spring"])
    # 2 x M3 x 6 socket head through the bracket's side plate (outer face 1.21 beyond the ear) and an ear each,
    # with an M3 nut on the ear's inner face (the ears stand clear of the frame, so the nuts do too)
    scr = RA.tess(RA.shcs(3.0, 6.0, 5.5, 3.0, 2.5), 0.03, 0.2, "sol412:m3x6")
    nut = RA.tess(RA._hex(5.5, 0, 2.4, 2.55), 0.03, 0.2, "sol412:m3n")
    for y, z in EARS:
        out.append(("ear_screw", RA.world_mesh(dict(mesh=scr, M=RA.frame((W / 2 + PLATE_T, y, z), (0, 0, 1),
                                                                        (1, 0, 0))))) + STYLE["ear_screw"])
        out.append(("ear_nut", RA.world_mesh(dict(mesh=nut, M=RA.frame((W / 2 - T, y, z), (0, 0, 1),
                                                                      (-1, 0, 0))))) + STYLE["ear_nut"])
    out.append(("lead_red", tube_mesh(lead_path(-0.6), LEAD_D)) + STYLE["lead_red"])
    out.append(("lead_black", tube_mesh(lead_path(0.6), LEAD_D)) + STYLE["lead_black"])
    return out


def sizes(energised=False):
    zs = 0.0 if energised else REST
    return dict(state="energised" if energised else "rest", frame=[W, D, L], stroke=STROKE,
                cap=[ENERGISED["cap_end"] + zs, ENERGISED["cap_end"] + zs + CAP_L],
                head_top=ENERGISED["head_top"] + zs, spring_length=round(ENERGISED["eclip"][0] + zs - L, 2),
                spring=dict(wire=SPRING_WIRE, mean_d=SPRING_MEAN_D, turns=SPRING_TURNS, free_length=11.6),
                overall=round(ENERGISED["head_top"] - ENERGISED["cap_end"], 2))


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import trimesh
    ps = pieces()
    for name, m, col, metal in ps:
        print(f"{name:10s} {m.bounds.round(2).tolist()}  watertight={m.is_watertight}")
    allm = trimesh.util.concatenate([p[1] for p in ps])
    print("bounds", allm.bounds.round(2).tolist())
    print(json.dumps(sizes(), indent=1))
