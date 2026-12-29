"""Animation of the tri-star dosing powder: tilt, rotate, tap (issue #204, 1 Dec).

Ethan asked for an animation of the three-auger doser dosing, in the same three stages as the single-auger
model's (tilt, rotate, tap: PR #170's doser_motion and PR #175's bulk / trickle / tap replay), with the augers
dosing one at a time and then all three together.

The station is the one render_actuators.py draws (30 Nov): Ethan's Onshape parts, placed by his assembly
definition (actuator-assembly/assembly_definition.json), Actuonix's P16-200 (p16_actuonix.py), and the
pins, nuts and screws.  This script only moves those parts:

  * tilt: each module's plate and everything on it (brackets, auger, cap, stepper, pinion, clevis block and
    its screws) turns about that module's hinge axis.  The P16's housing pivots about its rear pin and its
    rod slides out to stay on the clevis pin, so the rod's travel is the real one for that tilt;
  * rotate: the auger and its cap turn about the auger's axis, the stepper's 20T pinion the other way at
    44/20 = 2.2 times the speed;
  * tap: the Adafruit 412 solenoid on #203's bracket (not in Ethan's assembly; taken from
    tap-bracket/tap-bracket-pr170.step and fitted onto each of his tap brackets by ICP) drives its plunger
    4 mm into the side of the tube and the spring pulls it back.

The powder, the beaker (250 mL low form, Ø70 x 95 mm, rim 10 mm above the shelf top, up through the
window between the towers) and its riser are drawn here; the powder is a picture, not a simulation.  The
speeds are not to scale: the augers turn at 13 rpm so the gears can be followed (the doses so far ran at
up to 100 rpm), and the stream falls at real speed from the outlet into the beaker.

    python p16_actuonix.py            # once: Actuonix's STEP (not committed)
    python animate_dosing.py          # about 6 min on 4 cores; 14 STL exports from Onshape on the first run
    python animate_dosing.py --preview 40     # every 40th frame only, as PNGs

Writes renders/dosing_animation.mp4 (1280 x 720, 20 fps), renders/dosing_animation.gif (960 px, for the
issue), renders/dosing_storyboard.png (one frame from each stage) and actuator-assembly/animation.json.
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_actuators as RA                    # noqa: E402

OUT = HERE / "renders"
W, H = 1280, 720
TOP, BOTTOM = 64, 64
SS = 2
FPS = 20
DOSE_TILT = 40.0                                 # deg: the bulk phase of PR #175's dose
OMEGA = 80.0                                     # deg/s of the auger (13 rpm), slowed so the gears can be followed
PINION = 44.0 / 20.0
PLUNGE = 4.0                                     # mm from rest to the tube (#203: start 3-4 mm off the tube)
G = 9810.0                                       # mm/s^2
RIM_Z = 10.0                                     # beaker rim, above the shelf top (z = 0)
BEAKER_OD, BEAKER_H, WALL = 70.0, 95.0, 1.6
FONT, FONT_B, FONT_M = RA.FONT, RA.FONT_B, "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# the three modules, as in docs/static/make_tristar_clip.py: A back, B front left, C front right
NAMES = {90: "A", 210: "B", 330: "C"}
WHERE = {"A": "back", "B": "front left", "C": "front right"}
POWDER = {"A": (0.80, 0.16, 0.14), "B": (0.13, 0.33, 0.78), "C": (0.12, 0.58, 0.24)}
MOVING = ("mounting plate", "rear Flexible Bracket", "tap bracket (#203)", "auger", "auger cap", "stepper",
          "20T pinion", "clevis block")
# Ethan's Part Studios: render_actuators.ETHAN has these two swapped (the 30 Nov renders coloured the rear
# brackets magenta and the tap brackets blue); checked below from where each sits along the auger
TAP_EID, REAR_EID = "68af1a083e7d90e44c40f87c", "59890746941ebde49fa31a66"
BLUE, MAGENTA = (0.50, 0.70, 0.90), (0.85, 0.20, 0.55)


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3.0 - 2.0 * u)


def rot(p, d, deg):
    """4x4 rotation by deg about the line through p along d."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    a = math.radians(deg)
    K = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]])
    R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = np.asarray(p, float) - R @ np.asarray(p, float)
    return T


def shift(v):
    T = np.eye(4)
    T[:3, 3] = v
    return T


def bearing(p):
    return math.degrees(math.atan2(p[1], p[0])) % 360.0


def nearest_module(b):
    return min(NAMES, key=lambda m: abs((b - m + 180.0) % 360.0 - 180.0))


# --------------------------------------------------------------------------- #
# the station and what moves
# --------------------------------------------------------------------------- #
def build():
    import trimesh
    import cadquery as cq
    stats = {"exports": 0, "http_requests": 0}
    defn = RA.definition(None)
    E, occ = RA.ethan_parts(defn, stats)
    L, mods = RA.local_parts(occ, defn)
    eid = {i["id"]: i["elementId"] for i in defn["rootAssembly"]["instances"]}
    for p in E:
        if eid.get(p["inst"]) == TAP_EID:
            p["name"], p["color"] = "tap bracket (#203)", MAGENTA
        elif eid.get(p["inst"]) == REAR_EID:
            p["name"], p["color"] = "rear Flexible Bracket", BLUE
    parts = [p for p in E if p["group"] == "station"] + L
    for p in parts:
        p.setdefault("module", None)
        p["M0"] = p["M"].copy()
    # module letter of every local part from its clevis pin; of Ethan's moving parts from where they sit
    letter_of_k = {k: NAMES[nearest_module(bearing(m["clevis_pin"]))] for k, m in enumerate(mods)}
    for p in parts:
        if p in L:
            p["mod"] = letter_of_k.get(p["module"]) if p["module"] is not None else None
        elif p["name"] in MOVING:
            c = RA.world_mesh(p).center_mass
            p["mod"] = NAMES[nearest_module(bearing(c))]
        else:
            p["mod"] = None
    info = {}
    for k, m in enumerate(mods):
        X = letter_of_k[k]
        mine = [p for p in parts if p["mod"] == X]
        cp = np.array(m["clevis_pin"])
        rear = np.array(m["rear_pin"])
        u = cp[:2] / np.linalg.norm(cp[:2])
        hp = np.array([32.0 * u[0], 32.0 * u[1], 37.25])
        hd = occ[m["leg"]][:3, 0].copy()
        plate = next(p for p in mine if p["name"] == "mounting plate")
        tilt0 = math.degrees(math.acos(max(-1.0, min(1.0, float(plate["M0"][2, 2])))))
        t1 = rot(hp, hd, 1.0) @ plate["M0"]
        if math.degrees(math.acos(float(t1[2, 2]))) < tilt0:
            hd = -hd
        aug = next(p for p in mine if p["name"] == "auger")
        cap = next(p for p in mine if p["name"] == "auger cap")
        wm = RA.world_mesh(aug)
        c = wm.center_mass
        w_, v_ = np.linalg.eigh(np.cov((wm.vertices - c).T))
        a = v_[:, -1]
        t = (wm.vertices - c) @ a
        if (RA.world_mesh(cap).center_mass - c) @ a > 0:      # point a from the cap toward the outlet
            a = -a
            t = -t
        outlet = c + t.max() * a
        capend = c + t.min() * a
        r = np.linalg.norm((wm.vertices - c) - np.outer(t, a), axis=1)
        near_end = t > t.max() - 1.0
        bore = float(np.max(r[near_end])) - 2.0               # inside the tube's wall at the outlet
        pin = next(p for p in mine if p["name"] == "20T pinion")
        pc = RA.world_mesh(pin).center_mass
        tap = next(p for p in mine if p["name"] == "tap bracket (#203)")
        rearb = next(p for p in mine if p["name"] == "rear Flexible Bracket")
        along = {n: float((RA.world_mesh(q).center_mass - hp) @ -a) for n, q in (("tap", tap), ("rear", rearb))}
        hous = next(p for p in mine if p["name"] == "P16-200 housing")
        rodp = next(p for p in mine if p["name"] == "P16-200 rod")
        up0 = plate["M0"][:3, 2] - (plate["M0"][:3, 2] @ a) * a
        info[X] = dict(k=k, hp=hp, hd=hd, tilt0=tilt0, a=a, c=c, outlet=outlet, capend=capend, bore=bore, pc=pc, cp=cp,
                       up0=up0 / np.linalg.norm(up0),
                       rear=rear, L0=float(np.linalg.norm(cp - rear)), H0=hous["M0"].copy(),
                       rel=np.linalg.inv(hous["M0"]) @ rodp["M0"], along_mm=along)
    # the Adafruit 412 from #203's model, fitted onto each of Ethan's tap brackets
    s = cq.importers.importStep(str(HERE / "tap-bracket" / "tap-bracket-pr170.step")).solids().vals()
    s = sorted(s, key=lambda q: -q.Volume())                    # bracket, coil, yoke, plunger
    br = RA.tess(s[0], 0.1, 0.25)
    sol = [RA.tess(q, 0.05, 0.2) for q in s[1:]]
    names = ["solenoid coil", "solenoid frame", "solenoid plunger"]
    cols = [(0.72, 0.45, 0.20), (0.62, 0.63, 0.65), (0.80, 0.81, 0.83)]
    np.random.seed(1)
    pts = br.sample(2500)
    S = next(X for X, d in info.items() if d["k"] == 0)        # the module Onshape solved (module 1)
    d = info[S]
    tap = next(p for p in parts if p["mod"] == S and p["name"] == "tap bracket (#203)")
    tw = RA.world_mesh(tap)
    best = None
    for sh in (1, -1):
        for sa in (1, -1):
            xa, ya = sh * d["hd"], sa * d["a"]
            R = np.column_stack([xa, ya, np.cross(xa, ya)])
            T0 = np.eye(4)
            T0[:3, :3] = R
            T0[:3, 3] = tw.center_mass - R @ br.center_mass
            M, _, cost = trimesh.registration.icp(pts, tw, initial=T0, max_iterations=40, threshold=1e-6)
            if best is None or cost < best[1]:
                best = (M, cost)
    Ms, cost = best
    for X, d in info.items():
        ang = bearing(d["cp"]) - bearing(info[S]["cp"])
        M = rot((0, 0, 0), (0, 0, 1), ang) @ Ms
        d["icp_mm"] = float(math.sqrt(cost))
        d["plunger_dir"] = M[:3, :3] @ np.array([-1.0, 0, 0])  # tip toward the tube (-x in PR #170's frame)
        tip = (M @ np.array([11.7, 91.2, 42.7, 1.0]))[:3]      # plunger tip, on the tube (PR #170's frame)
        on_axis = d["c"] + ((tip - d["c"]) @ d["a"]) * d["a"]
        # mark the strike on top of the tube there: one module's solenoid always faces away from the camera
        d["tip"] = tip
        d["strike_mark"] = on_axis + d["up0"] * (d["bore"] + 2.0 + 1.0)
        for nm, msh, col in zip(names, sol, cols):
            parts.append(dict(name=nm, mesh=msh, M=M.copy(), M0=M.copy(), color=col, opacity=1.0, group="station",
                              module=None, mod=X))
    return parts, info, stats


# --------------------------------------------------------------------------- #
# storyboard
# --------------------------------------------------------------------------- #
CHAPTERS = [
    ("Three powders, three augers, one beaker",
     "Each module holds its own powder. Its P16-200 tilts it, its stepper turns the auger, and its solenoid taps "
     "the tube. The powders are coloured here only to tell them apart."),
    ("One at a time: A, then B, then C",
     "1 Tilt: the P16's rod runs out and the module tilts to 40°.  2 Rotate: the stepper turns the auger and the "
     "powder runs out of the tube.  3 Tap: the solenoid strikes the tube to shake the last grains loose."),
    ("All three at once",
     "The modules don't touch at any tilt, so all three can tilt, turn and tap together over the same beaker."),
]


def timeline():
    """Per frame: chapter, and for each module tilt, auger angle, plunger offset, emission rate, stage, taps."""
    st = {X: dict(tilt=0.0, spin=0.0, plunge=PLUNGE, rate=0.0, stage="", taps=0, turns=0.0, puff=0) for X in "ABC"}
    frames = []
    dt = 1.0 / FPS

    def emit(ch, n, fn):
        for i in range(n):
            u = i / max(n - 1, 1)
            for X in "ABC":
                st[X]["rate"], st[X]["puff"] = 0.0, 0
            fn(u, i)
            frames.append((ch, {X: dict(v) for X, v in st.items()}))

    def tilt_up(Xs, ch, sec=1.2):
        def f(u, i):
            for X in Xs:
                st[X].update(tilt=DOSE_TILT * ease(u), stage="tilt")
        emit(ch, int(sec * FPS), f)

    def rotate(Xs, ch, sec=3.2):
        n = int(sec * FPS)

        def f(u, i):
            for X in Xs:
                st[X]["spin"] += OMEGA * dt
                st[X]["turns"] += OMEGA * dt / 360.0
                st[X]["stage"] = "rotate"
                t = i * dt
                st[X]["rate"] = 800.0 * min(1.0, max(0.0, (t - 0.35) / 0.3)) * (1.0 if i < n - 2 else 0.0)
        emit(ch, n, f)

    def taps(Xs, ch, k=3, period=0.55):
        n = int(k * period * FPS) + 4

        P = round(period * 1000)

        def f(u, i):
            ms = round(i * 1000 / FPS)                      # whole milliseconds, so each tap counts once
            j, tt = ms // P, (ms % P) / 1000.0
            for X in Xs:
                st[X]["stage"] = "tap"
                if j < k:
                    off = PLUNGE * (1 - ease(tt / 0.06)) if tt < 0.06 else (0.0 if tt < 0.1 else PLUNGE * ease((tt - 0.1) / 0.15))
                    st[X]["plunge"] = off
                    if 0.05 <= tt < 0.05 + dt:
                        st[X]["taps"] += 1
                        st[X]["puff"] = 1
                    if 0.06 <= tt < 0.22:
                        st[X]["rate"] = 160.0
                else:
                    st[X]["plunge"] = PLUNGE
        emit(ch, n, f)

    def tilt_down(Xs, ch, sec=1.0):
        def f(u, i):
            for X in Xs:
                st[X].update(tilt=DOSE_TILT * (1 - ease(u)), stage="back" if u < 1 else "")
        emit(ch, int(sec * FPS), f)

    def hold(ch, sec):
        emit(ch, int(sec * FPS), lambda u, i: None)

    hold(0, 2.4)
    for X in "ABC":
        tilt_up(X, 1)
        rotate(X, 1)
        taps(X, 1)
        tilt_down(X, 1)
        for Y in "ABC":
            st[Y]["stage"] = ""
        hold(1, 0.35)
    hold(2, 0.6)
    tilt_up("ABC", 2)
    rotate("ABC", 2)
    taps("ABC", 2)
    tilt_down("ABC", 2)
    for Y in "ABC":
        st[Y]["stage"] = ""
    hold(2, 1.6)
    return frames


def powder(frames, info_light):
    """Grains per frame from each module's emission, and the layers they build in the beaker."""
    rng = np.random.default_rng(204)
    dt = 1.0 / FPS
    grains = []                       # (t0, module, p0, v0)
    layers = []                       # (module, height) appended as grains land, merged per module run
    inner_r = BEAKER_OD / 2 - WALL
    floor = RIM_Z - BEAKER_H + 2.0
    out = []
    height = 0.0
    landed = {X: 0 for X in "ABC"}
    per_mm = 380.0                     # grains per mm of pile (a picture, not a mass balance)
    for fi, (ch, st) in enumerate(frames):
        t = fi * dt
        for X in "ABC":
            s = st[X]
            n = rng.poisson(s["rate"] * dt) + (24 if s["puff"] else 0)
            if not n:
                continue
            o, a = info_light[X]["pose"](s["tilt"])
            down = np.array([0, 0, -1.0]) - (np.array([0, 0, -1.0]) @ a) * a
            down /= np.linalg.norm(down)
            side = np.cross(a, down)
            for _ in range(n):
                rr = info_light[X]["bore"] * math.sqrt(rng.uniform(0, 0.25))
                p0 = o + down * (info_light[X]["bore"] - rr) + side * rng.uniform(-0.5, 0.5) * info_light[X]["bore"]
                v0 = a * rng.uniform(15, 55) + rng.normal(0, 8, 3)
                grains.append((t - rng.uniform(0, dt), X, p0, v0))
        # move the grains; drop those that reach the pile
        top = floor + height
        alive, pos, colr = [], [], []
        for g in grains:
            tau = t - g[0]
            p = g[2] + g[3] * tau + np.array([0, 0, -0.5 * G * tau * tau])
            if p[2] <= top and math.hypot(p[0], p[1]) < inner_r:
                landed[g[1]] += 1
                h = 1.0 / per_mm
                height += h
                key = "mix" if ch == 2 else g[1]          # all three at once: the grains land mixed
                if layers and layers[-1][0] == key:
                    layers[-1][1] += h
                else:
                    layers.append([key, h, ch])
                continue
            if p[2] < -400:
                continue
            alive.append(g)
            pos.append(p)
            colr.append(POWDER[g[1]])
        grains = alive
        out.append(dict(pos=np.array(pos).reshape(-1, 3), col=np.array(colr).reshape(-1, 3),
                        layers=[(m, round(h, 4)) for m, h, _c in _merge(layers)], landed=dict(landed)))
    return out


def _merge(layers):
    """Keep the pile readable: sequential doses stay separate layers; simultaneous ones interleave finely."""
    out = []
    for m, h, c in layers:
        if out and out[-1][0] == m and out[-1][2] == c:
            out[-1][1] += h
        else:
            out.append([m, h, c])
    return out


# --------------------------------------------------------------------------- #
# poses
# --------------------------------------------------------------------------- #
def pose_parts(parts, info, st):
    for p in parts:
        X = p.get("mod")
        if X is None:
            continue
        d, s = info[X], st[X]
        Tt = rot(d["hp"], d["hd"], s["tilt"] - d["tilt0"])
        n = p["name"]
        if n in ("auger", "auger cap"):
            p["M"] = Tt @ rot(d["c"], d["a"], s["spin"]) @ p["M0"]
        elif n == "20T pinion":
            p["M"] = Tt @ rot(d["pc"], d["a"], -PINION * s["spin"]) @ p["M0"]
        elif n == "solenoid plunger":
            p["M"] = Tt @ shift(-d["plunger_dir"] * s["plunge"]) @ p["M0"]
        elif n in MOVING or n.startswith(("M3 x 10 socket head (clevis", "M3 nut (clevis", "M4 x 20 socket head screw",
                                          "M4 nyloc nut", "solenoid")):
            p["M"] = Tt @ p["M0"]
        elif n in ("P16-200 housing", "P16-200 rod"):
            cp = (Tt @ np.append(d["cp"], 1.0))[:3]
            z0 = d["H0"][:3, 2]
            z1 = (cp - d["rear"]) / np.linalg.norm(cp - d["rear"])
            ax = np.cross(z0, z1)
            ang = math.degrees(math.atan2(np.linalg.norm(ax), float(z0 @ z1)))
            Hn = rot(d["rear"], ax if np.linalg.norm(ax) > 1e-9 else d["hd"], ang) @ d["H0"]
            if n == "P16-200 housing":
                p["M"] = Hn
            else:
                Ln = float(np.linalg.norm(cp - d["rear"]))
                p["M"] = Hn @ d["rel"] @ shift((0, 0, Ln - d["L0"]))
                p["rod_out"] = Ln - RA.CLOSED
        else:
            p["M"] = p["M0"]


def outlet_pose(d, tilt):
    Tt = rot(d["hp"], d["hd"], tilt - d["tilt0"])
    return (Tt @ np.append(d["outlet"], 1.0))[:3], Tt[:3, :3] @ d["a"]


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
CAM = dict(az=-100.0, el=30.0)                   # focal point and scale set by fit_camera()
VW = 930                                         # width of the 3D view; the panel takes the rest
ZCUT = -100.0                                    # the view's lower edge: just below the beaker


def view_basis():
    a_, e_ = math.radians(CAM["az"]), math.radians(CAM["el"])
    d = np.array([math.cos(e_) * math.cos(a_), math.cos(e_) * math.sin(a_), math.sin(e_)])
    up = np.array([0, 0, 1.0]) - d * d[2]
    up /= np.linalg.norm(up)
    return d, np.cross(d, up), up


def fit_camera(parts, info):
    """One focal point and scale for the whole clip: everything above ZCUT, at 0 deg and with each module at the
    dose tilt, fills the view."""
    d, rt, up = view_basis()
    pts = []
    for tilts in ((0, 0, 0), (DOSE_TILT, 0, 0), (0, DOSE_TILT, 0), (0, 0, DOSE_TILT)):
        st = {X: dict(tilt=float(t), spin=0.0, plunge=PLUNGE) for X, t in zip("ABC", tilts)}
        pose_parts(parts, info, st)
        for p in parts:
            if p.get("mod") is None and p["name"] not in ("base", "beaker"):
                continue                                         # the legs may run out of the frame
            v = np.asarray(p["mesh"].vertices)[::5] @ p["M"][:3, :3].T + p["M"][:3, 3]
            pts.append(v[v[:, 2] >= ZCUT])
    v = np.vstack(pts)
    w, h = v @ rt, v @ up
    vh = H - TOP - BOTTOM
    CAM["scale"] = float(max((h.max() - h.min()) / 2, (w.max() - w.min()) / 2 * vh / VW) * 1.03)
    CAM["focal"] = tuple(float(c) for c in rt * (w.max() + w.min()) / 2 + up * (h.max() + h.min()) / 2)


def project(p):
    """World point (mm) -> pixel in the output frame."""
    d, rt, up = view_basis()
    vh = H - TOP - BOTTOM
    q = np.asarray(p, float) - np.asarray(CAM["focal"])
    k = (vh / 2) / CAM["scale"]
    return VW / 2 - (q @ rt) * k, TOP + vh / 2 - (q @ up) * k     # rt points to screen left


def beaker_parts():
    import cadquery as cq
    r = BEAKER_OD / 2
    glass = (cq.Workplane("XY").circle(r).extrude(BEAKER_H).cut(
        cq.Workplane("XY").workplane(offset=2.0).circle(r - WALL).extrude(BEAKER_H))
        .faces(">Z").edges().fillet(0.7))
    z0 = RIM_Z - BEAKER_H
    gm = RA.tess(glass.translate((0, 0, z0)), 0.1, 0.2)
    rm = RA.tess(cq.Workplane("XY").workplane(offset=-396.0).circle(30.0).extrude(z0 + 396.0), 0.1, 0.2)
    return [dict(name="beaker", mesh=gm, M=np.eye(4), M0=np.eye(4), color=(0.80, 0.88, 0.95), opacity=0.2,
                 group="beaker", mod=None),
            dict(name="riser", mesh=rm, M=np.eye(4), M0=np.eye(4), color=(0.86, 0.86, 0.84), opacity=1.0,
                 group="beaker", mod=None)]


class Scene:
    def __init__(self, parts, size):
        import vtk
        from vtkmodules.util.numpy_support import numpy_to_vtk
        self.vtk, self.n2v = vtk, numpy_to_vtk
        ren = vtk.vtkRenderer()
        ren.SetBackground(1.0, 1.0, 1.0)
        ren.SetUseDepthPeeling(1)
        ren.SetMaximumNumberOfPeels(6)
        ren.SetOcclusionRatio(0.05)
        self.actors = []
        for p in parts:
            pd = RA._polydata(p["mesh"])
            m = vtk.vtkPolyDataMapper()
            m.SetInputData(pd)
            a = vtk.vtkActor()
            a.SetMapper(m)
            pr = a.GetProperty()
            pr.SetColor(*p["color"])
            pr.SetOpacity(p["opacity"])
            metal = p["color"] in (RA.ROD, RA.STEEL, RA.ZINC, RA.BRACKET, RA.BLACK)
            pr.SetAmbient(0.28)
            pr.SetDiffuse(0.78)
            pr.SetSpecular(0.45 if metal or p["opacity"] < 1 else 0.18)
            pr.SetSpecularPower(35 if metal or p["opacity"] < 1 else 15)
            ren.AddActor(a)
            self.actors.append((p, a))
        # grains
        self.gpts = vtk.vtkPoints()
        self.gpd = vtk.vtkPolyData()
        self.gpd.SetPoints(self.gpts)
        sph = vtk.vtkSphereSource()
        sph.SetRadius(1.45)
        sph.SetThetaResolution(6)
        sph.SetPhiResolution(5)
        self.gly = vtk.vtkGlyph3D()
        self.gly.SetSourceConnection(sph.GetOutputPort())
        self.gly.SetInputData(self.gpd)
        self.gly.SetColorModeToColorByScalar()
        self.gly.ScalingOff()
        gm = vtk.vtkPolyDataMapper()
        gm.SetInputConnection(self.gly.GetOutputPort())
        gm.SetScalarModeToUsePointFieldData()
        gm.SelectColorArray("rgb")
        gm.SetColorModeToDirectScalars()
        self.ga = vtk.vtkActor()
        self.ga.SetMapper(gm)
        self.ga.GetProperty().SetAmbient(0.4)
        ren.AddActor(self.ga)
        self.layer_actors = []
        self.ren = ren
        cam = ren.GetActiveCamera()
        d, _rt, _up = view_basis()
        cam.SetFocalPoint(*CAM["focal"])
        cam.SetPosition(*(np.asarray(CAM["focal"]) + 3000.0 * d))
        cam.SetViewUp(0, 0, 1)
        cam.ParallelProjectionOn()
        cam.SetParallelScale(CAM["scale"])
        for pos, inten in (((0.4, 0.6, 1.0), 0.85), ((-0.6, -0.2, 0.8), 0.35)):
            li = vtk.vtkLight()
            li.SetLightTypeToCameraLight()
            li.SetPosition(*pos)
            li.SetIntensity(inten)
            ren.AddLight(li)
        win = vtk.vtkRenderWindow()
        win.SetOffScreenRendering(1)
        win.SetAlphaBitPlanes(1)
        win.SetMultiSamples(0)
        win.SetSize(*size)
        win.AddRenderer(ren)
        self.win = win

    def set_layers(self, layers):
        vtk = self.vtk
        for a in self.layer_actors:
            self.ren.RemoveActor(a)
        self.layer_actors = []
        z = RIM_Z - BEAKER_H + 2.0
        r = BEAKER_OD / 2 - WALL - 0.2
        bands = []
        for m, h in layers:
            if m == "mix":                                   # fine stripes of all three
                k, left = 0, h
                while left > 1e-6:
                    bands.append(("ABC"[k % 3], min(0.9, left)))
                    left -= 0.9
                    k += 1
            else:
                bands.append((m, h))
        for m, h in bands:
            if h < 0.05:
                z += h
                continue
            c = vtk.vtkCylinderSource()
            c.SetRadius(r)
            c.SetHeight(h)
            c.SetResolution(48)
            c.SetCenter(0, z + h / 2, 0)
            tf = vtk.vtkTransform()
            tf.RotateX(90)
            f = vtk.vtkTransformPolyDataFilter()
            f.SetInputConnection(c.GetOutputPort())
            f.SetTransform(tf)
            mp_ = vtk.vtkPolyDataMapper()
            mp_.SetInputConnection(f.GetOutputPort())
            a = vtk.vtkActor()
            a.SetMapper(mp_)
            a.GetProperty().SetColor(*POWDER[m])
            a.GetProperty().SetAmbient(0.35)
            self.ren.AddActor(a)
            self.layer_actors.append(a)
            z += h

    def frame(self, grains, cols, layers):
        vtk = self.vtk
        for p, a in self.actors:
            t = vtk.vtkTransform()
            t.SetMatrix([float(v) for v in p["M"].reshape(-1)])
            a.SetUserTransform(t)
        pts = grains if len(grains) else np.zeros((0, 3))
        self.gpts.SetData(self.n2v(np.ascontiguousarray(pts, dtype=float), deep=True))
        rgb = self.n2v(np.ascontiguousarray((np.asarray(cols).reshape(-1, 3) * 255).astype(np.uint8)), deep=True)
        rgb.SetName("rgb")
        self.gpd.GetPointData().Reset()
        self.gpd.GetPointData().AddArray(rgb)
        self.gpd.Modified()
        self.ga.SetVisibility(1 if len(grains) else 0)
        self.set_layers(layers)
        self.ren.ResetCameraClippingRange()
        self.win.Render()
        w2i = vtk.vtkWindowToImageFilter()
        w2i.SetInput(self.win)
        w2i.ReadFrontBufferOff()
        w2i.Update()
        from vtkmodules.util.numpy_support import vtk_to_numpy
        img = w2i.GetOutput()
        wx, wy, _ = img.GetDimensions()
        return np.ascontiguousarray(vtk_to_numpy(img.GetPointData().GetScalars()).reshape(wy, wx, -1)[::-1, :, :3])


# --------------------------------------------------------------------------- #
# labels
# --------------------------------------------------------------------------- #
def _font(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def _wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    return lines


def label(im, ch, st, rods, landed):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    navy = (31, 56, 112)
    title, cap = CHAPTERS[ch]
    tag = f"{ch + 1}/{len(CHAPTERS)}"
    ft, fb, fm = _font(FONT_B, 17), _font(FONT_B, 24), _font(FONT_M, 15)
    tw = d.textlength(tag, font=ft)
    d.rounded_rectangle([14, 16, 14 + tw + 16, 44], radius=5, fill=navy)
    d.text((22, 19), tag, font=ft, fill=(255, 255, 255))
    d.text((14 + tw + 28, 15), title, font=fb, fill=(25, 25, 25))
    d.line([14, 54, W - 14, 54], fill=(210, 214, 222), width=2)
    d.line([14, 54, 14 + 260, 54], fill=navy, width=3)
    small = _font(FONT, 12)
    stamp = "three-auger tri-star · #204 · CAD of 30 Nov 2026"
    d.text((W - 14 - d.textlength(stamp, font=small), 4), stamp, font=small, fill=(150, 150, 150))
    # right-hand column: the three stages, then one block per module
    x0, x1 = VW + 6, W - 14
    fsx = _font(FONT_B, 15)
    active = {st[X]["stage"] for X in "ABC"}
    xx, y = x0, TOP + 8
    for key, txt in (("tilt", "1  Tilt"), ("rotate", "2  Rotate"), ("tap", "3  Tap")):
        on = key in active
        pw = d.textlength(txt, font=fsx) + 22
        d.rounded_rectangle([xx, y, xx + pw, y + 26], radius=12, fill=navy if on else (236, 238, 243))
        d.text((xx + 11, y + 4), txt, font=fsx, fill=(255, 255, 255) if on else (120, 124, 135))
        xx += pw + 8
    y0, rowh = TOP + 46, 76
    d.rounded_rectangle([x0, y0, x1, y0 + 10 + rowh * 3], radius=8, fill=(28, 32, 40))
    fs, fl = _font(FONT_B, 14), _font(FONT_B, 15)
    for i, X in enumerate("ABC"):
        s = st[X]
        y = y0 + 8 + rowh * i
        col = tuple(int(255 * c) for c in POWDER[X])
        d.rounded_rectangle([x0 + 10, y + 3, x0 + 30, y + 23], radius=4, fill=col)
        d.text((x0 + 15, y + 4), X, font=fl, fill=(255, 255, 255))
        d.text((x0 + 38, y + 4), f"{WHERE[X]} module", font=_font(FONT, 15), fill=(225, 228, 235))
        pill = {"tilt": "1 TILT", "rotate": "2 ROTATE", "tap": "3 TAP", "back": "BACK"}.get(s["stage"])
        if pill:
            pw = d.textlength(pill, font=fs) + 14
            d.rounded_rectangle([x1 - 10 - pw, y + 3, x1 - 10, y + 23], radius=9,
                                fill=col if s["stage"] != "back" else (110, 110, 118))
            d.text((x1 - 10 - pw + 7, y + 4), pill, font=fs, fill=(255, 255, 255))
        d.text((x0 + 38, y + 28), f"tilt {s['tilt']:4.1f}°  rod {rods[X]:5.1f} mm", font=fm, fill=(160, 240, 150))
        d.text((x0 + 38, y + 48), f"auger {s['turns']:4.2f} turns  taps {s['taps']}", font=fm, fill=(160, 240, 150))
    fk = _font(FONT, 13)
    notes = ["rod: how far the P16-200's rod is out",
             "powders coloured to tell them apart",
             "augers slowed to 13 rpm",
             "250 mL beaker on a riser"]
    for i, n in enumerate(notes):
        d.text((x0 + 4, y0 + 22 + rowh * 3 + 18 * i), n, font=fk, fill=(105, 105, 110))
    # caption band
    d.rectangle([0, H - BOTTOM, W, H], fill=(244, 246, 250))
    d.line([0, H - BOTTOM, W, H - BOTTOM], fill=(220, 224, 230), width=1)
    f16 = _font(FONT, 16)
    for i, ln in enumerate(_wrap(d, cap, f16, W - 40)[:2]):
        d.text((18, H - BOTTOM + 10 + 22 * i), ln, font=f16, fill=(45, 45, 45))
    return im


def marks(im, info, st):
    """A burst where a plunger strikes the tube, and a turning arrow round each auger that is turning."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for X in "ABC":
        s, q = st[X], info[X]
        Tt = rot(q["hp"], q["hd"], s["tilt"] - q["tilt0"])
        col = tuple(int(255 * c) for c in POWDER[X])
        if s["stage"] == "tap" and s["plunge"] < 1.0:
            x, y = project((Tt @ np.append(q["strike_mark"], 1.0))[:3])
            for k in range(10):
                an = 2 * math.pi * k / 10 + 0.3
                r0, r1 = 7, 17 if k % 2 else 13
                d.line([x + r0 * math.cos(an), y + r0 * math.sin(an), x + r1 * math.cos(an), y + r1 * math.sin(an)],
                       fill=col, width=3)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 210, 40), outline=col, width=2)
        if s["stage"] == "rotate":
            x, y = project((Tt @ np.append(q["capend"], 1.0))[:3])
            r = 22
            a0 = (-s["spin"] * 2.0) % 360.0
            d.arc([x - r, y - r, x + r, y + r], a0, a0 + 250, fill=col, width=4)
            ae = math.radians(a0 + 250)
            hx, hy = x + r * math.cos(ae), y + r * math.sin(ae)
            tx, ty = -math.sin(ae), math.cos(ae)                   # direction of travel (clockwise on screen)
            nx, ny = math.cos(ae), math.sin(ae)
            d.polygon([(hx + 9 * tx, hy + 9 * ty), (hx - 7 * nx, hy - 7 * ny), (hx + 7 * nx, hy + 7 * ny)], fill=col)


# --------------------------------------------------------------------------- #
_G = {}


def _init(parts, info):
    _G["parts"], _G["info"] = parts, info
    _G["scene"] = Scene(parts, (VW * SS, (H - TOP - BOTTOM) * SS))


def _render(job):
    from PIL import Image
    i, ch, st, pw, outdir = job
    parts, info = _G["parts"], _G["info"]
    pose_parts(parts, info, st)
    rods = {X: next(p["rod_out"] for p in parts if p.get("mod") == X and p["name"] == "P16-200 rod") for X in "ABC"}
    arr = _G["scene"].frame(pw["pos"], pw["col"], pw["layers"])
    view = Image.fromarray(arr).resize((VW, H - TOP - BOTTOM), Image.LANCZOS)
    im = Image.new("RGB", (W, H), "white")
    im.paste(view, (0, TOP))
    marks(im, info, st)
    label(im, ch, st, rods, pw["landed"]).save(Path(outdir) / f"f{i:04d}.png")
    return i


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", type=int, default=0, help="render only every Nth frame, as PNGs")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", default="", help="comma-separated frame numbers to render, as PNGs")
    a = ap.parse_args()
    t0 = time.time()
    parts, info, stats = build()
    parts += beaker_parts()
    frames = timeline()
    light = {X: dict(bore=info[X]["bore"], pose=(lambda d: (lambda tl: outlet_pose(d, tl)))(info[X])) for X in "ABC"}
    pw = powder(frames, light)
    fit_camera(parts, info)
    print(f"{len(frames)} frames, {len(frames) / FPS:.1f} s; {len(parts)} parts", flush=True)
    for X in "ABC":
        d = info[X]
        print(X, "tilt0 %.2f" % d["tilt0"], "bore r %.2f" % d["bore"], "ICP %.2f mm" % d["icp_mm"],
              "tap / rear bracket centre behind the hinge (mm):", {k: round(v, 1) for k, v in d["along_mm"].items()},
              flush=True)
    outdir = Path(tempfile.mkdtemp(prefix="dosing-"))
    idx = [i for i in range(len(frames)) if not a.preview or i % a.preview == 0]
    if a.only:
        idx, a.preview = [int(v) for v in a.only.split(",")], 1
    jobs = [(i, frames[i][0], frames[i][1], pw[i], str(outdir)) for i in idx]
    ctx = mp.get_context("fork")
    with ctx.Pool(a.jobs, initializer=_init, initargs=(parts, info)) as pool:
        for n, _ in enumerate(pool.imap_unordered(_render, jobs, chunksize=4)):
            if n % 50 == 0:
                print(f"  {n}/{len(jobs)} frames, {time.time() - t0:.0f} s", flush=True)
    if a.preview:
        print("preview frames in", outdir)
        return
    OUT.mkdir(exist_ok=True)
    mp4, gif = OUT / "dosing_animation.mp4", OUT / "dosing_animation.gif"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(outdir / "f%04d.png"), "-an",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags",
                    "+faststart", str(mp4)], check=True)
    pal = outdir / "pal.png"
    vf = "fps=12.5,scale=960:-1:flags=lanczos"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", f"{vf},palettegen=max_colors=160:stats_mode=diff",
                    str(pal)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-i", str(pal), "-lavfi",
                    f"{vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", str(gif)], check=True)
    if shutil.which("gifsicle"):
        subprocess.run(["gifsicle", "-O3", "--lossy=40", "-b", str(gif)], check=True)
    # storyboard: one frame from each stage
    from PIL import Image
    segs = {}
    for i, (ch, st) in enumerate(frames):
        act = "".join(X for X in "ABC" if st[X]["stage"] in ("tilt", "rotate", "tap"))
        if act:
            segs.setdefault((ch, act, st[act[0]]["stage"]), []).append(i)
    want = [(1, "A", "tilt"), (1, "A", "rotate"), (1, "A", "tap"), (1, "B", "rotate"), (1, "C", "tap"),
            (2, "ABC", "rotate")]
    pick = [segs[k][-1] if k[2] == "tilt" else segs[k][len(segs[k]) * 2 // 3] for k in want if k in segs]
    tiles = [Image.open(outdir / f"f{i:04d}.png").resize((640, 360), Image.LANCZOS) for i in pick]
    sb = Image.new("RGB", (640 * 3, 360 * 2), "white")
    for k, t in enumerate(tiles):
        sb.paste(t, ((k % 3) * 640, (k // 3) * 360))
    sb.save(OUT / "dosing_storyboard.png")
    res = dict(
        what="Animation of the tri-star dosing (tilt, rotate, tap), one auger at a time and all three; see animate_dosing.py",
        frames=len(frames), fps=FPS, seconds=round(len(frames) / FPS, 2), dose_tilt_deg=DOSE_TILT,
        auger_deg_per_s=OMEGA, pinion_ratio=PINION, plunger_stroke_mm=PLUNGE,
        modules={X: dict(onshape_module=(info[X]["k"] == 0), tilt_in_onshape_deg=round(info[X]["tilt0"], 2),
                         rod_out_mm_at={str(t): round(float(np.linalg.norm(
                             (rot(info[X]["hp"], info[X]["hd"], t - info[X]["tilt0"]) @ np.append(info[X]["cp"], 1))[:3]
                             - info[X]["rear"]) - RA.CLOSED), 2) for t in (0, 20, 40, 60, 90)},
                         tube_inner_radius_mm=round(info[X]["bore"], 2), solenoid_icp_rms_mm=round(info[X]["icp_mm"], 3),
                         tap_and_rear_bracket_behind_hinge_mm={k: round(v, 1) for k, v in info[X]["along_mm"].items()})
                 for X in "ABC"},
        beaker=dict(od_mm=BEAKER_OD, h_mm=BEAKER_H, rim_above_shelf_top_mm=RIM_Z),
        camera=CAM, api=dict(stl_exports=stats["exports"], http_requests_incl_redirects=stats["http_requests"],
                             note="0 when the STL cache in /tmp/render_cache is warm"),
        outputs=[str(p.relative_to(HERE)) for p in (mp4, gif, OUT / "dosing_storyboard.png")],
        bytes={p.name: p.stat().st_size for p in (mp4, gif)}, seconds_to_render=round(time.time() - t0, 1))
    (HERE / "actuator-assembly" / "animation.json").write_text(json.dumps(res, indent=1) + "\n")
    shutil.rmtree(outdir)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
