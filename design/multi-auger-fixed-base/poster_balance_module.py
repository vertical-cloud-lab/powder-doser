"""Two more poster figures for the tri-star (issue #204, 1 Dec 2026, take five).

Ethan asked for:

  1. the latest labelled render (take four: poster_figures.fig_labeled, the first render's 24 deg view, every part by
     its name only) with the scale and the table under it, and a beaker on a column in the scale, the beaker's top just
     below the tri-star base; the labels kept as they are                    -> poster/tristar_labeled_balance.png
  2. one third of the assembly, labelled to say what the actuator, the stepper and gears, and the solenoid do to
     run the doser: tilt, rotate, tap                                         -> poster/tristar_module_functions.png

Figure 1 is take four with things added, nothing moved:
  * the station and its camera are take four's (poster_figures.station, fit_camera(STATION_CAM)), so the station
    renders exactly as before; the labels are take four's 16 names, sizes and sides, re-anchored on what is visible;
  * the balance is hr250az.py's A&D HR-250AZ (the same body as the HR-100A), pan on the beaker axis and display facing
    the front gap, as on 30 Nov, with its lid lifted off: the column comes up through the open top;
  * the table top is the one in Ethan's assembly (847 x 847 x 6 mm, its top 390 mm under the shelf's underside),
    centred under the station; it fades into the white margins at the render's sides, and gets soft contact shadows;
  * the column (a printed tube on the pan) and a 250 mL low-form beaker (ISO 3819: dia 70 x 95), its rim RIM_GAP under
    the base's underside.  That beaker catches all three outlets at every tilt (dia 41-64 mm).
Figure 2 is module A (the one in Ethan's assembly, front right) with its leg, its actuator and hardware, and the
base's lobe (the base cut at 60 deg either side of the module), from the solenoid's side and the beaker's.

    xvfb-run -a python poster_balance_module.py            # both figures, about 2 min once the STL cache is warm
    xvfb-run -a python poster_balance_module.py --only balance|module
Writes poster/balance_module.json (where everything sits, the clearances, the labels).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import textwrap
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import poster_figures as PF                                   # noqa: E402

POSTER = HERE / "poster"

# --------------------------------------------------------------------------- #
# figure 1: the scale, the table, the column and the beaker
# --------------------------------------------------------------------------- #
SHELF_UNDERSIDE_Z = -6.0               # the base's underside (world z; its top face is z = 0)
RIM_GAP = 3.0                          # the beaker's rim under the base's underside (mm)
BEAKER = dict(name="250 mL low-form beaker (ISO 3819)", d=70.0, h=95.0, wall=1.6, bead=1.3)
COLUMN = dict(d=50.0, wall=1.6, seat_d=74.0, seat_t=3.0, foot_d=80.0, foot_t=3.0)
LID = ("lid frame", "lid handle, knob and latch", "lid glass")      # lifted off: the column comes up through the top
TABLE_COL = (0.80, 0.78, 0.74)
COLUMN_COL = (0.60, 0.74, 0.84)        # printed, in the brackets' light blue
BEAKER_COL, BEAKER_OPACITY = (0.86, 0.93, 0.97), 0.35
FADE_PX = 320                          # the table fades to white over this many px at the render's sides
SHADOW = dict(cell=2.0, contact_mm=25.0, contact_sigma=7.0, contact=0.42, ambient_sigma=40.0, ambient=0.16)


def which(parts, point):
    """The part (key, or key: piece) nearest a point."""
    import render_actuators as RA
    best, name = 1e9, ""
    for p in parts:
        m = RA.world_mesh(p)
        b = m.bounds
        if np.all(point >= b[0] - 2) and np.all(point <= b[1] + 2):
            dd = float(np.min(np.linalg.norm(m.vertices - point, axis=1)))
            if dd < best:
                best, name = dd, p["key"] + (": " + p["piece"] if p.get("piece") else "")
    return name


def cq_mesh(shape, tol=0.08, ang=0.2):
    import render_actuators as RA
    return RA.tess(shape, tol, ang)


def beaker_mesh():
    """An open glass beaker, origin at the centre of its base, with a rolled rim."""
    import cadquery as cq
    b = BEAKER
    r = b["d"] / 2
    cup = cq.Workplane("XY").circle(r).extrude(b["h"] - b["bead"]).faces(">Z").shell(-b["wall"])
    bead = cq.Solid.makeTorus(r - b["wall"] / 2, b["bead"], pnt=cq.Vector(0, 0, b["h"] - b["bead"]))
    return cq_mesh(cup.union(cq.Workplane("XY").add(bead)))


def balance_scene(parts, table):
    """Everything figure 1 adds under the station: [part dicts] (key, mesh, M, colour, opacity) and a record."""
    import hr250az as HZ
    import render_actuators as RA
    import trimesh
    tw = RA.world_mesh(table)
    lo, hi = tw.bounds
    bench_z = float(hi[2])
    shift = np.eye(4)
    shift[:2, 3] = -(lo[:2] + hi[:2]) / 2                      # centred under the station
    out = [dict(key="table", mesh=tw, M=shift, color=TABLE_COL, metal=False)]
    Mb = np.eye(4)
    Mb[2, 3] = bench_z
    for p in HZ.hr250az_parts():
        if p["name"] in LID:
            continue
        out.append(dict(key="balance", piece=p["name"], mesh=RA.tess(p["shape"], 0.15, 0.25, "hr:" + p["name"]), M=Mb,
                        color=p["color"], opacity=p["opacity"], metal=p["name"] in ("pan", "breeze ring")))
    pan_top = bench_z + HZ.HR["pan_z"]
    rim = SHELF_UNDERSIDE_Z - RIM_GAP
    bottom = rim - BEAKER["h"]
    c = COLUMN
    seat0 = bottom - c["seat_t"]
    pieces = [
        ("column foot", trimesh.creation.cylinder(radius=c["foot_d"] / 2, height=c["foot_t"]), pan_top, pan_top + c["foot_t"]),
        ("column tube", trimesh.creation.annulus(r_min=c["d"] / 2 - c["wall"], r_max=c["d"] / 2,
                                                height=seat0 - pan_top - c["foot_t"]), pan_top + c["foot_t"], seat0),
        ("column seat", trimesh.creation.cylinder(radius=c["seat_d"] / 2, height=c["seat_t"]), seat0, bottom),
    ]
    for name, m, z0, z1 in pieces:
        M = np.eye(4)
        M[2, 3] = (z0 + z1) / 2
        out.append(dict(key="column", piece=name, mesh=m, M=M, color=COLUMN_COL, metal=False))
    Mk = np.eye(4)
    Mk[2, 3] = bottom
    out.append(dict(key="beaker", mesh=beaker_mesh(), M=Mk, color=BEAKER_COL, opacity=BEAKER_OPACITY, metal=True))
    # clearances: the beaker and column against the station (the moving parts and the base), and the balance
    station = [p for p in parts]
    bk = [p for p in out if p["key"] in ("beaker", "column")]
    d_bk, pa, pb = RA.min_distance(bk, station, n=150000)
    bal = [p for p in out if p["key"] == "balance" and p.get("opacity", 1.0) >= 1.0]
    d_bal, qa, qb = RA.min_distance(bal, station, n=150000)
    rec = dict(bench_z=round(bench_z, 2), shelf_underside_above_bench=round(SHELF_UNDERSIDE_Z - bench_z, 2),
               table=dict(size_mm=[round(float(v), 1) for v in (hi - lo)], moved_xy_mm=[round(float(v), 1) for v in shift[:2, 3]],
                          note="Ethan's table top, centred under the station"),
               balance=dict(model="A&D HR-250AZ (hr250az.py)", pan_on_beaker_axis=True, display="toward -y, the front gap",
                            lid="lifted off", pan_top_above_bench=HZ.HR["pan_z"], rim_above_bench=HZ.HR["rim_top"]),
               beaker=dict(BEAKER, rim_z=rim, rim_below_base_mm=RIM_GAP, rim_above_bench=round(rim - bench_z, 1),
                           bottom_above_bench=round(bottom - bench_z, 1)),
               column=dict(COLUMN, height_from_pan_mm=round(bottom - pan_top, 1),
                           note="a thin-walled printed tube: the balance's 252 g has to cover it, the beaker and the powder"),
               clearance_mm=dict(beaker_and_column_to_station=round(d_bk, 1), near_station_part=which(station, pb),
                                 balance_to_station=round(d_bal, 1), balance_part=which(bal, qa),
                                 balance_near_station_part=which(station, qb)))
    return out, rec


def homography(Mp, z0):
    """3x3 map from (x, y, 1) on the plane z = z0 to the image's pixels (homogeneous)."""
    return np.c_[Mp[[0, 1, 3], 0], Mp[[0, 1, 3], 1], z0 * Mp[[0, 1, 3], 2] + Mp[[0, 1, 3], 3]]


def shadow_map(objs, bench_z, half=520.0):
    """Soft shadows on the table, seen from straight above: a dark contact shadow under whatever comes within
    contact_mm of the table (feet, the balance's base) and a faint wide one under everything.  -> (map, grid info)."""
    import render_actuators as RA
    from scipy import ndimage
    s = SHADOW
    n = int(2 * half / s["cell"])
    near, allc = np.zeros((n, n)), np.zeros((n, n))
    for p in objs:
        m = RA.world_mesh(p)
        pts = np.vstack([m.sample(min(60000, max(2000, int(m.area / 4)))), m.vertices])
        ij = np.floor((pts[:, :2] + half) / s["cell"]).astype(int)
        ok = (ij >= 0).all(1) & (ij < n).all(1)
        np.add.at(allc, (ij[ok, 1], ij[ok, 0]), 1.0 if p.get("opacity", 1.0) >= 1 else 0.3)
        c = ok & (pts[:, 2] < bench_z + s["contact_mm"])
        np.add.at(near, (ij[c, 1], ij[c, 0]), 1.0)
    near = ndimage.binary_fill_holes(ndimage.binary_closing(near > 0, iterations=3)).astype(float)
    allc = ndimage.binary_closing(allc > 0, iterations=2).astype(float)
    a = ndimage.gaussian_filter(near, s["contact_sigma"] / s["cell"])
    b = ndimage.gaussian_filter(allc, s["ambient_sigma"] / s["cell"])
    sh = 1.0 - (1.0 - s["contact"] * np.clip(a * 1.6, 0, 1)) * (1.0 - s["ambient"] * np.clip(b * 1.3, 0, 1))
    return sh, half


def shade_table(img, Mp, mask, bench_z, objs):
    """Contact shadows on the table pixels, then fade the table to white toward the render's left and right edges."""
    from scipy import ndimage
    H, W = mask.shape
    sh, half = shadow_map(objs, bench_z)
    Hm = homography(Mp, bench_z)
    yy, xx = np.nonzero(mask)
    q = np.linalg.solve(Hm, np.vstack([xx + 0.5, yy + 0.5, np.ones(len(xx))]))
    wx, wy = q[0] / q[2], q[1] / q[2]
    cell = SHADOW["cell"]
    s = ndimage.map_coordinates(sh, [(wy + half) / cell - 0.5, (wx + half) / cell - 0.5], order=1, mode="constant")
    out = img.astype(float)
    out[yy, xx] *= (1.0 - s)[:, None]
    d = np.minimum(xx, W - 1 - xx) / FADE_PX
    w = np.clip(d, 0, 1)
    w = w * w * (3 - 2 * w)                                    # smoothstep
    out[yy, xx] = w[:, None] * out[yy, xx] + (1 - w[:, None]) * 255.0
    return np.clip(out, 0, 255).astype(np.uint8)


def fig_balance(parts, table, size=(2200, 2300)):
    """Take four's labelled render with the balance, the table, the column and the beaker under the station."""
    t0 = time.time()
    extra, rec = balance_scene(parts, table)
    cam = PF.fit_camera(parts, PF.STATION_CAM, size, frac=0.96)     # take four's camera: fitted to the station alone
    scene = parts + extra
    img, Mp = PF.render(scene, cam, size)
    opaque = [p for p in scene if p.get("opacity", 1.0) >= 1.0]       # glass is see-through for the labels too
    ids = PF.id_image(opaque, cam, size)
    t_idx = next(i for i, p in enumerate(opaque) if p["key"] == "table")
    img = shade_table(img, Mp, ids == t_idx, rec["bench_z"], [p for p in scene if p["key"] != "table"])
    anc = PF.anchors(ids, opaque, PF.LABEL_KEYS)
    labels = [(k, (PF.NAMES[k][0], None)) for k in PF.LABEL_KEYS]
    out = POSTER / "tristar_labeled_balance.png"
    placed = PF.callouts(img, anc, labels, margin=PF.LABEL_MARGIN, out=out, name_px=PF.NAME_PX, sides=PF.FIRST_SIDES)
    # where the beaker shows: its rim's centre in the figure
    rim = PF.project(Mp, np.array([[0.0, 0.0, rec["beaker"]["rim_z"]]]))[0]
    return dict(file=out.name, seconds=round(time.time() - t0, 1), size=[size[0] + 2 * PF.LABEL_MARGIN, size[1]],
                camera="take four's (poster_figures.STATION_CAM fitted to the station alone)", labels=placed,
                missing=[k for k in PF.LABEL_KEYS if k not in anc], beaker_rim_px=[round(rim[0] + PF.LABEL_MARGIN), round(rim[1])],
                **rec)


# --------------------------------------------------------------------------- #
# figure 2: one module, what makes it run
# --------------------------------------------------------------------------- #
ACCENT = (106, 76, 226)                # the poster's purple (#6a4ce2, the cost and comparison charts)
INK, INK2 = (25, 25, 25), (70, 70, 70)
MODULE = 0                             # module A: front right, the one Ethan's assembly holds
MODULE_DIR = (0.75, -0.45, 0.45)       # camera, in the module frame (X along the hinge, toward the solenoid; Y out; Z up)
FUNCTIONS = [  # (number, title, body, [keys the leaders go to], side)
    ("1", "Tilt: linear actuator",
     "The Actuonix P16-200 pushes on the clevis block under the mounting plate. The plate and its auger swing on "
     "the hinge, from flat to 90°, tipping the outlet down over the beaker. Its potentiometer reports the tilt.",
     ["housing"], "R"),
    ("2", "Rotate: stepper motor and gears",
     "The NEMA 11 stepper turns the 20-tooth pinion, which drives the auger's 44-tooth gear. The turning auger "
     "screws powder along the tube and out of the outlet: the main dose.",
     ["stepper", "pinion"], "L"),
    ("3", "Tap: solenoid",
     "A 12 V pulse drives the solenoid's plunger into the tube, and its spring pulls it back. Each tap shakes "
     "loose a few grains, for the last milligrams of a dose.",
     ["solenoid"], "L"),
]


def module_scene(parts, mods, k=MODULE):
    """Module k, its leg, actuator and hardware, and the base's lobe (cut at 60 deg either side of the module)."""
    import render_actuators as RA
    import trimesh
    F = PF.module_frame(mods[k])
    base = next(p for p in parts if p["key"] == "base")
    sec = RA.world_mesh(base)
    th = math.atan2(F[1, 1], F[0, 1])
    for s in (+1, -1):
        a = th + s * math.radians(60.0)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        sec = trimesh.intersections.slice_mesh_plane(sec, plane_normal=np.cross([0.0, 0.0, 1.0], d) * (-s),
                                                     plane_origin=(0.0, 0.0, 0.0), cap=True)
    sel = [p for p in parts if p.get("module") == k and p["key"] != "base"]
    sel.append(dict(base, mesh=sec, M=np.eye(4)))
    return sel, F


def wrap_px(d, text, font, width):
    """Greedy word wrap to a pixel width."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def arrow(d, pts, color, width=9, head=34, halo=7, both=False):
    """A polyline with an arrowhead at its end (and its start, if both), on a white halo."""
    pts = [tuple(map(float, p)) for p in pts]

    def headpoly(p_end, p_prev):
        v = np.subtract(p_end, p_prev)
        v = v / (np.linalg.norm(v) + 1e-9)
        nrm = np.array([-v[1], v[0]])
        tip = np.asarray(p_end)
        b = tip - head * v
        return [tuple(tip), tuple(b + 0.5 * head * nrm), tuple(b - 0.5 * head * nrm)]
    body = list(pts)
    # stop the line short of the head(s) so the tip stays sharp
    def shorten(a, b):
        v = np.subtract(a, b)
        L = np.linalg.norm(v)
        return tuple(np.asarray(b) + v * max(L - 0.8 * head, 0) / (L + 1e-9))
    body[-1] = shorten(pts[-1], pts[-2])
    if both:
        body[0] = shorten(pts[0], pts[1])
    heads = [headpoly(pts[-1], pts[-2])] + ([headpoly(pts[0], pts[1])] if both else [])
    d.line(body, fill="white", width=width + 2 * halo, joint="curve")
    for h in heads:
        d.polygon(h, fill="white", outline="white", width=2 * halo)
    d.line(body, fill=color, width=width, joint="curve")
    for h in heads:
        d.polygon(h, fill=color)


def fig_module(parts, mods, size=(1900, 2300), margin=(1080, 1000)):
    """One module, with three callouts: tilt (actuator), rotate (stepper and gears), tap (solenoid), and an arrow
    on the model for each motion."""
    import render_actuators as RA
    from PIL import Image, ImageDraw
    t0 = time.time()
    sel, F = module_scene(parts, mods)
    X, Y, Z, O = F[:3, 0], F[:3, 1], F[:3, 2], F[:3, 3]
    d_world = MODULE_DIR[0] * X + MODULE_DIR[1] * Y + MODULE_DIR[2] * Z
    cam = PF.fit_camera(sel, dict(focal=(0, 0, 0), dir=tuple(d_world), dist=1500.0, angle=17.0), size, frac=0.94)
    img, Mp = PF.render(sel, cam, size)
    ids = PF.id_image(sel, cam, size)
    keys = sorted({k for f in FUNCTIONS for k in f[3]})
    anc = PF.anchors(ids, sel, keys)
    ml, mr = margin
    W, H = size
    canvas = Image.new("RGB", (W + ml + mr, H), "white")
    canvas.paste(Image.fromarray(img), (ml, 0))
    d = ImageDraw.Draw(canvas)

    def px(p):
        q = PF.project(Mp, np.atleast_2d(np.asarray(p, float)))[0]
        return (q[0] + ml, q[1])
    # --- motion arrows on the model ---
    plate = next(p for p in sel if p["key"] == "plate")
    n = plate["M"][:3, 2]                                    # the plate's floor normal: tilted about X
    phi = math.atan2(float(n @ Y), float(n @ Z))             # tilt, about +X
    tilt_deg = abs(math.degrees(phi))
    # 1. tilt: an arc about the hinge axis, beside the plate (toward the camera), from 10 deg below to 25 deg above
    #    the plate's rear end, at the clevis block's radius
    cb = next(p for p in sel if p["key"] == "clevis")
    cbc = RA.world_mesh(cb).bounds.mean(axis=0)
    rel = cbc - O
    R = float(np.hypot(rel @ Y, rel @ Z)) + 22.0
    a0 = math.atan2(float(rel @ Z), float(rel @ Y))
    xoff = 62.0
    arc = [O + xoff * X + R * (math.cos(a) * Y + math.sin(a) * Z) for a in np.linspace(a0 - 0.30, a0 + 0.55, 40)]
    tilt_arc = [px(p) for p in arc]
    # 2. rotate: a ring round the auger, between the plate's front and the tap bracket
    au = next(p for p in sel if p["key"] == "auger")
    V = RA.world_mesh(au).vertices
    c0 = V.mean(axis=0)
    _, _, vt = np.linalg.svd(V - c0, full_matrices=False)
    ax = vt[0] * (1 if vt[0] @ (Z + 0.0 * Y) > 0 else -1)   # along the tube, toward its raised (cap) end
    s_ = (V - c0) @ ax
    rad = float(np.percentile(np.linalg.norm((V - c0) - np.outer(s_, ax), axis=1), 90)) + 9.0
    u1 = np.cross(ax, X)
    u1 /= np.linalg.norm(u1)
    u2 = np.cross(ax, u1)
    cen = c0 + ax * (float(s_.max()) - 45.0)
    ring = [cen + rad * (math.cos(t) * u1 + math.sin(t) * u2) for t in np.linspace(0.4, 0.4 + 1.55 * math.pi, 60)]
    rot_ring = [px(p) for p in ring]
    # 3. tap: along the plunger, from behind the solenoid's cap end to the tube
    sol = [p for p in sel if p["key"] == "solenoid"]
    Ms = sol[0]["M"]
    zl = Ms[:3, 2] / np.linalg.norm(Ms[:3, 2])
    yl = Ms[:3, 1] / np.linalg.norm(Ms[:3, 1])
    tip = Ms[:3, 3] - 10.5 * zl                             # the brass cap's end, at rest
    tap_line = [px(tip + 14.0 * yl + 14.0 * zl), px(tip + 14.0 * yl - 6.0 * zl)]
    arrow(d, tilt_arc, ACCENT, both=True)
    arrow(d, rot_ring, ACCENT)
    arrow(d, tap_line, ACCENT, width=8, head=26)
    # --- callouts ---
    fb, fr, fn = PF.pil_font(70, True), PF.pil_font(48), PF.pil_font(58, True)
    blocks = []
    for num, title, body, ks, side in FUNCTIONS:
        width = (ml if side == "L" else mr) - 150
        lines = wrap_px(d, body, fr, width)
        h = 70 * 1.25 + len(lines) * 48 * 1.32
        a = [anc[k] for k in ks if k in anc]
        ay = float(np.mean([q["y"] for q in a])) if a else H / 2
        blocks.append(dict(num=num, title=title, lines=lines, keys=ks, side=side, h=h, ay=ay, anchors=a, width=width))
    for side in ("L", "R"):
        bs = sorted([b for b in blocks if b["side"] == side], key=lambda b: b["ay"])
        ys = PF.layout_side([(b["ay"], b["h"]) for b in bs], 60, H - 60, gap=90)
        for b, y in zip(bs, ys):
            b["y"] = y
    placed = []
    for b in blocks:
        top = b["y"] - b["h"] / 2
        x_text = 120 if b["side"] == "L" else ml + W + 30
        # number badge
        r = 40
        bx, by = (x_text - 70 if b["side"] == "L" else x_text + 0), top + 42
        tx = x_text if b["side"] == "L" else x_text + 2 * r + 24
        if b["side"] == "R":
            bx = x_text + r
        else:
            bx, tx = 60 + r, 60 + 2 * r + 24
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=ACCENT)
        d.text((bx, by + 2), b["num"], font=fn, fill="white", anchor="mm")
        d.text((tx, top), b["title"], font=fb, fill=INK)
        for i, line in enumerate(b["lines"]):
            d.text((tx, top + 70 * 1.25 + i * 48 * 1.32), line, font=fr, fill=INK2)
        tw = max([d.textlength(b["title"], font=fb)] + [d.textlength(s, font=fr) for s in b["lines"]])
        ly = top + 70 * 0.55
        for a in b["anchors"]:
            ax_, ay_ = a["x"] + ml, a["y"]
            if b["side"] == "L":
                x0 = tx + tw + 20
                path = [(x0, ly), (ml - 20, ly), (ax_, ay_)]
            else:
                x0 = bx - r - 20
                path = [(x0, ly), (ml + W + 10, ly), (ax_, ay_)]
            d.line(path, fill="white", width=11, joint="curve")
            d.line(path, fill=(128, 128, 128), width=4, joint="curve")
            d.ellipse((ax_ - 10, ay_ - 10, ax_ + 10, ay_ + 10), fill=(40, 40, 40), outline="white", width=3)
        placed.append(dict(num=b["num"], title=b["title"], side=b["side"], anchors=[[round(a["x"] + ml), round(a["y"])] for a in b["anchors"]],
                           text_top=round(top), lines=b["lines"]))
    out = POSTER / "tristar_module_functions.png"
    canvas.save(out, dpi=(300, 300))
    return dict(file=out.name, seconds=round(time.time() - t0, 1), size=list(canvas.size), module=MODULE,
                module_tilt_deg=round(tilt_deg, 2), camera_dir_module_frame=list(MODULE_DIR), callouts=placed,
                missing=[k for k in keys if k not in anc],
                arrows=dict(tilt="arc about the hinge axis, %.0f mm out, beside the plate" % R,
                            rotate="ring round the auger, %.0f mm across, near its raised end" % (2 * rad),
                            tap="along the plunger, toward the tube"))


# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["balance", "module"])
    a = ap.parse_args()
    import render_actuators as RA
    t0 = time.time()
    defn = PF.definition()
    parts, mods, stats, fits = PF.station(defn)
    E, _ = RA.ethan_parts(defn, stats)
    table = next(p for p in E if p["name"] == "table top")
    res = dict(model=dict(parts=len(parts), onshape_stl_exports=stats["exports"], http_requests=stats["http_requests"]))
    fj = POSTER / "balance_module.json"
    if a.only and fj.exists():
        res = dict(json.loads(fj.read_text()), **res)
    if a.only in (None, "balance"):
        res["balance"] = fig_balance(parts, table)
    if a.only in (None, "module"):
        res["module"] = fig_module(parts, mods)
    res["seconds"] = round(time.time() - t0, 1)
    fj.write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "balance"}, indent=1, default=str)[:2500])
    print(json.dumps({k: v for k, v in res.get("balance", {}).items() if k != "labels"}, indent=1, default=str)[:2500])


if __name__ == "__main__":
    main()
