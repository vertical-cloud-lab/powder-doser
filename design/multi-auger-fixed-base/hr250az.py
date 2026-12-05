"""A more realistic model of the A&D HR-250AZ analytical balance, for renders only (issue #204, 30 Nov).

The HR-250AZ has the same body as the lab's HR-100A (A&D gives one set of external dimensions for the
whole HR-A/HR-AZ series), so every main dimension here is the one scale_room.py traced from A&D's
drawing (HR-A/HR-AZ manual, sections 21-22, page 74, drawn at 1:5):

  * overall 198 wide x 294 deep x 315 tall (290 to the breeze break's rim, 303 to the lid's top);
  * base block 72 tall, with the sloped display panel in front: the pan centre is 167 behind its front edge;
  * pan dia 90, its top 86.5 up;
  * round breeze break: dia 186 across the door frames, dia 156 inside;
  * a full-height rear column, 124-127 behind the pan centre;
  * the lid: front handle, knurled knob and rear latch, up to 315;
  * levelling feet: dia 34 at the front, dia 12 at the back.

What this file adds to scale_room.py's primitives, for looks only: rounded edges, the LCD window and keys
on the sloped panel, the breeze break as a frame (rings top and bottom, posts) with glass panels (a fixed
front pane and two curved sliding side doors with handles), a glass lid in its frame, the pan on its
stem with a breeze ring, and the floor of the weighing chamber.  Those details are not on A&D's drawing:
their sizes are assumed (listed in ASSUMED below).  Nothing here changes a clearance result.

Frame (mm): origin on the bench directly under the pan centre, z up, +y toward the rear column, the
display toward -y, so +x is the user's right when facing the display.  scale_room.py's balance frame
(+X to the rear column, +Y to the user's left) maps to this one by x = -Y, y = X.

    python hr250az.py        # renders renders/hr250az_model.png (a front-left 3/4 view of the balance alone)

    from hr250az import hr250az_parts
    for p in hr250az_parts():  # dicts: name, shape (cq.Shape), color (r, g, b in 0-1), opacity
        ...
"""
from __future__ import annotations

import math
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
OUT = HERE / "renders"

# --------------------------------------------------------------------------- #
# dimensions (mm), this file's frame
# --------------------------------------------------------------------------- #
# From scale_room.py's HR dict (A&D's drawing)
HR = dict(
    W=198.0, D=294.0, H=315.0,
    front_tip=-167.0,                 # display panel's front edge
    rear=127.0,                       # rear column's back face (front_tip + 294)
    pan_z=86.5, pan_d=90.0,
    inside_d=156.0,                   # breeze break inside
    bb_r=93.0,                        # breeze break outside radius (186 across the door frames)
    base_top=72.0, rim_top=290.0, lid_top=303.0,
    base_front=-88.0, base_back=93.0, # the base block behind the sloped panel (scale_room: x -88..93)
    base_bot=6.0,                     # underside of the base (the feet stand 0-8)
)
# sloped display panel, side profile (y, z): scale_room.WEDGE with x -> y
WEDGE = [(-167.0, 6.0), (-88.0, 6.0), (-88.0, 64.0), (-167.0, 33.0)]
# rear column, plan (x, y): scale_room.SPINE mapped by x = -Y, y = X
SPINE = [(86.0, 78.0), (84.0, 93.0), (38.0, 124.0), (-38.0, 124.0), (-84.0, 93.0), (-86.0, 78.0)]
# feet (x, y, r): scale_room's (X, |Y|, r) = (-105.5, 81, 17) and (87, 81, 6)
FEET = [(sx * 81.0, -105.5, 17.0) for sx in (-1, 1)] + [(sx * 81.0, 87.0, 6.0) for sx in (-1, 1)]
# lid fittings, from scale_room.hr_prims (mapped): (x0, x1, y0, y1, z0, z1)
LID_HANDLE = (-15.0, 15.0, -113.0, -88.0, 290.0, 315.0)
LID_LATCH = (56.0, 77.0, 85.0, 105.0, 290.0, 315.0)
LID_LIP = (-40.0, 40.0, 90.0, 130.0, 283.0, 303.0)
LID_KNOB = (-68.0, 60.0, 9.0, 290.0, 314.0)          # x, y, r, z0, z1

# Assumed: details A&D's drawing does not give (looks only)
ASSUMED = dict(
    corner_fillet=8.0, top_edge_fillet=2.0, panel_front_fillet=10.0,
    lcd=(100.0, 24.0, 0.6), lcd_at_slope=0.62,        # width, height, proud of the panel; where along the slope
    keys=(15.0, 8.0, 1.6), keys_at_slope=0.22, key_pitch=21.0, n_keys=6,
    ring_h=10.0, ring_in=77.0,                         # breeze break's bottom and top frame rings
    glass_r=(89.0, 91.0), glass_t=2.0,                 # the curved panes (doors and the fixed front pane)
    front_pane_deg=(244.0, 296.0),                     # the fixed front pane, either side of the display (-y = 270)
    left_door_deg=(118.0, 244.0), right_door_deg=(296.0, 422.0),
    post_w=7.0, door_handle=(4.0, 8.0, 70.0),
    lid_glass_r=80.0, floor=(78.0, 1.5),
    pan_t=2.0, stem_r=6.0, breeze_ring=(50.0, 52.0, 74.0, 90.0),
)

COL = dict(
    body=(0.91, 0.92, 0.93),          # the base, panel and rear column: light grey-white
    frame=(0.80, 0.81, 0.83),         # breeze break rings, posts, lid frame
    lcd=(0.10, 0.13, 0.17), key=(0.74, 0.76, 0.79), key_dark=(0.32, 0.34, 0.37),
    glass=(0.78, 0.88, 0.95), steel=(0.76, 0.77, 0.79), floor=(0.62, 0.63, 0.65), feet=(0.22, 0.23, 0.24),
    handle=(0.55, 0.57, 0.60),
)
GLASS_OPACITY = 0.25


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(x, y, z0))


def _ring(r0, r1, z0, z1):
    return _cyl(r1, z0, z1).cut(_cyl(r0, z0 - 1, z1 + 1))


def _sector(r0, r1, a0, a1, z0, z1):
    """Annular sector between radii r0 < r1 and angles a0 < a1 (deg, from +x toward +y), z0..z1."""
    a0r, a1r, amr = math.radians(a0), math.radians(a1), math.radians((a0 + a1) / 2)
    p = lambda r, a: (r * math.cos(a), r * math.sin(a))      # noqa: E731
    w = (cq.Workplane("XY", origin=(0, 0, z0)).moveTo(*p(r1, a0r)).threePointArc(p(r1, amr), p(r1, a1r))
         .lineTo(*p(r0, a1r)).threePointArc(p(r0, amr), p(r0, a0r)).close().extrude(z1 - z0))
    return w.val()


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _radial_box(a_deg, r0, r1, w, z0, z1):
    """A box from radius r0 to r1 along bearing a_deg, w wide, z0..z1 (frame posts, door handles)."""
    b = _box(r0, r1, -w / 2, w / 2, z0, z1)
    return b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a_deg)


def _fillet(wp, sel, r):
    try:
        return wp.edges(sel).fillet(r)
    except Exception:                  # keep the sharp edge if OCC can't round it
        return wp


def _slope_plane():
    """Plane on the sloped display panel: origin at its front edge (x = 0), xDir = +x, yDir up the slope."""
    (y0, z0), (y1, z1) = WEDGE[3], WEDGE[2]
    L = math.hypot(y1 - y0, z1 - z0)
    n = cq.Vector(0.0, -(z1 - z0) / L, (y1 - y0) / L)
    return cq.Plane(origin=(0.0, y0, z0), xDir=(1.0, 0.0, 0.0), normal=n), L


# --------------------------------------------------------------------------- #
# parts
# --------------------------------------------------------------------------- #
def _base():
    a = ASSUMED
    blk = cq.Workplane("XY").add(_box(-HR["W"] / 2, HR["W"] / 2, HR["base_front"], HR["base_back"],
                                      HR["base_bot"], HR["base_top"]))
    blk = _fillet(blk, "|Z", a["corner_fillet"])
    blk = _fillet(blk, ">Z", a["top_edge_fillet"])
    pts = [(y, z) for y, z in WEDGE]
    pts[1] = (pts[1][0] + 2.0, pts[1][1])          # overlap the block by 2 mm so the two read as one body
    pts[2] = (pts[2][0] + 2.0, pts[2][1])
    wedge = (cq.Workplane("YZ", origin=(-HR["W"] / 2, 0, 0)).polyline(pts).close().extrude(HR["W"]))
    wedge = _fillet(wedge, "|Z and <Y", a["panel_front_fillet"])
    return blk.val(), wedge.val()


def _panel_details():
    a = ASSUMED
    pl, L = _slope_plane()
    lw, lh, lt = a["lcd"]
    lcd = cq.Workplane(pl).center(0.0, a["lcd_at_slope"] * L).rect(lw, lh).extrude(lt).val()
    bezel = cq.Workplane(pl).center(0.0, a["lcd_at_slope"] * L).rect(lw + 8.0, lh + 8.0).extrude(0.3).val()
    kw, kh, kt = a["keys"]
    keys, dark = [], None
    n = a["n_keys"]
    for i in range(n):
        u = (i - (n - 1) / 2) * a["key_pitch"]
        k = cq.Workplane(pl).center(u, a["keys_at_slope"] * L).rect(kw, kh).extrude(kt)
        k = _fillet(k, "|Z", 1.5).val()
        if i == 0:
            dark = k                                 # ON:OFF, at the left
        else:
            keys.append(k)
    return lcd, bezel, cq.Compound.makeCompound(keys), dark


def _breeze_break():
    a = ASSUMED
    R, top = HR["bb_r"], HR["rim_top"]
    z0, z1 = HR["base_top"], HR["base_top"] + a["ring_h"]
    bottom = _ring(a["ring_in"], R, z0, z1)
    topring = _ring(a["ring_in"], R, top - a["ring_h"], top)
    g0, g1 = a["glass_r"]
    gz0, gz1 = z1, top - a["ring_h"]
    front = _sector(g0, g1, *a["front_pane_deg"], gz0, gz1)
    ldoor = _sector(g0, g1, *a["left_door_deg"], gz0, gz1)
    rdoor = _sector(g0, g1, *a["right_door_deg"], gz0, gz1)
    posts = [_radial_box(ang, g0 - 1.0, R, a["post_w"], gz0, gz1) for ang in a["front_pane_deg"]]
    hw, hd, hh = a["door_handle"]
    zc = 0.5 * (gz0 + gz1)
    handles = [_radial_box(a["front_pane_deg"][0] - 6.0, g1, g1 + hd, hw, zc - hh / 2, zc + hh / 2),
               _radial_box(a["front_pane_deg"][1] + 6.0, g1, g1 + hd, hw, zc - hh / 2, zc + hh / 2)]
    # the glass stops at the rear column's front face (y = 78): cut it there
    cut = _box(-200, 200, SPINE[0][1], 300, 0, 400)
    ldoor, rdoor = ldoor.cut(cut), rdoor.cut(cut)
    return dict(bottom=bottom, top=topring, front=front, ldoor=ldoor, rdoor=rdoor,
                posts=cq.Compound.makeCompound(posts), handles=cq.Compound.makeCompound(handles))


def _rear_column():
    col = cq.Workplane("XY", origin=(0, 0, 60.0)).polyline(SPINE).close().extrude(HR["lid_top"] - 60.0)
    col = _fillet(col, "|Z", 5.0)
    col = _fillet(col, ">Z", 2.0)
    return col.val()


def _lid():
    a = ASSUMED
    R = HR["bb_r"]
    frame = _ring(a["lid_glass_r"], R, HR["rim_top"], HR["lid_top"]).cut(_box(-200, 200, SPINE[0][1] + 2.0, 300, 0, 400))
    glass = _cyl(a["lid_glass_r"] + 0.5, HR["rim_top"] + 5.0, HR["rim_top"] + 8.0).cut(_box(-200, 200, SPINE[0][1], 300, 0, 400))
    x0, x1, y0, y1, z0, z1 = LID_HANDLE
    handle = cq.Workplane("XY").add(_box(x0, x1, y0, y1, z0, z1))
    handle = _fillet(handle, "|Y", 4.0).val()
    x0, x1, y0, y1, z0, z1 = LID_LATCH
    latch = _fillet(cq.Workplane("XY").add(_box(x0, x1, y0, y1, z0, z1)), "|Z", 3.0).val()
    x0, x1, y0, y1, z0, z1 = LID_LIP
    lip = _fillet(cq.Workplane("XY").add(_box(x0, x1, y0, y1, z0, z1)), "|Z", 4.0).val()
    kx, ky, kr, kz0, kz1 = LID_KNOB
    knob = _cyl(kr, kz0, kz1, kx, ky)
    return dict(frame=frame, glass=glass, fittings=cq.Compound.makeCompound([handle, latch, lip, knob]))


def _pan():
    a = ASSUMED
    pz = HR["pan_z"]
    pan = _cyl(HR["pan_d"] / 2, pz - a["pan_t"], pz).fuse(_cyl(a["stem_r"], HR["base_top"], pz - a["pan_t"]))
    r0, r1, z0, z1 = a["breeze_ring"]
    ring = _ring(r0, r1, z0, z1)
    fr, ft = a["floor"]
    floor = _cyl(fr, HR["base_top"], HR["base_top"] + ft)
    return pan, ring, floor


def _feet():
    return cq.Compound.makeCompound([_cyl(r, 0.0, 8.0, x, y) for x, y, r in FEET])


def hr250az_parts() -> list[dict]:
    """The HR-250AZ, part by part: [{name, shape, color, opacity}], in this file's frame (see the docstring)."""
    base, wedge = _base()
    lcd, bezel, keys, onoff = _panel_details()
    bb = _breeze_break()
    lid = _lid()
    pan, ring, floor = _pan()
    G = GLASS_OPACITY
    rows = [
        ("base", base, COL["body"], 1.0),
        ("display panel", wedge, COL["body"], 1.0),
        ("panel bezel", bezel, COL["key_dark"], 1.0),
        ("LCD window", lcd, COL["lcd"], 1.0),
        ("keys", keys, COL["key"], 1.0),
        ("ON:OFF key", onoff, COL["key_dark"], 1.0),
        ("levelling feet", _feet(), COL["feet"], 1.0),
        ("chamber floor", floor, COL["floor"], 1.0),
        ("pan", pan, COL["steel"], 1.0),
        ("breeze ring", ring, COL["steel"], 1.0),
        ("breeze break bottom ring", bb["bottom"], COL["frame"], 1.0),
        ("breeze break top ring", bb["top"], COL["frame"], 1.0),
        ("front pane posts", bb["posts"], COL["frame"], 1.0),
        ("door handles", bb["handles"], COL["handle"], 1.0),
        ("rear column", _rear_column(), COL["body"], 1.0),
        ("lid frame", lid["frame"], COL["frame"], 1.0),
        ("lid handle, knob and latch", lid["fittings"], COL["handle"], 1.0),
        ("front pane (glass)", bb["front"], COL["glass"], G),
        ("left door (glass)", bb["ldoor"], COL["glass"], G),
        ("right door (glass)", bb["rdoor"], COL["glass"], G),
        ("lid glass", lid["glass"], COL["glass"], G),
    ]
    return [dict(name=n, shape=s, color=c, opacity=o) for n, s, c, o in rows]


def bounding_box(parts) -> tuple:
    bb = None
    for p in parts:
        b = p["shape"].BoundingBox()
        bb = b if bb is None else bb.add(b)
    return (round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2), round(bb.zmax, 2))


# --------------------------------------------------------------------------- #
# preview render (vtk, offscreen)
# --------------------------------------------------------------------------- #
def _polydata(shape, tol=0.15, ang=0.2):
    import vtk
    verts, tris = shape.tessellate(tol, ang)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for a, b, c in tris:
        cells.InsertNextCell(3)
        cells.InsertCellPoint(a)
        cells.InsertCellPoint(b)
        cells.InsertCellPoint(c)
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    nrm = vtk.vtkPolyDataNormals()
    nrm.SetInputData(pd)
    nrm.SetFeatureAngle(35.0)
    nrm.SplittingOn()
    nrm.Update()
    return nrm.GetOutput()


def render(parts, out: Path, az=225.0, el=20.0, size=(1100, 1100), dolly=1.3):
    import vtk
    ren = vtk.vtkRenderer()
    ren.SetBackground(1.0, 1.0, 1.0)
    ren.SetUseDepthPeeling(1)
    ren.SetMaximumNumberOfPeels(100)
    ren.SetOcclusionRatio(0.0)
    for p in parts:
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputData(_polydata(p["shape"]))
        a = vtk.vtkActor()
        a.SetMapper(mp)
        pr = a.GetProperty()
        pr.SetColor(*p["color"])
        pr.SetOpacity(p["opacity"])
        pr.SetAmbient(0.28)
        pr.SetDiffuse(0.78)
        pr.SetSpecular(0.35 if p["opacity"] < 1 else 0.18)
        pr.SetSpecularPower(30 if p["opacity"] < 1 else 15)
        ren.AddActor(a)
    # bench
    bench = vtk.vtkCubeSource()
    bench.SetBounds(-190, 190, -230, 190, -10, 0)
    bm = vtk.vtkPolyDataMapper()
    bm.SetInputConnection(bench.GetOutputPort())
    ba = vtk.vtkActor()
    ba.SetMapper(bm)
    ba.GetProperty().SetColor(0.93, 0.92, 0.90)
    ren.AddActor(ba)
    cam = ren.GetActiveCamera()
    fx, fy, fz = 0.0, -20.0, 150.0
    cam.SetFocalPoint(fx, fy, fz)
    a_, e_ = math.radians(az), math.radians(el)
    cam.SetPosition(fx + 1000 * math.cos(e_) * math.cos(a_), fy + 1000 * math.cos(e_) * math.sin(a_), fz + 1000 * math.sin(e_))
    cam.SetViewUp(0, 0, 1)
    ren.ResetCamera()
    cam.Dolly(dolly)
    ren.ResetCameraClippingRange()
    key = vtk.vtkLight()
    key.SetLightTypeToCameraLight()
    key.SetPosition(0.4, 0.6, 1.0)
    key.SetIntensity(0.85)
    ren.AddLight(key)
    fill = vtk.vtkLight()
    fill.SetLightTypeToCameraLight()
    fill.SetPosition(-0.6, -0.2, 0.8)
    fill.SetIntensity(0.35)
    ren.AddLight(fill)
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


if __name__ == "__main__":
    import time
    t0 = time.time()
    P = hr250az_parts()
    print("parts:", len(P), "| bounding box (x0, x1, y0, y1, z0, z1):", bounding_box(P), f"| built in {time.time() - t0:.1f} s")
    OUT.mkdir(exist_ok=True)
    fn = render(P, OUT / "hr250az_model.png")
    print("wrote", fn.relative_to(HERE), f"| {time.time() - t0:.1f} s")
