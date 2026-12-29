"""Build and assembly checks on Ethan's tri-auger assembly as Onshape had it on 29 Dec 2026 (issue #228).

Ethan asked (#228, 29 Dec) for the bill of materials to be double-checked, and for the design to be checked for
whether it can be built: what will be hard to put together, and what won't go together at all. This script measures
the joints in the CAD. BUILD_CHECK.md explains each finding, and bom_final.csv is the bill of materials it leads to.

Model: poster_figures.station() on ../assembly_definition_2026-12-29.json (1 API call, saved). Ethan's 12 unique
parts are exported as STL by render_actuators.export_stl into /tmp/render_cache (24 requests when the cache is
cold), and the P16-200 comes from ../../p16_actuonix.py. review_media.Module poses each module at any tilt
(0 deg: plate level; the assembly has 3.65 deg).

Checks, all in mm:
  hinge         tower and knuckle bores along the hinge axis, the room between a knuckle and the auger tube, and
                which M5 lengths fit when the head sits on Ethan's tower
  bracket_nuts  the gap between the plate floor's underside and the shelf under the 5 bracket screws, at 0 deg
                and at the assembly's tilt
  leg_holes     the leg-screw holes in the base, and how far an ISO 10642 M4 head would stand proud
  clevis_pin    the room along the clevis pin's axis on both sides at each tilt, and the rod extension there
  stepper       the stepper wall, its holes, and the room in front of the 4 screw heads with the auger in
  pinion        the pinion's bore (D or round) and whether it has a set-screw hole
  tap_wall      the tap bracket's thin wall, where the solenoid's ears screw on
  auger_play    how far the auger can slide along its axis before it touches a bracket or the plate
  height_pin    the room beyond the height pin's head, with the actuator at 0-90 deg
  ub_screw      where the U-bracket screw ends below the leg's tab

    python ../../p16_actuonix.py     # once (Actuonix's STEP, not committed)
    python build_check.py            # about 3 min; 24 Onshape requests if /tmp/render_cache is cold
"""
from __future__ import annotations

import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
import trimesh.collision as tc
from trimesh.proximity import closest_point

HERE = Path(__file__).resolve().parent
DR = HERE.parent
ROOT = DR.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(DR))
import poster_figures as PF      # noqa: E402
import render_actuators as RA    # noqa: E402
import review_media as RM        # noqa: E402

DEFN = DR / "assembly_definition_2026-12-29.json"
OUT = HERE / "build_check.json"
K = 1                                 # the module the per-module checks use (all three are the same parts)
M5_HEAD, M3_NUT_T, M3_TAIL = 5.0, 2.4, 1.0
ISO10642_M4 = dict(dk=8.96, angle=90.0)


def wmesh(p):
    m = p["mesh"].copy()
    m.apply_transform(p["M"])
    return m


def stl(eid):
    return trimesh.load(glob.glob(f"/tmp/render_cache/*_{eid}_*.stl")[0])


def axis_of(m):
    c = m.vertices.mean(0)
    _, _, vt = np.linalg.svd(m.vertices - c)
    return c, vt[0]


def free_along(start, d, radius, obstacles, n=12):
    """Distance a cylinder of `radius` can travel from `start` along unit vector d before it meets an obstacle."""
    d = d / np.linalg.norm(d)
    p1 = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < 0.9 else np.cross(d, [1.0, 0, 0])
    p1 /= np.linalg.norm(p1)
    p2 = np.cross(d, p1)
    best, who = math.inf, None
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        for rr in (0.0, 0.5 * radius, radius):
            st = start + rr * (math.cos(a) * p1 + math.sin(a) * p2)
            for name, m in obstacles:
                loc, _, _ = m.ray.intersects_location([st], [d])
                if len(loc):
                    dd = float(np.min(np.linalg.norm(loc - st, axis=1)))
                    if dd < best:
                        best, who = dd, name
    return (None if math.isinf(best) else round(best, 1)), who


def main():
    defn = json.loads(DEFN.read_text())
    parts, mods, stats, _ = PF.station(defn)
    base = next(p for p in parts if p["key"] == "base")
    modules = [RM.Module(parts, mods, k) for k in range(3)]

    def posed(k, theta):
        m = modules[k]
        return [dict(p, M=m.F @ M) for p, M in zip(m.parts, m.pose(theta))]

    def in_module(k, mesh):
        mm = mesh.copy()
        mm.apply_transform(np.linalg.inv(modules[k].F))
        return mm

    res = dict(assembly=DEFN.name, onshape=dict(stl_exports=stats["exports"], http_requests=stats["http_requests"]),
               tilt_in_assembly_deg=round(modules[K].tilt_now, 2))

    # ---------------------------------------------------------------- hinge
    ps0 = posed(K, 0.0)
    bm = in_module(K, wmesh(base))
    pl = in_module(K, wmesh(next(p for p in ps0 if p["key"] == "plate")))
    aug = in_module(K, wmesh(next(p for p in ps0 if p["key"] == "auger")))

    def bore(m):
        rows = []
        for x in np.arange(10.0, 40.0, 0.05):
            sec = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
            if sec is None:
                continue
            r = np.hypot(*np.vstack(list(sec.discrete))[:, 1:].T)
            if r.min() < 4:
                rows.append((x, float(r.min())))
        xs = [x for x, _ in rows]
        return dict(from_x=round(min(xs), 2), to_x=round(max(xs), 2), bore_d=round(2 * float(np.median([r for _, r in rows])), 2))
    tower, knuckle = bore(bm), bore(pl)
    X = np.arange(0, 20.01, 0.25)
    _, dist, _ = closest_point(aug, np.c_[X, np.zeros_like(X), np.zeros_like(X)])
    inside = aug.contains(np.c_[X, np.zeros_like(X), np.zeros_like(X)])
    tube_face = float(max(x for x, d, i in zip(X, dist, inside) if i or d < 0.05))
    head_seat = tower["to_x"]
    modelled = [p for p in parts if p["key"] == "hinge_screw" and p["module"] == K]
    mx = max(float(np.abs(in_module(K, wmesh(p)).vertices[:, 0]).max()) for p in modelled)
    res["hinge"] = dict(
        tower=tower, knuckle=knuckle, gap_knuckle_to_tower=round(tower["from_x"] - knuckle["to_x"], 2),
        auger_tube_face_on_axis=round(tube_face, 2), room_knuckle_to_auger=round(knuckle["from_x"] - tube_face, 2),
        head_seat_x=head_seat, modelled_head_underside_x=round(mx - M5_HEAD, 2),
        screws={f"M5 x {L}": dict(tip_x=round(head_seat - L, 2), past_knuckle=round(knuckle["from_x"] - (head_seat - L), 2),
                                  clear_of_auger=round((head_seat - L) - tube_face, 2)) for L in (16, 18, 20, 25)})

    # ---------------------------------------------------------------- nuts under the bracket screws
    holes = {"tap bracket A": (-24, -14.78), "tap bracket B": (-24, 1.22), "tap bracket C": (24, 1.22),
             "rear bracket L": (-24, 66.9), "rear bracket R": (24, 66.9)}
    gaps = {}
    for th in (0.0, round(modules[K].tilt_now, 2)):
        ps = posed(K, th)
        plp = next(p for p in ps if p["key"] == "plate")
        Fi = np.linalg.inv(modules[K].F)
        row = {}
        for name, (x, y) in holes.items():
            g = []
            for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
                for rr in (2.5, 3.5, 4.5):
                    q = (Fi @ plp["M"] @ np.array([x + rr * math.cos(a), y + rr * math.sin(a), 0.0, 1]))[:3]
                    loc, _, _ = bm.ray.intersects_location([q + [0, 0, 0.01]], [[0, 0, -1]])
                    if len(loc):
                        g.append(q[2] - loc[:, 2].max())
            row[name] = round(min(g), 2)
        gaps[f"{th} deg"] = row
    res["bracket_nuts"] = dict(gap_floor_to_shelf=gaps, nut_plus_tail=M3_NUT_T + M3_TAIL,
                               plate_holes="7 x d3.4 through the 6 mm floor, no pockets", bracket_feet="8 mm, d3.4 through, no pockets")

    # ---------------------------------------------------------------- leg holes
    L = stl("32564b9b82482a7a84eb1ed6")
    B = stl("8dfbb42f71a321a61372c441")
    ra = defn["rootAssembly"]
    occ = {o["path"][-1]: np.array(o["transform"], float).reshape(4, 4) for o in ra["occurrences"]}
    for T in occ.values():
        T[:3, 3] *= 1000.0
    inst = {i["id"]: i for i in ra["instances"]}
    bid = next(k for k, i in inst.items() if i["elementId"] == "8dfbb42f71a321a61372c441")
    lid = next(k for k, i in inst.items() if i["elementId"] == "32564b9b82482a7a84eb1ed6")
    Bl = B.copy()
    Bl.apply_transform(np.linalg.inv(occ[lid]) @ occ[bid])
    LU = json.loads((ROOT / "leg_unit.json").read_text())
    x0, y0 = LU["head"]["holes"][0]
    prof = []
    for z in np.arange(5.95, 0.9, -0.05):
        sec = Bl.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        p = np.vstack(list(sec.discrete))[:, :2]
        r = np.hypot(p[:, 0] - x0, p[:, 1] - y0)
        prof.append((round(float(z), 2), round(float(r[r < 8].min()), 2)))
    top = 6.0
    cb_floor = min(z for z, r in prof if r > 4.0)
    hole_r = float(np.median([r for z, r in prof if z < 4]))
    proud = (ISO10642_M4["dk"] / 2 - hole_r) - (top - cb_floor)      # 90 deg head on the hole's edge at the cb floor
    res["leg_holes"] = dict(counterbore_d=round(2 * max(r for _, r in prof), 2), counterbore_depth=round(top - cb_floor, 2),
                            hole_d=round(2 * hole_r, 2), m4_flat_head_proud=round(proud, 2),
                            plate_floor_over_shelf_at_0=round(min(gaps["0.0 deg"].values()), 2))

    # ---------------------------------------------------------------- clevis pin
    legs = [(p["key"], wmesh(p)) for p in parts if p["module"] == K and p["key"] in
            ("leg", "tube", "foot", "ubracket", "ub_screw", "ub_nut", "rear_pin", "rear_nut", "leg_screw", "leg_nut")]
    rows = []
    for th in range(0, 91, 5):
        ps = posed(K, float(th))
        pin = wmesh(next(p for p in ps if p["key"] == "clevis_pin"))
        nut = wmesh(next(p for p in ps if p["key"] == "clevis_nut"))
        c, ax = axis_of(pin)
        if (nut.vertices.mean(0) - c) @ ax > 0:
            ax = -ax
        pr = (pin.vertices - c) @ ax
        obst = [("base", wmesh(base))] + legs + [(p["key"], wmesh(p)) for p in ps if p["key"] not in
                                                 ("clevis", "clevis_pin", "clevis_nut", "rod", "housing", "cb_screw", "cb_nut")]
        h = free_along(c + ax * (pr.max() + 0.2), ax, 3.6, obst)
        n = free_along(c + ax * (pr.min() - 0.2), -ax, 4.6, obst)
        rows.append(dict(tilt=th, rod_out=round(modules[K].rod_out, 1), head_side=h, nut_side=n))
    res["clevis_pin"] = rows

    # ---------------------------------------------------------------- stepper
    plp = next(p for p in ps0 if p["key"] == "plate")
    stp = wmesh(next(p for p in ps0 if p["key"] == "stepper"))
    sp = stp.copy()
    sp.apply_transform(np.linalg.inv(plp["M"]))
    wall = (26.4, 32.4)
    obst = [(p["key"], wmesh(p)) for p in ps0 if p["key"] in ("auger", "pinion", "tap", "bracket", "cap")]
    R = plp["M"][:3, :3]
    access = {}
    for (x, z) in ((-20.5, 23.8), (-20.5, 46.8), (-43.5, 23.8), (-43.5, 46.8)):
        st = (plp["M"] @ np.r_[x, wall[0] - 0.3, z, 1])[:3]
        access[f"({x}, {z})"] = free_along(st, R @ np.array([0, -1.0, 0]), 2.3, obst, n=8)
    res["stepper"] = dict(wall_thickness=round(wall[1] - wall[0], 1), holes="4 x d3.4 on 23 mm, d22 pilot bore",
                          motor_thread="M2.5, 4.0 deep min (StepperOnline drawing)", screw_room_with_auger=access)

    # ---------------------------------------------------------------- pinion
    Pn = stl("34e4bc84d0ac2aa4e927b73b")
    sec = Pn.section(plane_origin=[0, 0, 2.0], plane_normal=[0, 0, 1])
    b = min(sec.discrete, key=lambda e: np.ptp(e[:, 0]))
    radial = [len(Pn.section(plane_origin=[0, 0, 0], plane_normal=[math.cos(a), math.sin(a), 0]).discrete)
              for a in np.radians([0, 30, 60, 90, 120, 150])]
    res["pinion"] = dict(bore=[round(float(np.ptp(b[:, 0])), 2), round(float(np.ptp(b[:, 1])), 2)],
                         set_screw_hole=any(n > 2 for n in radial), reading="D bore for the 5 mm D shaft; no set-screw hole")

    # ---------------------------------------------------------------- tap bracket's thin wall
    Tb = stl("68af1a083e7d90e44c40f87c")
    pts = []
    for x in np.linspace(Tb.bounds[0, 0] + 0.25, Tb.bounds[1, 0] - 0.25, 120):
        for z in np.linspace(0.25, Tb.bounds[1, 2] - 0.25, 70):
            loc, _, _ = Tb.ray.intersects_location([[x, -30, z]], [[0, 1, 0]])
            if len(loc) < 2:
                continue
            s = np.sort(loc[:, 1])
            for i in range(0, len(s) - 1, 2):
                if s[i + 1] - s[i] < 1.5:
                    pts.append((x, z, s[i + 1] - s[i]))
    pts = np.array(pts)
    res["tap_wall"] = dict(thickness=round(float(np.median(pts[:, 2])), 2),
                           size=[round(float(np.ptp(pts[:, 0])), 1), round(float(np.ptp(pts[:, 1])), 1)],
                           holes="2 x d3.2, 16 apart along and 18.2 across: the solenoid's ears")

    # ---------------------------------------------------------------- auger axial play
    def mm(key):
        return in_module(K, wmesh(next(p for p in ps0 if p["key"] == key)))
    a0, c0 = mm("auger"), mm("cap")
    obst = [("tap bracket", mm("tap")), ("rear bracket", mm("bracket")), ("plate", pl)] + \
           [("solenoid", in_module(K, wmesh(p))) for p in ps0 if p["key"] == "solenoid"]
    play = {}
    for sgn, lab in ((1, "toward the cap"), (-1, "toward the outlet")):
        for dy in np.arange(0.25, 30.01, 0.25):
            cm = tc.CollisionManager()
            for nm, m in (("a", a0), ("c", c0)):
                mm_ = m.copy()
                mm_.apply_translation([0, sgn * dy, 0])
                cm.add_object(nm, mm_)
            hit = next((nm for nm, o in obst if cm.in_collision_single(o)), None)
            if hit:
                play[lab] = dict(mm=round(dy - 0.25, 2), stops_on=hit)
                break
    res["auger_play"] = play

    # ---------------------------------------------------------------- height pin
    hp = wmesh(next(p for p in parts if p["key"] == "height_pin" and p["module"] == K))
    wn = wmesh(next(p for p in parts if p["key"] == "wing_nut" and p["module"] == K))
    c, ax = axis_of(hp)
    if (wn.vertices.mean(0) - c) @ ax > 0:
        ax = -ax
    head_end = c + ax * ((hp.vertices - c) @ ax).max()
    lg = [(p["key"], wmesh(p)) for p in parts if p["module"] == K and p["key"] in ("leg", "tube", "foot", "ubracket")]
    res["height_pin"] = {f"{th} deg": free_along(head_end + ax * 0.2, ax, 4.5, lg + [(p["key"], wmesh(p)) for p in posed(K, float(th))
                                                                                     if p["key"] in ("housing", "rod")])[0]
                         for th in (0, 30, 60, 90)}

    # ---------------------------------------------------------------- U-bracket screw
    loc, _, _ = L.ray.intersects_location([[0.0, 258.5, -246.2]], [[0, 0, -1.0]])
    res["ub_screw"] = dict(tab_underside_z=-246.1, screw_tip_z=round(-239.1 + 1.2 - 12.0, 1),
                           first_material_below_tab=(None if not len(loc) else round(float(loc[:, 2].max()), 1)))

    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
