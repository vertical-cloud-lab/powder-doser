"""Renders of the tri-star with its three P16-200 actuators and its pins, nuts and screws (issue #204, 30 Nov).

Ethan asked for renders (not Onshape) of the finished station with all the hardware: one without the
scale and the table top, which he put in his Onshape assembly only for reference, and one over a more
realistic model of the balance (the A&D HR-250AZ; same body as the HR-100A).

Where everything comes from:
  * Ethan's parts (base, mounting plates, rear brackets, #203 tap brackets, augers, caps, steppers,
    pinions, clevis blocks, leg heads, tubes, feet, table top): his Onshape assembly "Assemby-Claude
    edits", one STL export per unique part (cached in /tmp/render_cache), each placed by the assembly
    definition's occurrence transforms, so the plates sit at the tilt they have in Onshape;
  * the P16-200s: Actuonix's own STEP (actuator-assembly/p16_200_actuonix.step, made by
    p16_actuonix.py: housing and rod in the pin frame), placed for each module from that module's leg
    head and clevis block (the same construction as onshape_actuators.frames(), done for all three);
  * the U-brackets, the clevis and rear pins with their nuts, the M3 bracket screws and nuts:
    actuator_hardware.py, the same models onshape_actuators.py puts in Onshape;
  * the rest of the hardware, drawn here (positions in HARDWARE below; the hinge screws are estimated);
  * the balance: hr250az.py.

    python render_actuators.py                        # about 1 min after the first export (13 API calls)
    python render_actuators.py --definition FILE      # use a saved assembly definition instead of fetching one

Writes renders/actuators_station.png, renders/actuators_station_hr250az.png, renders/actuators_closeup.png
and actuator-assembly/render.json (the parts drawn, the API calls, the clearance to the balance).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import onshape_clevis as OC                      # noqa: E402  (REST helpers)

OUT = HERE / "renders"
AA = HERE / "actuator-assembly"
CACHE = Path("/tmp/render_cache")
STATE = json.loads((AA / "onshape.json").read_text())
DID, WID = STATE["document"]["did"], STATE["document"]["wid"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Ethan's Part Studios (elementId) -> (label, colour); the palette of the earlier #204 figures
ETHAN = {
    "8dfbb42f71a321a61372c441": ("base", (0.95, 0.47, 0.18)),
    "3168dc9d095792f6212b928e": ("mounting plate", (0.97, 0.77, 0.20)),
    "68af1a083e7d90e44c40f87c": ("rear Flexible Bracket", (0.50, 0.70, 0.90)),
    "59890746941ebde49fa31a66": ("tap bracket (#203)", (0.85, 0.20, 0.55)),
    "3c166b7f26f467535e63234e": ("auger", (0.50, 0.70, 0.90)),
    "34e4bc84d0ac2aa4e927b73b": ("20T pinion", (0.50, 0.70, 0.90)),
    "5ef6a37b85850c1d033f632a": ("clevis block", (0.95, 0.47, 0.18)),
    "32564b9b82482a7a84eb1ed6": ("leg head", (0.16, 0.62, 0.56)),
    "cd9d7a620fe2c97403cd28aa": ("leg tube", (0.78, 0.80, 0.83)),
    "1cd848a86f46d57945d1503f": ("leg foot", (0.16, 0.62, 0.56)),
    "8012a60576485956c063ac1f": ("table top", (0.90, 0.89, 0.86)),
    "9f790982ce437fc637087e0a": ("scale (Ethan's placeholder)", (0.8, 0.8, 0.8)),
}
PARTNAME = {"KFfT": ("auger cap", (0.50, 0.70, 0.90)), "KFnT": ("stepper", (0.24, 0.25, 0.27))}
REFERENCE_ONLY = ("table top", "scale (Ethan's placeholder)")
FRIENDLY = {"M4 x 25 countersunk": "tips of the M4 x 25 screws that hold the legs to the base",
            "leg head": "leg heads' arms", "M4 nut": "M4 nuts under the leg heads' arms"}
HOUSING, ROD, BRACKET = (0.22, 0.23, 0.25), (0.84, 0.85, 0.87), (0.62, 0.63, 0.65)
STEEL, BLACK, ZINC = (0.72, 0.73, 0.75), (0.16, 0.16, 0.17), (0.80, 0.80, 0.76)

# leg frame (leg_unit.json): origin on the beaker axis at the shelf's underside, x across, y out, z up
LU = json.loads((HERE / "leg_unit.json").read_text())
POCKET = (0.0, 258.5, -239.1)                    # floor of the bracket pocket in the tab
CLEVIS_PIN = (0.0, -2.0, -9.75)                  # clevis block frame (Ethan's block, read from Onshape)
CLOSED = 247.4                                   # P16-200 hole to hole, retracted (Actuonix's STEP)
SEED_CLEVIS = "MPo/PdTjl8922B2f2"                # module 1's clevis block: the only module with the new parts in Onshape

HARDWARE = """Positions of the hardware drawn here (mm):
  clevis block to plate: 2 x M3 x 10 socket head, clevis-block frame (+-11, 8), heads on the floor's top face
    (z = +6), ends flush with the pad's underside; M3 nuts pulled up into the hex pockets (z -3.8 to -1.4);
  leg head to base: 4 x M4 x 25 countersunk (ISO 10642), leg frame (+-25, 100) and (+-25, 126), heads 0.2 below
    the shelf top in the 90 deg countersink (24 Nov), M4 nuts pulled up into the arm's traps (z -14.8 to -11.6);
  height pin: M5 x 40 hex bolt along y through the sleeve at z = -130 (leg frame), head on the sleeve's inner
    face, a wing nut on the outer face;
  foot: M4 x 35 socket head along x through the foot's socket and the tube (foot frame y 301.8, z -324), head
    on the socket's -x face, M4 nyloc on the +x face;
  hinges (ESTIMATED: the drawings don't say how the M5 is held): per module 2 x M5 x 25 socket head, one through
    each tower into its knuckle, heads on the towers' outer faces, ending at the knuckles' inner ends.  No nut is
    drawn: the auger passes within about 1 mm of a nut there.
  hex nuts are turned to sit square in the printed traps (flats facing the trap's flats)."""


# --------------------------------------------------------------------------- #
# small geometry helpers (mm)
# --------------------------------------------------------------------------- #
def T_mm(occ_transform):
    T = np.array(occ_transform, float).reshape(4, 4)
    T[:3, 3] *= 1000.0
    return T


def frame(origin, x=None, z=(0.0, 0.0, 1.0)):
    z = np.asarray(z, float) / np.linalg.norm(z)
    if x is None:
        x = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0])
    x = np.asarray(x, float) - (np.asarray(x, float) @ z) * z
    x /= np.linalg.norm(x)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, origin
    return M


def pt(T, p):
    return (T @ np.array([p[0], p[1], p[2], 1.0]))[:3]


# --------------------------------------------------------------------------- #
# Ethan's parts from Onshape
# --------------------------------------------------------------------------- #
def definition(path):
    if path:
        return json.loads(Path(path).read_text())
    p = AA / "assembly_definition.json"
    if p.exists():
        return json.loads(p.read_text())
    return OC.call("GET", f"/assemblies/d/{DID}/w/{WID}/e/{STATE['document']['assembly_eid']}",
                   params={"includeMateFeatures": "false", "includeNonSolids": "false"})


def export_stl(inst, stats):
    did, eid, pid = inst["documentId"], inst["elementId"], inst["partId"]
    if did == DID:                                   # Ethan's own document: the workspace, as he has it now
        wvm, key = f"w/{WID}", f"{did}_w_{eid}_{pid}"
    else:                                            # linked documents: the version the assembly uses
        wvm, key = f"v/{inst['documentVersion']}", f"{did}_v_{inst['documentVersion']}_{eid}_{pid}"
    fn = CACHE / f"{key}.stl"
    if not fn.exists():
        from urllib.parse import quote
        n0 = OC.CALLS["n"]
        data = OC.call("GET", f"/parts/d/{did}/{wvm}/e/{eid}/partid/{quote(pid, safe='')}/stl", raw=True,
                       params={"mode": "binary", "units": "millimeter", "chordTolerance": "0.05",
                               "angleTolerance": "0.15"})
        fn.write_bytes(data)
        stats["exports"] += 1
        stats["http_requests"] += OC.CALLS["n"] - n0
    return fn


def ethan_parts(defn, stats):
    import trimesh
    CACHE.mkdir(exist_ok=True)
    mine = {STATE[k]["eid"] for k in ("actuator", "bracket", "hardware", "hardware_8_32") if k in STATE}
    ra = defn["rootAssembly"]
    occ = {o["path"][-1]: T_mm(o["transform"]) for o in ra["occurrences"]}
    meshes, out = {}, []
    for inst in ra["instances"]:
        if inst["elementId"] in mine or inst.get("suppressed"):
            continue
        label, col = ETHAN.get(inst["elementId"], (inst["name"], (0.6, 0.6, 0.6)))
        if inst["partId"] in PARTNAME and inst["elementId"] == "63238e12e60f9e265e93dfde":
            label, col = PARTNAME[inst["partId"]]
        fn = export_stl(inst, stats)
        if fn not in meshes:
            meshes[fn] = trimesh.load(str(fn))
        out.append(dict(name=label, inst=inst["id"], mesh=meshes[fn], M=occ[inst["id"]], color=col, opacity=1.0,
                        group="reference" if label in REFERENCE_ONLY else "station"))
    return out, occ


# --------------------------------------------------------------------------- #
# local models: actuator, bracket, hardware
# --------------------------------------------------------------------------- #
_TESS = {}


def tess(shape, tol=0.08, ang=0.25, key=None):
    """CadQuery shape -> trimesh (cached by key)."""
    import trimesh
    if key is not None and key in _TESS:
        return _TESS[key]
    s = shape.val() if hasattr(shape, "val") else shape
    v, t = s.tessellate(tol, ang)
    m = trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(t), process=False)
    if key is not None:
        _TESS[key] = m
    return m


def p16_meshes():
    """Housing and rod from the regrouped Actuonix STEP (pin frame)."""
    import cadquery as cq
    if "p16" not in _TESS:
        asm = cq.importers.importStep(str(AA / "p16_200_actuonix.step"))
        sol = sorted(asm.solids().vals(), key=lambda s: -s.Volume())       # housing first (22.6 cm3), rod (4.5)
        _TESS["p16"] = (tess(sol[0], 0.12, 0.3), tess(sol[1], 0.06, 0.25))
    return _TESS["p16"]


def _cyl(d, z0, z1):
    import cadquery as cq
    return cq.Workplane("XY").workplane(offset=z0).circle(d / 2).extrude(z1 - z0)


def _hex(af, z0, z1, hole):
    import cadquery as cq
    w = cq.Workplane("XY").workplane(offset=z0).polygon(6, af / math.cos(math.radians(30))).extrude(z1 - z0)
    return w.cut(_cyl(hole, z0 - 1, z1 + 1)).edges(">Z or <Z").chamfer(min(0.4, (z1 - z0) / 6))


def shcs(d, L, head_d, head_h, key_af):
    """Socket head screw: under-head plane at z = 0, head toward +z, shank toward -z."""
    import cadquery as cq
    head = _cyl(head_d, 0, head_h).edges(">Z").chamfer(0.3)
    sock = cq.Workplane("XY").workplane(offset=head_h * 0.4).polygon(6, key_af / math.cos(math.radians(30))).extrude(head_h)
    return head.cut(sock).union(_cyl(d, -L, 0).faces("<Z").chamfer(0.3))


def flat_head(d, L, dk):
    """ISO 10642 countersunk: top face at z = 0, length L overall, toward -z."""
    import cadquery as cq
    k = (dk - d) / 2
    cone = cq.Workplane("XZ").polyline([(0, 0), (dk / 2, 0), (d / 2, -k), (0, -k)]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    sock = cq.Workplane("XY").workplane(offset=-k * 0.7).polygon(6, 2.5 / math.cos(math.radians(30))).extrude(k)
    return cone.cut(sock).union(_cyl(d, -L, -k + 0.01).faces("<Z").chamfer(0.3))


def hex_bolt(d, L, af, k):
    """ISO 4017: under-head plane at z = 0, head toward +z."""
    return _hex(af, 0, k, 0.01).union(_cyl(d, -L, 0).faces("<Z").chamfer(0.3))


def nyloc(af, d, m_metal, m_total):
    """Bearing face at z = 0, toward +z."""
    metal = _hex(af, 0, m_metal, d * 0.85)
    ring = _cyl(af * 0.92, m_metal, m_total).cut(_cyl(d * 0.85, 0, m_total + 1)).edges(">Z").fillet(0.4)
    return metal.union(ring)


def wing_nut(d):
    """DIN 315 M5 (approx.): bearing face at z = 0, toward +z."""
    import cadquery as cq
    hub = _cyl(10.0, 0, 7.0).cut(_cyl(d * 0.85, -1, 8))
    wing = (cq.Workplane("XZ").polyline([(4.0, 0.5), (13.0, 4.0), (13.0, 12.0), (10.5, 12.0), (4.0, 6.5)]).close()
            .extrude(1.25, both=True))
    return hub.union(wing).union(wing.rotate((0, 0, 0), (0, 0, 1), 180))


def local_parts(occ, defn):
    """Every module's P16-200, bracket and hardware, and the extra hardware; dicts like ethan_parts'."""
    import actuator_hardware as AH
    ra = defn["rootAssembly"]
    eid_of = {i["id"]: i["elementId"] for i in ra["instances"]}
    clevis = [k for k, e in eid_of.items() if e == "5ef6a37b85850c1d033f632a"]
    legs = [k for k, e in eid_of.items() if e == "32564b9b82482a7a84eb1ed6"]
    feet = [k for k, e in eid_of.items() if e == "1cd848a86f46d57945d1503f"]
    hsg, rod = p16_meshes()
    ub = tess(AH.u_bracket(), 0.03, 0.2, "ub")
    hw = {name: (tess(w, 0.03, 0.2, name), col, frm) for name, w, col, frm in AH.parts()}
    m3 = tess(shcs(3.0, 10.0, 5.5, 3.0, 2.5), 0.03, 0.2, "m3x10")
    m3n = tess(_hex(5.5, 0, 2.4, 2.55), 0.03, 0.2, "m3n")
    m4f = tess(flat_head(4.0, 25.0, 8.96), 0.03, 0.2, "m4x25f")
    m4n = tess(_hex(7.0, 0, 3.2, 3.4), 0.03, 0.2, "m4n")
    m5b = tess(hex_bolt(5.0, 40.0, 8.0, 3.5), 0.03, 0.2, "m5x40")
    wn = tess(wing_nut(5.0), 0.03, 0.2, "wing")
    m4s = tess(shcs(4.0, 35.0, 7.0, 4.0, 3.0), 0.03, 0.2, "m4x35")
    m4ny = tess(nyloc(7.0, 4.0, 3.2, 5.0), 0.03, 0.2, "m4ny")
    m5s = tess(shcs(5.0, 25.0, 8.5, 5.0, 4.0), 0.03, 0.2, "m5x25")
    out, mods = [], []

    def add(name, mesh, M, col, group="station", module=None):
        out.append(dict(name=name, mesh=mesh, M=M, color=col, opacity=1.0, group=group, module=module))

    # module 1's P16, bracket and hardware where Onshape's solver put them; the hardware sits SPACING apart
    # along X in its Part Studio, so each mesh is shifted by its offset first
    inst = STATE["assembly"]["instances"]
    order = [name for name, _w, _c, _f in AH.parts()]
    seed = []
    for key, iid in inst.items():
        if iid not in occ:
            continue
        if key == "housing":
            seed.append(("P16-200 housing", hsg, occ[iid], HOUSING))
        elif key == "rod":
            seed.append(("P16-200 rod", rod, occ[iid], ROD))
        elif key == "bracket":
            seed.append(("P16 U-bracket", ub, occ[iid], BRACKET))
        else:
            Tk = np.eye(4)
            Tk[0, 3] = order.index(key) * AH.SPACING
            seed.append((key, hw[key][0], occ[iid] @ Tk, hw[key][1]))
    seed_clevis = pt(occ[SEED_CLEVIS], CLEVIS_PIN)
    for c in sorted(clevis, key=lambda c: c != SEED_CLEVIS):
        Tc = occ[c]
        cp = pt(Tc, CLEVIS_PIN)
        # the leg head whose +y (outward) points at this module
        l = max(legs, key=lambda k: float(occ[k][:2, 1] @ (cp[:2] / np.linalg.norm(cp[:2]))))
        Tl = occ[l]
        xl = Tl[:3, 0]
        rear = pt(Tl, (POCKET[0], POCKET[1], POCKET[2] + AH.UB["pin_above_base"]))
        L = float(np.linalg.norm(cp - rear))
        ang = math.degrees(math.atan2(cp[1], cp[0]) - math.atan2(seed_clevis[1], seed_clevis[0]))
        ang = (ang + 180.0) % 360.0 - 180.0
        Rz = np.eye(4)
        Rz[:2, :2] = [[math.cos(math.radians(ang)), -math.sin(math.radians(ang))],
                      [math.sin(math.radians(ang)), math.cos(math.radians(ang))]]
        k = len(mods)
        for name, mesh, M, col in seed:
            add(name, mesh, Rz @ M, col, module=k)
        Hk = Rz @ occ[inst["housing"]]
        Rk = Rz @ occ[inst["rod"]]
        mods.append(dict(clevis=c, leg=l, from_onshape=(c == SEED_CLEVIS), turned_deg=round(ang, 3),
                         rear_pin=rear.round(3).tolist(), clevis_pin=cp.round(3).tolist(),
                         hole_to_hole=round(L, 3), rod_out=round(float((Rk[:3, 3] - Hk[:3, 3]) @ Hk[:3, 2]), 3),
                         housing_pin_error=round(float(np.linalg.norm(Hk[:3, 3] - rear)), 4),
                         rod_pin_error=round(float(np.linalg.norm(pt(Rk, (0, 0, CLOSED)) - cp)), 4)))
        # clevis block to the plate: 2 x M3 x 10, nuts in the pockets
        for sx in (-11.0, 11.0):
            add("M3 x 10 socket head (clevis block)", m3, Tc @ frame((sx, 8.0, 6.0)), BLACK, module=k)
            add("M3 nut (clevis block)", m3n, Tc @ frame((sx, 8.0, -3.8), (0, 1, 0)), STEEL, module=k)
        # hinges (estimated): an M5 x 25 through each tower into its knuckle, ending at the knuckle's inner end;
        # no nut: the auger passes within 1 mm of where one would sit
        u = cp[:2] / np.linalg.norm(cp[:2])
        p0 = np.array([32.0 * u[0], 32.0 * u[1], 37.25])
        for sgn in (-1.0, 1.0):
            ax = sgn * xl                                     # pointing outward, along the hinge
            add("M5 x 25 socket head (hinge)", m5s, frame(p0 + 41.2 * ax, None, ax), BLACK, module=k)
    for l in legs:
        Tl = occ[l]
        for x, y in LU["head"]["holes"]:
            add("M4 x 25 countersunk (leg to base)", m4f, Tl @ frame((x, y, 5.8)), BLACK)
            add("M4 nut (leg to base)", m4n, Tl @ frame((x, y, -14.8), (0, 1, 0)), STEEL)
        y_in, y_out, zp = LU["head"]["sleeve"]["inner_face"], LU["head"]["sleeve"]["outer_face"], LU["head"]["m5_pin"]["z"]
        add("M5 x 40 hex bolt (height pin)", m5b, Tl @ frame((0.0, y_in, zp), (1, 0, 0), (0, -1, 0)), ZINC)
        add("M5 wing nut (height pin)", wn, Tl @ frame((0.0, y_out, zp), (0, 0, 1), (0, 1, 0)), ZINC)
    for f in feet:
        Tf = occ[f]
        add("M4 x 35 socket head (foot)", m4s, Tf @ frame((-14.0, 301.8, -324.0), (0, 1, 0), (-1, 0, 0)), BLACK)
        add("M4 nyloc (foot)", m4ny, Tf @ frame((14.0, 301.8, -324.0), (0, 1, 0), (1, 0, 0)), ZINC)
    return out, mods


def balance_parts(bench_z):
    import hr250az as HZ
    M = np.eye(4)
    M[2, 3] = bench_z
    return [dict(name=p["name"], mesh=tess(p["shape"], 0.15, 0.25, "hr:" + p["name"]), M=M, color=p["color"],
                 opacity=p["opacity"], group="balance") for p in HZ.hr250az_parts()]


# --------------------------------------------------------------------------- #
# checks
# --------------------------------------------------------------------------- #
def world_mesh(p):
    m = p["mesh"].copy()
    m.apply_transform(p["M"])
    return m


def min_distance(A, B, n=400000):
    """Closest approach between two sets of meshes, from dense surface samples (about 0.3 mm)."""
    import trimesh
    from scipy.spatial import cKDTree
    ma = trimesh.util.concatenate([world_mesh(p) for p in A])
    mb = trimesh.util.concatenate([world_mesh(p) for p in B])
    pa = np.vstack([ma.sample(n), ma.vertices])
    pb = np.vstack([mb.sample(n), mb.vertices])
    d, i = cKDTree(pb).query(pa)
    j = int(np.argmin(d))
    return float(d[j]), pa[j], pb[i[j]]


def which(parts, point):
    best, name = 1e9, ""
    for p in parts:
        m = world_mesh(p)
        b = m.bounds
        if np.all(point >= b[0] - 2) and np.all(point <= b[1] + 2):
            d = float(np.min(np.linalg.norm(m.vertices - point, axis=1)))
            if d < best:
                best, name = d, p["name"]
    return name


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
def _polydata(mesh):
    import vtk
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    pts = vtk.vtkPoints()
    pts.SetData(numpy_to_vtk(np.ascontiguousarray(mesh.vertices, dtype=float), deep=True))
    cells = vtk.vtkCellArray()
    f = np.hstack([np.full((len(mesh.faces), 1), 3), mesh.faces]).astype(np.int64).ravel()
    cells.SetCells(len(mesh.faces), numpy_to_vtkIdTypeArray(f, deep=True))
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    nrm = vtk.vtkPolyDataNormals()
    nrm.SetInputData(pd)
    nrm.SetFeatureAngle(35.0)
    nrm.SplittingOn()
    nrm.Update()
    return nrm.GetOutput()


_PD = {}


def render(parts, out, focal, az=0.0, el=0.0, dist=1000.0, size=(1600, 1200), view_angle=30.0, cam_dir=None):
    import vtk
    ren = vtk.vtkRenderer()
    ren.SetBackground(1.0, 1.0, 1.0)
    ren.SetUseDepthPeeling(1)
    ren.SetMaximumNumberOfPeels(100)
    ren.SetOcclusionRatio(0.0)
    for p in parts:
        key = id(p["mesh"])
        if key not in _PD:
            _PD[key] = _polydata(p["mesh"])
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputData(_PD[key])
        a = vtk.vtkActor()
        a.SetMapper(mp)
        pr = a.GetProperty()
        pr.SetColor(*p["color"])
        pr.SetOpacity(p["opacity"])
        metal = p["color"] in (ROD, STEEL, ZINC, BRACKET, BLACK)
        pr.SetAmbient(0.28)
        pr.SetDiffuse(0.78)
        pr.SetSpecular(0.45 if metal or p["opacity"] < 1 else 0.18)
        pr.SetSpecularPower(35 if metal or p["opacity"] < 1 else 15)
        t = vtk.vtkTransform()
        t.SetMatrix([float(v) for v in p["M"].reshape(-1)])
        a.SetUserTransform(t)
        ren.AddActor(a)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*focal)
    if cam_dir is None:
        a_, e_ = math.radians(az), math.radians(el)
        cam_dir = (math.cos(e_) * math.cos(a_), math.cos(e_) * math.sin(a_), math.sin(e_))
    cam_dir = np.asarray(cam_dir, float) / np.linalg.norm(cam_dir)
    cam.SetPosition(*(np.asarray(focal, float) + dist * cam_dir))
    cam.SetViewUp(0, 0, 1)
    cam.SetViewAngle(view_angle)
    ren.ResetCameraClippingRange()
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
    win.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.ReadFrontBufferOff()
    w2i.Update()
    w = vtk.vtkPNGWriter()
    w.SetFileName(str(out))
    w.SetInputConnection(w2i.GetOutputPort())
    w.Write()
    return out


def titled(img_paths, out, title, lines, labels=None):
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(p).convert("RGB") for p in img_paths]
    w = sum(i.width for i in ims) + 16 * (len(ims) - 1)
    h = max(i.height for i in ims)
    lines = wrap(lines, sum(Image.open(p).width for p in img_paths) + 16 * (len(img_paths) - 1) - 48)
    band = 70 + 34 * len(lines)
    S = Image.new("RGB", (w, h + band), "white")
    x = 0
    d = ImageDraw.Draw(S)
    for k, im in enumerate(ims):
        S.paste(im, (x, band))
        if labels:
            f = ImageFont.truetype(FONT_B, 30)
            d.rectangle((x + 14, band + 8, x + 34 + f.getlength(labels[k]), band + 52), fill=(255, 255, 255))
            d.text((x + 24, band + 14), labels[k], font=f, fill=(40, 40, 40))
        x += im.width + 16
    d.text((24, 18), title, font=ImageFont.truetype(FONT_B, 38), fill=(25, 25, 25))
    y = 70
    for ln in lines:
        d.text((24, y), ln, font=ImageFont.truetype(FONT, 26), fill=(60, 60, 60))
        y += 34
    S.save(out)
    for p in img_paths:
        Path(p).unlink()
    return out


def wrap(lines, width_px, size=26):
    """Break lines so each fits in width_px at the caption font."""
    from PIL import ImageFont
    f = ImageFont.truetype(FONT, size)
    out = []
    for ln in lines:
        cur = ""
        for w in ln.split(" "):
            t = (cur + " " + w).strip()
            if f.getlength(t) > width_px and cur:
                out.append(cur)
                cur = w
            else:
                cur = t
        out.append(cur)
    return out




def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--definition", help="a saved assembly definition (JSON); default: fetch it (1 API call)")
    a = ap.parse_args()
    t0 = time.time()
    stats = {"exports": 0, "http_requests": 0}
    defn = definition(a.definition)
    E, occ = ethan_parts(defn, stats)
    L, mods = local_parts(occ, defn)
    table = next(p for p in E if p["name"] == "table top")
    bench_z = float(world_mesh(table).bounds[1][2])
    B = balance_parts(bench_z)
    station = [p for p in E if p["group"] == "station"] + L
    print(f"parts: {len(E)} from Onshape, {len(L)} local, {len(B)} balance | bench at z = {bench_z:.2f}", flush=True)
    d, pa, pb = min_distance(B, station)
    clear = dict(mm=round(d, 1), balance_part=which(B, pa), station_part=which(station, pb).split(" (")[0],
                 at=pa.round(1).tolist())
    print("balance to station:", clear, flush=True)
    # tilt of the plates, from the first plate's floor normal
    plate = next(p for p in E if p["name"] == "mounting plate")
    tilt = math.degrees(math.acos(max(-1.0, min(1.0, float(plate["M"][2, 2])))))
    OUT.mkdir(exist_ok=True)
    zt = float(np.max([world_mesh(p).bounds[1][2] for p in E if p["name"] in ("stepper", "auger")]))
    focal = (0.0, 0.0, (bench_z + zt) / 2)
    n_hw = sum(1 for p in L if p["name"] not in ("P16-200 housing", "P16-200 rod", "P16 U-bracket"))
    m1 = next(m for m in mods if m["from_onshape"])
    legend = ("orange: base, clevis blocks; yellow: plates; teal: leg heads, feet; grey: tubes; magenta: #203 tap brackets; "
              "dark: P16-200s")
    seeds = ("module 1's set is the Onshape instances, where the solver put them; modules 2 and 3 show the same set "
             "turned 120°, as the circular pattern will place it")
    view = dict(focal=focal, az=-102.0, el=17.0, dist=1500.0, view_angle=30.0)
    # 1. the station alone
    t1 = OUT / "_ra1.png"
    render(station, t1, **view)
    titled([t1], OUT / "actuators_station.png",
           "The tri-star with its three P16-200s and every pin, nut and screw",
           [f"Ethan's Onshape assembly as it is now (plates at {tilt:.0f}°, rods {m1['rod_out']:.0f} mm out), with "
            f"Actuonix's P16-200, its U-bracket and {n_hw} pieces of hardware", seeds, legend])
    # 2. over the HR-250AZ
    t2 = OUT / "_ra2.png"
    render(station + [dict(table, group="bench")] + B, t2, **view)
    titled([t2], OUT / "actuators_station_hr250az.png",
           "The same station over the A&D HR-250AZ",
           [f"pan on the beaker axis, display facing the front gap; the shelf's underside is {-6 - bench_z:.0f} mm up, "
            f"as Ethan's legs are set", f"closest approach: {clear['mm']:.0f} mm, from the balance's {clear['balance_part']} "
            f"to the {FRIENDLY.get(clear['station_part'], clear['station_part'])}", seeds])
    # 3. close-ups of module 1 (the Onshape instances): rod end in the clevis block, rear lug in the bracket
    cp, rp = np.array(m1["clevis_pin"]), np.array(m1["rear_pin"])
    Tl = occ[m1["leg"]]
    xl, yo, up = Tl[:3, 0], Tl[:3, 1], np.array([0.0, 0.0, 1.0])
    th1 = math.atan2(cp[1], cp[0])

    def near(p):
        c = world_mesh(p).bounds.mean(axis=0)
        r = math.hypot(c[0], c[1])
        dth = abs((math.atan2(c[1], c[0]) - th1 + math.pi) % (2 * math.pi) - math.pi)
        return p.get("module") in (None, 0) and (r < 60.0 or dth < math.radians(50.0))

    mod1 = [p for p in station if near(p)]
    t3a, t3b = OUT / "_ra3a.png", OUT / "_ra3b.png"
    render(mod1, t3a, focal=tuple(cp), dist=175.0, size=(900, 900), view_angle=30.0,
           cam_dir=0.85 * xl - 0.30 * yo - 0.30 * up)
    render(mod1, t3b, focal=tuple(rp + 2.0 * up), dist=130.0, size=(900, 900), view_angle=30.0,
           cam_dir=0.90 * xl - 0.35 * yo + 0.22 * up)
    titled([t3a, t3b], OUT / "actuators_closeup.png", "Module 1's P16-200: how it is pinned at each end",
           ["left: the rod end between the clevis block's lugs on an M4 x 20 socket head screw and M4 nyloc; "
            "the block is held to the plate's floor by 2 x M3 x 10 and nuts",
            "right: the rear lug in the P16's U-bracket on the #8-32 x 5/8 in screw and lock nut that ship with it; "
            "the bracket sits in the tab's pocket, held by an M3 x 12 button head and a nut in the trap below"],
           labels=["rod end", "rear pin"])
    res = dict(
        what="Renders of the tri-star with its P16-200s and hardware; see render_actuators.py",
        plates_tilt_deg=round(tilt, 2), bench_z_mm=round(bench_z, 2), modules=mods,
        balance_clearance=clear, parts_from_onshape=len(E), local_parts=len(L), hardware_pieces=n_hw,
        api=dict(stl_exports=stats["exports"], http_requests_incl_redirects=stats["http_requests"],
                 note="0 when the STL cache in /tmp/render_cache is warm"),
        hardware_positions=HARDWARE.splitlines(), seconds=round(time.time() - t0, 1))
    (AA / "render.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "hardware_positions"}, indent=1))


if __name__ == "__main__":
    main()
