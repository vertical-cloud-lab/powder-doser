"""The pieces the station would go into a glovebox as, and how big each is (issue #228; Ethan's request of 8 Dec).

In a glovebox the station goes in through the antechamber as pieces and is put together inside. Ethan asked for
the size of each piece:

  A. the base with everything fixed to it: the three mounting plates on their hinges, level; the rear and tap
     brackets; the solenoids; the steppers and pinions; the clevis blocks and their screws; the hinge screws.
     No augers, no legs, no actuators;
  B. one leg unit with its actuator: the leg head, the telescoping tube, the foot, the height pin, the U-bracket
     and the P16-200 on its rear pin, swung to where it sits with its module level. At the legs' setting in the
     assembly (390 mm), at the shortest (310 mm), and with the tube and foot slid out;
  C. one auger with its cap.

For each piece it gives the bounding box in the piece's own axes, the widest span (the largest distance between
any two points on it, and which parts those points are on), and the narrowest round bore it would pass through,
turned the best way, with the length it then needs along the bore. The clevis pins and their nuts, and the leg
screws and the nuts in the leg heads' traps, go in loose and aren't counted in any piece.

Built as review_media.py builds the station: poster_figures.station() on Ethan's assembly as the Onshape API
returned it on 8 Dec (assembly_definition_2026-12-08.json, 1 call; the plates are level there), with his parts'
STL exports of 8 Dec cached in /tmp/render_cache (12 exports, 24 requests when the cache is cold) and Actuonix's
P16-200 from ../p16_actuonix.py. Writes pieces.json and media/glovebox_pieces.png.

    python ../p16_actuonix.py      # once: Actuonix's STEP (not committed)
    python pieces.py               # about a minute once the cache is warm
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, squareform

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import poster_figures as PF      # noqa: E402
import render_actuators as RA    # noqa: E402
import review_media as RM        # noqa: E402

DEFN = HERE / "assembly_definition_2026-12-08.json"
ANTECHAMBER = dict(diameter=390.0, length=600.0)       # the example UNILAB's main antechamber (envelope.py)
SETTINGS = (390, 310)                                  # legs: as set in the assembly, and the shortest

A_KEYS = {"plate", "tap", "bracket", "solenoid", "stepper", "pinion", "clevis", "cb_screw", "cb_nut", "hinge_screw"}
B_KEYS = {"leg", "tube", "foot", "height_pin", "wing_nut", "foot_screw", "foot_nut", "ubracket", "ub_screw",
          "ub_nut", "rear_pin", "rear_nut", "housing", "rod"}
C_KEYS = {"auger", "cap"}
SLIDES = {"tube", "foot", "foot_screw", "foot_nut"}    # what moves when the leg is set shorter
LOOSE = ["clevis_pin", "clevis_nut", "leg_screw", "leg_nut"]
WHAT = {"base": "base", "plate": "mounting plate", "tap": "tap bracket", "bracket": "rear bracket",
        "stepper": "stepper", "pinion": "pinion", "clevis": "clevis block", "solenoid": "solenoid",
        "leg": "leg head", "tube": "leg tube", "foot": "foot", "housing": "actuator housing", "rod": "actuator rod",
        "ubracket": "U-bracket", "wing_nut": "wing nut", "height_pin": "height pin", "auger": "auger",
        "cap": "auger cap", "hinge_screw": "hinge screw", "cb_screw": "clevis-block screw", "rear_pin": "rear pin",
        "rear_nut": "rear-pin nut", "foot_screw": "foot screw", "foot_nut": "foot nut", "ub_screw": "U-bracket screw",
        "ub_nut": "U-bracket nut"}


def translate(v):
    T = np.eye(4)
    T[:3, 3] = v
    return T


# --------------------------------------------------------------------------- #
# geometry
# --------------------------------------------------------------------------- #
def points(sel):
    """Every vertex of the selection (world, mm), with the key of the part it belongs to."""
    V, K = [], []
    for p in sel:
        v = RA.world_mesh(p).vertices
        V.append(v)
        K += [p["key"]] * len(v)
    return np.vstack(V), np.array(K)


def _circle3(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:                                   # collinear: the widest pair's circle
        pts = np.array([a, b, c])
        i, j = max(((0, 1), (0, 2), (1, 2)), key=lambda ij: np.linalg.norm(pts[ij[0]] - pts[ij[1]]))
        o = (pts[i] + pts[j]) / 2
        return o, float(np.linalg.norm(pts[i] - o))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    o = np.array([ux, uy])
    return o, float(np.linalg.norm(a - o))


def min_circle(P):
    """Smallest circle round 2-D points P (Welzl, iterative): centre, radius."""
    P = P[np.random.default_rng(0).permutation(len(P))]
    c, r = P[0], 0.0
    eps = 1e-7
    for i in range(1, len(P)):
        if np.linalg.norm(P[i] - c) > r + eps:
            c, r = P[i], 0.0
            for j in range(i):
                if np.linalg.norm(P[j] - c) > r + eps:
                    c = (P[i] + P[j]) / 2
                    r = float(np.linalg.norm(P[i] - c))
                    for k in range(j):
                        if np.linalg.norm(P[k] - c) > r + eps:
                            c, r = _circle3(P[i], P[j], P[k])
    return c, r


def basis(u):
    u = u / np.linalg.norm(u)
    a = np.array([1.0, 0, 0]) if abs(u[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(u, a)
    e1 /= np.linalg.norm(e1)
    return u, e1, np.cross(u, e1)


def bore(H, u):
    """Diameter of the smallest round bore along u that H passes through, and the length it needs along u."""
    u, e1, e2 = basis(u)
    P = np.c_[H @ e1, H @ e2]
    P = P[ConvexHull(P).vertices]
    _, r = min_circle(P)
    s = H @ u
    return 2 * r, float(s.max() - s.min())


def fibonacci(n):
    """n directions spread over the upper hemisphere (a bore along u is the same as along -u)."""
    i = np.arange(n) + 0.5
    z = 1 - i / n
    phi = math.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - z * z)
    return np.c_[r * np.cos(phi), r * np.sin(phi), z]


def narrowest_bore(H, n=3000, max_length=None):
    """Search directions for the smallest bore; then refine around the best few."""
    cands = []
    for u in fibonacci(n):
        d, L = bore(H, u)
        if max_length is None or L <= max_length:
            cands.append((d, L, u))
    cands.sort(key=lambda c: c[0])
    best = cands[0]
    for d0, L0, u0 in cands[:8]:
        u, step = u0, 0.05
        cur = (d0, L0, u0)
        while step > 2e-4:
            moved = False
            _, e1, e2 = basis(u)
            for v in (e1, -e1, e2, -e2):
                w = u + step * v
                w /= np.linalg.norm(w)
                d, L = bore(H, w)
                if d < cur[0] - 1e-6 and (max_length is None or L <= max_length):
                    cur, u, moved = (d, L, w), w, True
                    break
            if not moved:
                step /= 2
        if cur[0] < best[0]:
            best = cur
    return best


def measure(sel, frame, axes):
    """Bounding box in `frame` (world <- piece), widest span and narrowest bore of the parts in sel."""
    V, K = points(sel)
    hull = ConvexHull(V)
    H, HK = V[hull.vertices], K[hull.vertices]
    Fi = np.linalg.inv(frame)
    L = H @ Fi[:3, :3].T + Fi[:3, 3]
    lo, hi = L.min(axis=0), L.max(axis=0)
    D = squareform(pdist(H))
    i, j = np.unravel_index(int(D.argmax()), D.shape)
    d, length, u = narrowest_bore(H)
    u_piece = Fi[:3, :3] @ u
    return dict(
        box_mm={a: round(float(h - l), 1) for a, l, h in zip(axes, lo, hi)},
        box_from_mm={a: [round(float(l), 1), round(float(h), 1)] for a, l, h in zip(axes, lo, hi)},
        widest_span_mm=round(float(D[i, j]), 1),
        widest_span_between=[dict(part=WHAT.get(str(HK[k]), str(HK[k])),
                                  at_mm=[round(float(x), 1) for x in (Fi[:3, :3] @ H[k] + Fi[:3, 3])])
                             for k in (i, j)],
        narrowest_bore_mm=dict(diameter=round(d, 1), length_along_bore=round(length, 1),
                               bore_axis_in_piece=[round(float(x), 3) for x in u_piece * np.sign(u_piece[np.argmax(np.abs(u_piece))])]),
        fits_example_antechamber=bool(d <= ANTECHAMBER["diameter"] and length <= ANTECHAMBER["length"]),
        parts=sorted({WHAT.get(p["key"], p["key"]) for p in sel}),
    ), (V, K, H, (H[i], H[j]))


# --------------------------------------------------------------------------- #
# the pieces
# --------------------------------------------------------------------------- #
def load():
    defn = json.loads(DEFN.read_text())
    parts, mods, stats, fits = PF.station(defn)
    return defn, parts, mods, stats


def piece_a(base, modules, theta=0.0):
    out = [base]
    for m in modules:
        out += [dict(p, M=m.F @ M) for p, M in zip(m.parts, m.pose(theta)) if p["key"] in A_KEYS]
    return out


def piece_b(m, shorter_by=0.0):
    out = []
    for p, M in zip(m.parts, m.pose(0.0)):
        if p["key"] in B_KEYS:
            W = m.F @ M
            if p["key"] in SLIDES:
                W = translate((0.0, 0.0, shorter_by)) @ W
            out.append(dict(p, M=W))
    return out


def piece_c(m):
    return [dict(p, M=m.F @ M) for p, M in zip(m.parts, m.pose(0.0)) if p["key"] in C_KEYS]


def main():
    defn, parts, mods, stats = load()
    base = next(p for p in parts if p["key"] == "base")
    modules = [RM.Module(parts, mods, k) for k in range(3)]
    shelf_underside = float(RA.world_mesh(base).vertices[:, 2].min())
    feet = [p for p in parts if p["key"] == "foot"]
    setting_now = round(shelf_underside - min(float(RA.world_mesh(p).vertices[:, 2].min()) for p in feet), 1)
    res = dict(
        assembly=DEFN.name, tilt_in_assembly_deg=[round(m.tilt_now, 2) for m in modules],
        leg_setting_in_assembly_mm=setting_now,
        onshape=dict(stl_exports=stats["exports"], http_requests=stats["http_requests"],
                     note="0 when /tmp/render_cache is warm; plus 1 call for the assembly definition"),
        example_antechamber_mm=ANTECHAMBER, loose=LOOSE,
    )
    geo = {}
    # A. the base and what's fixed to it, plates level; and with the plates folded up, for comparison
    world = np.eye(4)
    for theta in (0.0, 90.0):
        r, g = measure(piece_a(base, modules, theta), world, ("x", "y", "z"))
        r["plates_deg"] = theta
        res[f"A_base_group_plates_{int(theta)}"] = r
        geo[f"A{int(theta)}"] = g
    r, _ = measure([base], world, ("x", "y", "z"))
    res["base_alone"] = r
    # B. a leg unit with its actuator, in the leg's frame (x across, y outward, z up; z = 0 at the shelf's underside)
    m = modules[1]
    leg = next(p for p in piece_b(m) if p["key"] == "leg")
    for s in SETTINGS:
        sel = piece_b(m, shorter_by=setting_now - s)
        r, g = measure(sel, leg["M"], ("x_across", "y_outward", "z_up"))
        r["leg_setting_mm"] = s
        res[f"B_leg_unit_with_actuator_{s}"] = r
        geo[f"B{s}"] = g
    sel = [p for p in piece_b(m) if p["key"] not in SLIDES]          # height pin out, tube and foot slid out
    r, _ = measure(sel, leg["M"], ("x_across", "y_outward", "z_up"))
    res["B_head_with_actuator_no_tube"] = r
    res["B_actuator"] = dict(rod_out_mm=round(m.rod_out, 1), note="swung on its rear pin to where it sits with its "
                             "module level; unpinned at the clevis, it swings freely, so tie it to the leg")
    # C. an auger with its cap, in its module's frame at 0 deg (x along the hinge, y outward along the auger, z up)
    sel = piece_c(m)
    r, g = measure(sel, m.F, ("x", "y_along_auger", "z"))
    res["C_auger_with_cap"] = r
    geo["C"] = g
    res["figure"] = figure(res, piece_a(base, modules, 0.0), piece_b(m), leg["M"], piece_c(m), m.F)
    (HERE / "pieces.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return res, geo


# --------------------------------------------------------------------------- #
# the figure: shaded parallel views (VTK), dimensions drawn on top (matplotlib), every view at one scale
# --------------------------------------------------------------------------- #
INK, DIM, SOFT = "#222222", "#5a5a5a", "#6b6b6b"
SCALE = 0.0167                       # inches of figure per mm of part
PX_PER_MM = 4.0


def ortho(sel, T, cam_dir, up, box, px_per_mm=PX_PER_MM, ss=2):
    """Shaded parallel view of sel, each part moved by T first, seen from cam_dir with `up` up. box = (u0, u1, v0,
    v1): the view's own right and up coordinates (mm) that the image covers."""
    import vtk
    from PIL import Image
    from vtkmodules.util.numpy_support import vtk_to_numpy
    u0, u1, v0, v1 = box
    W, H = int(round((u1 - u0) * px_per_mm)), int(round((v1 - v0) * px_per_mm))
    d = np.asarray(cam_dir, float) / np.linalg.norm(cam_dir)
    up = np.asarray(up, float)
    right = np.cross(up, d)
    fc = (u0 + u1) / 2 * right + (v0 + v1) / 2 * up
    ren = vtk.vtkRenderer()
    ren.SetBackground(1.0, 1.0, 1.0)
    for p in sel:
        ren.AddActor(PF._actor(dict(p, M=T @ p["M"])))
    c = ren.GetActiveCamera()
    c.ParallelProjectionOn()
    c.SetFocalPoint(*fc)
    c.SetPosition(*(fc + 3000.0 * d))
    c.SetViewUp(*up)
    c.SetParallelScale((v1 - v0) / 2)
    ren.ResetCameraClippingRange()
    ren.AutomaticLightCreationOff()
    for pos, inten in (((0.35, 0.65, 1.0), 0.80), ((-0.7, -0.1, 0.6), 0.35), ((0.0, -1.0, -0.2), 0.12)):
        li = vtk.vtkLight()
        li.SetLightTypeToCameraLight()
        li.SetPosition(*pos)
        li.SetIntensity(inten)
        ren.AddLight(li)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(0)
    win.SetSize(W * ss, H * ss)
    win.AddRenderer(ren)
    win.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.ReadFrontBufferOff()
    w2i.SetInputBufferTypeToRGB()
    w2i.Update()
    img = vtk_to_numpy(w2i.GetOutput().GetPointData().GetScalars()).reshape(H * ss, W * ss, -1)[::-1].copy()
    win.Finalize()
    return np.asarray(Image.fromarray(img).resize((W, H), Image.LANCZOS))


def _arrow(ax, a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<|-|>", color=DIM, lw=0.8, shrinkA=0, shrinkB=0,
                                                    mutation_scale=7))


def hdim(ax, x0, x1, y, text, from_y=(None, None), above=False, size=10):
    """Horizontal dimension at height y, extension lines up (or down) from the features at from_y."""
    for x, fy in zip((x0, x1), from_y):
        if fy is not None:
            ax.plot([x, x], [fy + (3 if fy < y else -3), y + (4 if fy < y else -4)], color=DIM, lw=0.6)
    _arrow(ax, (x0, y), (x1, y))
    ax.text((x0 + x1) / 2, y + (3 if above else -3), text, ha="center", va="bottom" if above else "top",
            fontsize=size, color=INK)


def vdim(ax, y0, y1, x, text, from_x=(None, None), size=10):
    """Vertical dimension at x, extension lines across from the features at from_x; the text to its right."""
    for y, fx in zip((y0, y1), from_x):
        if fx is not None:
            ax.plot([fx + (3 if fx < x else -3), x + (4 if fx < x else -4)], [y, y], color=DIM, lw=0.6)
    _arrow(ax, (x, y0), (x, y1))
    ax.text(x + 4, (y0 + y1) / 2, text, ha="left", va="center", rotation=90, fontsize=size, color=INK)


def span(ax, p, q, text, size=10, side=1.0):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=INK, lw=1.3, solid_capstyle="round")
    ax.plot([p[0], q[0]], [p[1], q[1]], "o", color=INK, ms=4.5, mec="white", mew=0.8)
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    if ang > 90 or ang < -90:
        ang += 180
    n = np.array([-math.sin(math.radians(ang)), math.cos(math.radians(ang))]) * 5 * side
    mid = (np.asarray(p[:2]) + np.asarray(q[:2])) / 2 + n
    ax.text(mid[0], mid[1], text, ha="center", va="bottom" if side > 0 else "top", rotation=ang,
            rotation_mode="anchor", fontsize=size, color=INK, fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.2))


def figure(res, A, B, leg_frame, C, mod_frame):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    a, ba = res["A_base_group_plates_0"], res["base_alone"]
    b, b310, c = res["B_leg_unit_with_actuator_390"], res["B_leg_unit_with_actuator_310"], res["C_auger_with_cap"]
    ax_, ay_, az_ = (a["box_from_mm"][k] for k in ("x", "y", "z"))
    by_, bz_ = b["box_from_mm"]["y_outward"], b["box_from_mm"]["z_up"]
    cy_, cz_ = c["box_from_mm"]["y_along_auger"], c["box_from_mm"]["z"]
    # each panel: (box in its own view coordinates, where it goes on the sheet), mm at the drawing's scale
    box = {"plan": (-185.0, 240.0, -222.0, 192.0), "front": (-185.0, 240.0, -38.0, 82.0),
           "leg": (60.0, 400.0, -452.0, 24.0), "auger": (-22.0, 318.0, -62.0, 32.0)}
    wl, wr, gap, top, cap = 425.0, 340.0, 45.0, 150.0, 74.0
    W = 25 + wl + gap + wr + 20
    left_h = (box["plan"][3] - box["plan"][2]) + cap + (box["front"][3] - box["front"][2])
    right_h = (box["leg"][3] - box["leg"][2]) + cap + (box["auger"][3] - box["auger"][2])
    Hs = top + max(left_h, right_h) + 30
    fig = plt.figure(figsize=(W * SCALE, Hs * SCALE), dpi=200)

    def panel(name, x, y_top, title, img, sub=None):
        u0, u1, v0, v1 = box[name]
        w, h = u1 - u0, v1 - v0
        ax = fig.add_axes([x / W, (Hs - y_top - h) / Hs, w / W, h / Hs])
        ax.imshow(img, extent=(u0, u1, v0, v1), interpolation="antialiased")
        ax.set_xlim(u0, u1)
        ax.set_ylim(v0, v1)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.text(x / W, 1 - (y_top - 22) / Hs, title, fontsize=12.5, fontweight="bold", color=INK, va="bottom")
        if sub:
            fig.text(x / W, 1 - (y_top - 18) / Hs, sub, fontsize=9.5, color=SOFT, va="top")
        return ax

    # A, from above
    img = ortho(A, np.eye(4), (0, 0, 1), (0, 1, 0), box["plan"])
    p, q = (np.array(e["at_mm"]) for e in a["widest_span_between"])
    ax = panel("plan", 25, top, "A  The base and everything fixed to it, plates level: from above", img,
               sub=f"Widest span: from the outer corner of one arm to the far stepper, which sits "
                   f"{abs(q[2] - p[2]):.0f} mm higher")
    span(ax, p, q, f"widest span {a['widest_span_mm']:.1f}")
    c1, c2 = (np.array(e["at_mm"]) for e in ba["widest_span_between"])
    lo_, hi_ = sorted((c1, c2), key=lambda v: v[0])
    hdim(ax, lo_[0], hi_[0], -150.0, f"{ba['widest_span_mm']:.1f}  the base alone, arm corner to arm corner",
         from_y=(lo_[1], hi_[1]), size=9.5)
    hdim(ax, ax_[0], ax_[1], -192.0, f"{a['box_mm']['x']:.1f}  overall", from_y=(-150.0, q[1]), size=9.5)
    vdim(ax, ay_[0], ay_[1], 200.0, f"{a['box_mm']['y']:.1f}", from_x=(None, None))
    # A, from the front
    y_front = top + (box["plan"][3] - box["plan"][2]) + cap
    img = ortho(A, np.eye(4), (0, -1, 0), (0, 0, 1), box["front"])
    ax = panel("front", 25, y_front, "A  from the side", img,
               sub="The clevis blocks, under the plates, are the lowest points")
    vdim(ax, az_[0], az_[1], 200.0, f"{a['box_mm']['z']:.1f}")
    # B, from the side, in the leg's frame (outward to the right)
    xr = 25 + wl + gap
    img = ortho(B, np.linalg.inv(leg_frame), (1, 0, 0), (0, 0, 1), box["leg"])
    ax = panel("leg", xr, top, f"B  A leg unit with its actuator, legs at {b['leg_setting_mm']} mm", img,
               sub=f"{b['box_mm']['x_across']:.0f} mm across. The actuator is swung on its rear pin to where it "
                   f"sits with the plate level")
    p, q = (np.array(e["at_mm"]) for e in b["widest_span_between"])
    span(ax, (p[1], p[2]), (q[1], q[2]), f"widest span {b['widest_span_mm']:.1f}", side=-1.0)
    hdim(ax, by_[0], by_[1], -425.0, f"{b['box_mm']['y_outward']:.1f}", from_y=(p[2], bz_[0]))
    vdim(ax, bz_[0], bz_[1], 362.0, f"{b['box_mm']['z_up']:.1f}   ({b310['box_mm']['z_up']:.1f} at 310 mm)")
    # C, from the side, in its module's frame
    y_aug = top + (box["leg"][3] - box["leg"][2]) + cap
    img = ortho(C, np.linalg.inv(mod_frame), (1, 0, 0), (0, 0, 1), box["auger"])
    ax = panel("auger", xr, y_aug, "C  An auger with its cap", img,
               sub=f"{c['box_mm']['z']:.0f} mm across its gear; the tube and the cap are under 30 mm")
    hdim(ax, cy_[0], cy_[1], -42.0, f"{c['box_mm']['y_along_auger']:.1f}", from_y=(cz_[0], cz_[0]))
    vdim(ax, cz_[0], cz_[1], 262.0, f"{c['box_mm']['z']:.1f}")
    fig.text(25 / W, 1 - 30 / Hs, "The pieces the tri-auger station would go into a glovebox as", fontsize=19,
             fontweight="bold", color=INK, va="top")
    fig.text(25 / W, 1 - 64 / Hs, "Ethan's Onshape assembly and parts as of 8 Dec 2026. All four views are at the "
             "same scale; dimensions in mm. The widest span is the largest distance between any two points, in 3D.",
             fontsize=10.5, color=SOFT, va="top")
    fig.text(25 / W, 1 - 84 / Hs, f"Each would pass the example UNILAB antechamber (Ø390 × 600 mm). The smallest round "
             f"opening each passes, turned the best way: A Ø{a['narrowest_bore_mm']['diameter']:.0f}, "
             f"B Ø{b['narrowest_bore_mm']['diameter']:.0f}, C Ø{c['narrowest_bore_mm']['diameter']:.0f}.",
             fontsize=10.5, color=SOFT, va="top")
    out = HERE / "media" / "glovebox_pieces.png"
    fig.savefig(out, dpi=200, facecolor="white")
    plt.close(fig)
    return dict(file=str(out.relative_to(HERE)), size_px=[int(round(W * SCALE * 200)), int(round(Hs * SCALE * 200))])


if __name__ == "__main__":
    main()
