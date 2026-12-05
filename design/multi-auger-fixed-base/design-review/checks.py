"""Re-measure three of the 30 Nov check items on Ethan's parts as exported on 4 Dec (issue #228).

The 30 Nov comment on #204 listed them as still open:
  1. the base's leg-screw holes: a 0.2 mm deep Ø9.4 counterbore, not a 90 deg countersink for the M4 flat heads;
  2. the U-bracket pocket in the leg head's tab: 15.1 mm along the pin (12.1 would leave 0.3 mm of play);
  3. the clevis block's pad: 24 mm long (26 would leave 2.65 mm at the nut pockets).
This reads the STL exports that review_media.py caches in /tmp/render_cache (run it first) and writes checks.json.

    python checks.py
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFN = json.loads((HERE / "assembly_definition_2026-12-04.json").read_text())
LU = json.loads((ROOT / "leg_unit.json").read_text())
POCKET = (0.0, 258.5, -239.1)          # render_actuators.POCKET: the pocket's floor, leg frame


def mesh(eid):
    f = glob.glob(f"/tmp/render_cache/*_{eid}_*.stl")
    if not f:
        sys.exit("no STL in /tmp/render_cache: run review_media.py first")
    return trimesh.load(f[0])


def section_points(m, z):
    sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    return None if sec is None else np.vstack(list(sec.discrete))[:, :2]


def main():
    ra = DEFN["rootAssembly"]
    occ = {o["path"][-1]: np.array(o["transform"], float).reshape(4, 4) for o in ra["occurrences"]}
    for T in occ.values():
        T[:3, 3] *= 1000.0
    inst = {i["id"]: i for i in ra["instances"]}
    res = {}
    # 1. leg-screw holes, in the first leg's frame (z = 0 at the shelf's underside)
    base = mesh("8dfbb42f71a321a61372c441")
    bid = next(k for k, i in inst.items() if i["elementId"] == "8dfbb42f71a321a61372c441")
    lid = next(k for k, i in inst.items() if i["elementId"] == "32564b9b82482a7a84eb1ed6")
    B = base.copy()
    B.apply_transform(np.linalg.inv(occ[lid]) @ occ[bid])
    holes = []
    for x, y in LU["head"]["holes"]:
        prof = []
        for z in (5.95, 5.8, 5.7, 5.6, 5.3, 5.0, 4.0, 3.0, 2.0, 1.0):
            p = section_points(B, z)
            r = np.hypot(p[:, 0] - x, p[:, 1] - y)
            prof.append([z, round(float(r[r < 8].min()), 2)])
        holes.append(dict(hole=[x, y], radius_by_z=prof))
    top = round(float(B.bounds[0, 2]), 2)
    res["leg_holes"] = dict(holes=holes, shelf_underside_z=top,
                            reading="radius 4.7 (Ø9.4) only in the top 0.2-0.3 mm, then Ø4.5 straight down: "
                                    "a shallow counterbore, not a 90 deg countersink")
    # 2. U-bracket pocket width along the pin (x), 0.6 mm above its floor
    L = mesh("32564b9b82482a7a84eb1ed6")
    p = section_points(L, POCKET[2] + 0.6) - np.array(POCKET[:2])
    a = p[np.abs(p[:, 1]) < 1.5]
    res["ubracket_pocket"] = dict(width_along_pin=round(float(a[a[:, 0] > 0][:, 0].min() - a[a[:, 0] < 0][:, 0].max()), 2),
                                  bracket_outside=11.5)
    # 3. clevis block size, in its part frame
    C = mesh("5ef6a37b85850c1d033f632a")
    res["clevis_block"] = dict(extents=[round(float(v), 2) for v in C.extents], volume_cm3=round(float(C.volume) / 1000, 2))
    (HERE / "checks.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "leg_holes"}, indent=1))
    print("leg hole 1:", holes[0]["radius_by_z"])


if __name__ == "__main__":
    main()
