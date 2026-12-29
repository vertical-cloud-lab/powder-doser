"""build_check.png: the four joints of BUILD_CHECK.md that need a fix or a plan (P1-P4), as sections through Ethan's
29 Dec parts with the screws drawn in, and the clevis pin's room against tilt (from build_check.json).

    python build_check_fig.py      # after build_check.py (uses its /tmp/render_cache)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import Polygon, Rectangle     # noqa: E402
import numpy as np                                    # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent))
import build_check as BC                              # noqa: E402
import poster_figures as PF                           # noqa: E402
import review_media as RM                             # noqa: E402

COL = dict(base="#e8833a", plate="#f2c230", auger="#7fb77e", bracket="#6fa8dc", screw="#3b3b3b", nut="#888888",
           bad="#c0392b")


def outline(ax, mesh, origin, normal, u, v, color, label=None):
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None:
        return
    first = True
    for e in sec.discrete:
        pts = np.c_[e @ u, e @ v]
        ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor="k", lw=0.6, alpha=0.85,
                             label=label if first else None))
        first = False


def main():
    res = json.loads(BC.OUT.read_text())
    defn = json.loads(BC.DEFN.read_text())
    parts, mods, _, _ = PF.station(defn)
    base = next(p for p in parts if p["key"] == "base")
    m = RM.Module(parts, mods, BC.K)
    Fi = np.linalg.inv(m.F)
    ps = [dict(p, M=m.F @ M) for p, M in zip(m.parts, m.pose(0.0))]

    def mod(p):
        mm = BC.wmesh(p)
        mm.apply_transform(Fi)
        return mm
    B = mod(base)
    get = lambda key: mod(next(p for p in ps if p["key"] == key))
    plate, auger, rear = get("plate"), get("auger"), get("bracket")
    X, Y, Z = np.eye(3)

    fig, axs = plt.subplots(2, 2, figsize=(15, 11.5))
    # ------------------------------------------------------------- P1 hinge (section on the hinge axis, Y = 0)
    ax = axs[0, 0]
    outline(ax, B, [0, 0, 0], Y, X, Z, COL["base"], "base: tower")
    outline(ax, plate, [0, 0, 0], Y, X, Z, COL["plate"], "plate: knuckle")
    outline(ax, auger, [0, 0, 0], Y, X, Z, COL["auger"], "auger's outlet tube")
    h = res["hinge"]
    seat = h["head_seat_x"]
    for L, z0, col, lab in ((25, 0.0, COL["bad"], "M5 x 25 seated on the tower: 2.65 mm into the auger"),
                            (18, 0.0, COL["screw"], "M5 x 18: ends 0.7 mm inside the knuckle")):
        zz = z0 + (3.2 if L == 18 else -3.2)
        ax.add_patch(Rectangle((seat - L, zz - 2.5), L, 5.0, facecolor=col, alpha=0.55, edgecolor=col, label=lab))
        ax.add_patch(Rectangle((seat, zz - 4.25), 5.0, 8.5, facecolor=col, alpha=0.55, edgecolor=col))
    ax.axvline(h["auger_tube_face_on_axis"], color=COL["bad"], ls=":", lw=1)
    ax.annotate(f"{h['room_knuckle_to_auger']} mm: no room for a nut", xy=(14.3, 11), ha="center", fontsize=9)
    ax.set_xlim(-2, 44)
    ax.set_ylim(-16, 16)
    ax.set_title("P1  Hinge pin, section along the hinge axis (drawn offset up/down for clarity)", fontsize=10.5)
    ax.set_xlabel("along the hinge from the module's centre line (mm)")
    # ------------------------------------------------------------- P2 bracket screw at 0 deg (section at X = 24)
    ax = axs[0, 1]
    outline(ax, B, [24, 0, 0], X, Y, Z, COL["base"], "base shelf")
    outline(ax, plate, [24, 0, 0], X, Y, Z, COL["plate"], "plate floor (at 0°)")
    outline(ax, rear, [24, 0, 0], X, Y, Z, COL["bracket"], "rear bracket's foot")
    y0, floor = 124.0, -35.25
    ax.add_patch(Rectangle((y0 - 1.5, floor - 3.4), 3.0, 14 + 3.4 + 0.0, facecolor=COL["screw"], alpha=0.5,
                           label="M3 screw, with 1 mm past its nut"))
    ax.add_patch(Rectangle((y0 - 2.75, floor + 14.0), 5.5, 3.0, facecolor=COL["screw"], alpha=0.5))
    ax.add_patch(Rectangle((y0 - 3.2, floor - 2.4), 6.4, 2.4, facecolor=COL["bad"], alpha=0.6, label="M3 nut under the floor"))
    ax.annotate("2.0 mm floor-to-shelf at 0°;\nnut + 1 mm of screw = 3.4 mm", xy=(y0 + 4, floor - 2.6), xytext=(y0 + 6, floor - 10),
                fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlim(108, 142)
    ax.set_ylim(-48, -14)
    ax.set_title("P2  Rear-bracket screw (tap bracket the same), section at x = 24 mm, plate at 0°", fontsize=10.5)
    ax.set_xlabel("behind the hinge (mm)")
    # ------------------------------------------------------------- P3 leg screw at 0 deg (section at X = 25)
    ax = axs[1, 0]
    outline(ax, B, [25, 0, 0], X, Y, Z, COL["base"], "base shelf (counterbore 0.5 mm, d9.4)")
    outline(ax, plate, [25, 0, 0], X, Y, Z, COL["plate"], "plate floor (at 0°)")
    lh = res["leg_holes"]
    top = -37.25
    for yc in (68.0, 94.0):
        ztop = top + lh["m4_flat_head_proud"]
        cone = [(yc - 4.48, ztop), (yc + 4.48, ztop), (yc + 2.0, ztop - 2.48), (yc - 2.0, ztop - 2.48)]
        ax.add_patch(Polygon(cone, closed=True, facecolor=COL["bad"], alpha=0.6,
                             label="M4 flat head (ISO 10642), 1.74 mm proud" if yc == 68.0 else None))
        ax.add_patch(Rectangle((yc - 2.0, ztop - 25.0), 4.0, 25.0 - 2.48, facecolor=COL["screw"], alpha=0.35))
    ax.annotate("0.26 mm left under the plate", xy=(68, top + 1.9), xytext=(73, top + 6), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlim(58, 104)
    ax.set_ylim(-50, -26)
    ax.set_title("P3  Leg screws, section at x = 25 mm, plate at 0°: they need a 90° countersink", fontsize=10.5)
    ax.set_xlabel("behind the hinge (mm)")
    # ------------------------------------------------------------- P4 clevis pin room vs tilt
    ax = axs[1, 1]
    rows = res["clevis_pin"]
    t = [r["tilt"] for r in rows]
    cap = 40.0
    hs = [cap if r["head_side"][0] is None else min(cap, r["head_side"][0]) for r in rows]
    ns = [cap if r["nut_side"][0] is None else min(cap, r["nut_side"][0]) for r in rows]
    ax.plot(t, hs, "o-", color="#2c7fb8", label="room on the head side (screw comes out this way)")
    ax.plot(t, ns, "s--", color="#7b3294", label="room on the nut side")
    ax.axhline(20.0, color=COL["bad"], lw=1, ls=":", label="the M4 x 20 needs 20 mm, plus the key")
    ax.set_ylim(0, cap + 4)
    ax.set_xlabel("plate tilt (deg)")
    ax.set_ylabel(f"room along the pin's axis (mm; {cap:.0f} = clear)")
    a2 = ax.twinx()
    a2.plot(t, [r["rod_out"] for r in rows], color="0.55", lw=1)
    a2.set_ylabel("actuator rod out (mm)", color="0.45")
    ax.set_title("P4  Clevis pin: it only goes in at 10° or more (rod 22.5 mm out)", fontsize=10.5)
    ax.legend(loc="center right", fontsize=8.5)
    for a in (axs[0, 0], axs[0, 1], axs[1, 0]):
        a.set_aspect("equal")
        a.grid(alpha=0.25)
        a.set_ylabel("height (mm, 0 = hinge axis)")
        a.legend(loc="lower left", fontsize=8.5, framealpha=0.9)
    fig.suptitle("Tri-auger build check: Ethan's assembly on 29 Dec 2026, one module, parts as exported from Onshape", fontsize=12)
    fig.tight_layout()
    fig.savefig(HERE / "build_check.png", dpi=110)
    print("wrote build_check.png")


if __name__ == "__main__":
    main()
