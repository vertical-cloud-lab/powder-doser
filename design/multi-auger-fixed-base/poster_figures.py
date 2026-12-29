"""Poster figures for the three-auger tri-star (issue #204, 1 Dec 2026).

Ethan asked for figures for a poster, like the last poster's (docs/poster/powder-doser-poster.pdf):

  1. the finished station, without the scale, with each part labelled   -> poster/tristar_labeled.png
     (and poster/tristar_render.png: the same render without labels, on a transparent background)
  2. an exploded view with all the parts                               -> poster/tristar_exploded.png
  3. a cost comparison: a commercial doser, today's doser and the tri-star -> poster/cost_comparison.png

Where the model comes from:
  * Ethan's parts and their places: his Onshape assembly "Assemby-Claude edits" as it was on 1 Dec 2026 (plates at
    36.4 deg), saved in poster/assembly_definition.json; each unique part is exported as STL once
    (render_actuators.export_stl: 14 exports, 28 requests, cached in /tmp/render_cache);
  * the P16-200s, U-brackets, pins, screws and nuts: render_actuators.local_parts (Actuonix's STEP via
    p16_actuonix.py, and actuator_hardware.py), the same set the 30 Nov renders drew;
  * the solenoids (Adafruit 412): solenoid412.py, drawn from Adafruit's drawing (frame, coil, plunger, return
    spring, E-clip, brass tip, leads, and the two M3 screws that hold its ears).  tap-bracket/tap-bracket-pr170.step
    holds #203's bracket in PR #170's frame; that bracket is fitted (ICP) onto each tap bracket in Ethan's assembly,
    and the solenoid goes where solenoid412.TO_PR170 puts it on that bracket.

Second pass (1 Dec, later): the labelled render is viewed from 15 deg up instead of 24 (view_study() compared 57
views; --views writes poster/view_study.json and poster/view_options.png), each label points at the visible copy of
its part nearest its side, and a close-up of one solenoid (poster/solenoid_detail.png) sits between the front legs.

Third pass (1 Dec, later still): the mounting hardware was labelled by name only, every part's name is 1.5x bigger
(NAME_PX), and poster/tristar_labeled_names_only.png dropped every description on the station.

Fourth pass (1 Dec, Ethan picked the first render as the one to update): the station is viewed from the first
render's camera again (FIRST_DIR, 24 deg up), every part is labelled by its name only, with the third pass's bigger
names, on the side it had in the first render (FIRST_SIDES; only the drive pinion moves, to the left), and the
solenoid close-up is no longer on the figure (poster/solenoid_detail.png is still made, on its own).
The solenoids stay the second pass's Adafruit 412 with its spring.  tristar_labeled_names_only.png is gone: the
figure itself is names only now.

render_actuators.ETHAN has two labels swapped: element 68af1a08... is #203's tap bracket (27 cm3, 37-67 mm behind
the hinge) and 59890746... is the rear Flexible Bracket (11 cm3, at the back edge), so the 30 Nov renders show the
rear brackets in magenta.  This script names them by volume and position (ELEMENT below).

    python poster_figures.py                  # all three figures (about 3 min once the STL cache is warm)
    python poster_figures.py --only labeled --views   # the labelled render, with the camera-angle comparison
    python poster_figures.py --cost-only      # just the cost chart and poster/cost.json (no CAD, no API)
    python poster_figures.py --fetch          # refresh poster/assembly_definition.json from Onshape first (1 call)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
POSTER = HERE / "poster"
DEFN = POSTER / "assembly_definition.json"
FONT_DIR = Path("/tmp/fonts")
CARLITO = "https://raw.githubusercontent.com/google/fonts/main/ofl/carlito/"   # OFL; metric clone of Calibri

# --------------------------------------------------------------------------- #
# colours: the last poster's render (grey printed structure, gold auger, light-blue brackets, purple tapper, green
# pinion, black motors), so the two dosers read as one family
# --------------------------------------------------------------------------- #
COL = dict(
    base=(0.56, 0.59, 0.64), leg=(0.56, 0.59, 0.64), foot=(0.56, 0.59, 0.64), plate=(0.73, 0.75, 0.79),
    auger=(0.80, 0.66, 0.38), cap=(0.64, 0.51, 0.28), bracket=(0.60, 0.74, 0.84), tap=(0.55, 0.42, 0.72),
    pinion=(0.38, 0.70, 0.41), stepper=(0.16, 0.16, 0.18), clevis=(0.89, 0.55, 0.24), tube=(0.81, 0.83, 0.86),
    housing=(0.22, 0.23, 0.26), rod=(0.86, 0.87, 0.89), ubracket=(0.70, 0.71, 0.74), solenoid=(0.20, 0.20, 0.22),
    plunger=(0.80, 0.81, 0.83), screw=(0.17, 0.17, 0.18), nut=(0.74, 0.75, 0.77), zinc=(0.82, 0.81, 0.74),
)

# Ethan's Part Studios (elementId) -> key
ELEMENT = {
    "8dfbb42f71a321a61372c441": "base",
    "3168dc9d095792f6212b928e": "plate",
    "68af1a083e7d90e44c40f87c": "tap",          # #203's solenoid bracket (27 cm3)
    "59890746941ebde49fa31a66": "bracket",      # rear Flexible Bracket (11 cm3)
    "3c166b7f26f467535e63234e": "auger",
    "34e4bc84d0ac2aa4e927b73b": "pinion",
    "5ef6a37b85850c1d033f632a": "clevis",
    "32564b9b82482a7a84eb1ed6": "leg",
    "cd9d7a620fe2c97403cd28aa": "tube",
    "1cd848a86f46d57945d1503f": "foot",
    "8012a60576485956c063ac1f": "table",
    "9f790982ce437fc637087e0a": "scale",
}
PARTID = {"KFfT": "cap", "KFnT": "stepper"}     # in the linked stepper/cap Part Studio 63238e12...
LOCAL = {   # render_actuators.local_parts names -> (key, colour)
    "P16-200 housing": ("housing", "housing"), "P16-200 rod": ("rod", "rod"), "P16 U-bracket": ("ubracket", "ubracket"),
    "M4 x 20 socket head screw": ("clevis_pin", "screw"), "M4 nyloc nut": ("clevis_nut", "zinc"),
    "8-32 x 5-8 pan head screw": ("rear_pin", "zinc"), "8-32 lock nut": ("rear_nut", "zinc"),
    "M3 x 12 button head screw": ("ub_screw", "screw"), "M3 hex nut": ("ub_nut", "nut"),
    "M3 x 10 socket head (clevis block)": ("cb_screw", "screw"), "M3 nut (clevis block)": ("cb_nut", "nut"),
    "M5 x 25 socket head (hinge)": ("hinge_screw", "screw"),
    "M4 x 25 countersunk (leg to base)": ("leg_screw", "screw"), "M4 nut (leg to base)": ("leg_nut", "nut"),
    "M5 x 40 hex bolt (height pin)": ("height_pin", "zinc"), "M5 wing nut (height pin)": ("wing_nut", "zinc"),
    "M4 x 35 socket head (foot)": ("foot_screw", "screw"), "M4 nyloc (foot)": ("foot_nut", "zinc"),
}
TILTS = {"plate", "tap", "bracket", "auger", "cap", "stepper", "pinion", "clevis", "solenoid", "plunger",
         "clevis_pin", "clevis_nut", "cb_screw", "cb_nut"}

# what each part is called on the figures: (name, what it does)
NAMES = {
    "auger": ("Auger", "holds the powder and screws it out"),
    "cap": ("Auger cap", "closes the fill end"),
    "stepper": ("Stepper motor", "NEMA 11: turns the auger"),
    "pinion": ("Drive pinion", "20T, onto the auger's 44T gear"),
    "bracket": ("Rear bracket", "carries the tube"),
    "tap": ("Tap bracket", "carries the tube and the solenoid"),
    "solenoid": ("Solenoid", "taps the tube"),
    "plate": ("Mounting plate", "tilts on its hinge"),
    "clevis": ("Clevis block", "joins the actuator to the plate"),
    "housing": ("Linear actuator", "Actuonix P16-200: tilts the module"),
    "ubracket": ("U-bracket", "holds the actuator's rear end"),
    "base": ("Tri-star base", "one print, three hinges"),
    "leg": ("Leg head", "bolts under the base"),
    "tube": ("Telescoping leg", "20 mm aluminium tube"),
    "height_pin": ("Height pin", "M5 bolt and wing nut"),
    "foot": ("Foot", "printed"),
    "hinge_screw": ("Hinge screw", "M5"),
}


# --------------------------------------------------------------------------- #
# fonts
# --------------------------------------------------------------------------- #
def font_path(bold=False):
    name = "Carlito-Bold.ttf" if bold else "Carlito-Regular.ttf"
    p = FONT_DIR / name
    if not p.exists():
        try:
            FONT_DIR.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(CARLITO + name, p)
        except Exception:                                    # noqa: BLE001  (fall back to DejaVu)
            return "/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if bold else "") + ".ttf"
    return str(p)


def pil_font(size, bold=False):
    from PIL import ImageFont
    return ImageFont.truetype(font_path(bold), size)


# --------------------------------------------------------------------------- #
# the station
# --------------------------------------------------------------------------- #
def definition(fetch=False):
    import render_actuators as RA
    if fetch or not DEFN.exists():
        import onshape_clevis as OC
        d = RA.STATE["document"]
        defn = OC.call("GET", f"/assemblies/d/{d['did']}/w/{d['wid']}/e/{d['assembly_eid']}",
                       params={"includeMateFeatures": "false", "includeNonSolids": "false"})
        POSTER.mkdir(exist_ok=True)
        DEFN.write_text(json.dumps(defn, indent=1) + "\n")
    return json.loads(DEFN.read_text())


def solenoid_parts(taps):
    """The Adafruit 412 on each tap bracket.  tap-bracket-pr170.step holds #203's bracket in PR #170's frame; that
    bracket is fitted (ICP) onto each tap bracket in Ethan's assembly, and solenoid412's model (drawn from Adafruit's
    drawing, at rest) goes where its TO_PR170 puts it on that bracket.  Also measures, on each of Ethan's brackets,
    where its plunger bore and side plate are, against where the real solenoid's plunger sits."""
    import render_actuators as RA
    import solenoid412 as S
    import tap_bracket as TB
    sol = dict(TB.read_named_solids(HERE / "tap-bracket" / "tap-bracket-pr170.step"))
    src = RA.tess(sol["tap_bracket"], 0.1, 0.2)
    rng = np.random.default_rng(204)
    src_pts = np.vstack([src.sample(5000, seed=rng), src.vertices])
    pieces = S.pieces()
    out, fits = [], []
    for p in taps:
        m = RA.world_mesh(p)
        dst = np.vstack([m.sample(5000, seed=rng), m.vertices])
        med, p95, T = TB.fit(src_pts, dst, iters=25)
        fits.append(dict(median_mm=round(med, 3), p95_mm=round(p95, 3), **bracket_check(m, T)))
        for name, mesh, col, metal in pieces:
            out.append(dict(key="solenoid", piece=name, mesh=mesh, M=T @ S.TO_PR170, color=col, metal=metal,
                            module=p["module"]))
    return out, fits


def bracket_check(m, T):
    """Ethan's tap bracket (world mesh m), back in PR #170's frame (inverse of the fit T): the centre and size of
    its plunger bore (in its front wall, x 12.75-24.75) and where its side plate's inner face is, against the real
    solenoid's plunger axis (solenoid412.TO_PR170)."""
    import solenoid412 as S
    V = (np.c_[m.vertices, np.ones(len(m.vertices))] @ np.linalg.inv(T).T)[:, :3]
    ax = S.TO_PR170[:3, 3]
    sel = V[(V[:, 0] > 12.0) & (V[:, 0] < 25.5)]
    r = np.hypot(sel[:, 1] - ax[1], sel[:, 2] - ax[2])
    ring = sel[(r > 1.5) & (r < 6.0)]
    res = {}
    if len(ring) >= 6:
        A = np.c_[2 * ring[:, 1], 2 * ring[:, 2], np.ones(len(ring))]
        b = ring[:, 1] ** 2 + ring[:, 2] ** 2
        cy, cz, c = np.linalg.lstsq(A, b, rcond=None)[0]
        res["bore_centre_yz"] = [round(float(cy), 2), round(float(cz), 2)]
        res["bore_d"] = round(2 * math.sqrt(c + cy ** 2 + cz ** 2), 2)
        res["bore_off_axis_mm"] = round(float(math.hypot(cy - ax[1], cz - ax[2])), 2)
    side = V[(V[:, 0] > 27.0) & (V[:, 0] < 52.0) & (V[:, 2] > 31.0) & (V[:, 2] < 54.0) & (V[:, 1] > 95.0)
             & (V[:, 1] < 101.0)]
    if len(side):
        res["side_plate_inner_face_y"] = round(float(side[:, 1].min()), 2)
    res["solenoid_axis_yz"] = [round(float(ax[1]), 2), round(float(ax[2]), 2)]
    return res


def station(defn):
    """Every part of the station (no table, no scale), as dicts with key, mesh, M (mm), colour and module."""
    import render_actuators as RA
    stats = {"exports": 0, "http_requests": 0}
    E, occ = RA.ethan_parts(defn, stats)
    inst = {i["id"]: i for i in defn["rootAssembly"]["instances"]}
    parts = []
    for p in E:
        i = inst[p["inst"]]
        key = PARTID.get(i["partId"]) if i["elementId"] == "63238e12e60f9e265e93dfde" else ELEMENT.get(i["elementId"])
        if key in (None, "table", "scale"):
            continue
        parts.append(dict(key=key, mesh=p["mesh"], M=p["M"], color=COL[key], inst=p["inst"]))
    L, mods = RA.local_parts(occ, defn)
    for p in L:
        key, col = LOCAL[p["name"]]
        parts.append(dict(key=key, mesh=p["mesh"], M=p["M"], color=COL[col], module=p.get("module")))
    # module of every part: nearest module direction (the base is on the axis)
    dirs = [np.array(m["clevis_pin"][:2]) / np.linalg.norm(m["clevis_pin"][:2]) for m in mods]
    for p in parts:
        c = RA.world_mesh(p).bounds.mean(axis=0)
        r = math.hypot(c[0], c[1])
        p["module"] = None if (p["key"] == "base" or r < 5) else int(np.argmax([d @ (c[:2] / r) for d in dirs]))
    sol, fits = solenoid_parts([p for p in parts if p["key"] == "tap"])
    parts += sol
    return parts, mods, stats, fits


# --------------------------------------------------------------------------- #
# rendering (VTK, off screen)
# --------------------------------------------------------------------------- #
_PD = {}


def _actor(p, flat=None):
    import vtk
    import render_actuators as RA
    key = id(p["mesh"])
    if key not in _PD:
        _PD[key] = RA._polydata(p["mesh"])
    mp = vtk.vtkPolyDataMapper()
    mp.SetInputData(_PD[key])
    a = vtk.vtkActor()
    a.SetMapper(mp)
    pr = a.GetProperty()
    if flat is not None:                              # ID pass: exact colour, no lighting
        mp.ScalarVisibilityOff()
        pr.SetColor(*flat)
        pr.LightingOff()
        pr.SetInterpolationToFlat()
        pr.SetAmbient(1.0)
        pr.SetDiffuse(0.0)
        pr.SetSpecular(0.0)
    else:
        pr.SetColor(*p["color"])
        pr.SetOpacity(float(p.get("opacity", 1.0)))       # glass (poster_balance_module.py); 1 for everything else
        metal = p.get("metal", p["key"] in ("rod", "tube", "plunger", "nut", "zinc", "ubracket", "clevis_nut",
                                            "rear_pin", "rear_nut", "height_pin", "wing_nut", "foot_nut", "cb_nut",
                                            "leg_nut", "ub_nut"))
        pr.SetAmbient(float(p.get("ambient", 0.22)))      # the bench top (poster_balance_module.py) is lit brighter
        pr.SetDiffuse(0.80)
        pr.SetSpecular(0.50 if metal else 0.12)
        pr.SetSpecularPower(40 if metal else 12)
    t = vtk.vtkTransform()
    t.SetMatrix([float(v) for v in np.asarray(p["M"], float).reshape(-1)])
    a.SetUserTransform(t)
    return a


def render(parts, cam, size, ids=None, ssao=False, supersample=2):
    """Render parts; returns (RGB uint8 image, 4x4 world->pixel matrix).  ids: one flat colour per part (ID pass)."""
    import vtk
    from vtkmodules.util.numpy_support import vtk_to_numpy
    ss = 1 if ids is not None else supersample
    W, H = size[0] * ss, size[1] * ss
    ren = vtk.vtkRenderer()
    ren.SetBackground(1.0, 1.0, 1.0)
    glass = ids is None and any(p.get("opacity", 1.0) < 1.0 for p in parts)
    if glass:                                          # see-through parts: sort them per pixel
        ren.SetUseDepthPeeling(1)
        ren.SetMaximumNumberOfPeels(100)
        ren.SetOcclusionRatio(0.0)
    for k, p in enumerate(parts):
        ren.AddActor(_actor(p, None if ids is None else ids[k]))
    c = ren.GetActiveCamera()
    focal, direction = np.asarray(cam["focal"], float), np.asarray(cam["dir"], float)
    direction /= np.linalg.norm(direction)
    c.SetFocalPoint(*focal)
    c.SetPosition(*(focal + cam["dist"] * direction))
    c.SetViewUp(*cam.get("up", (0.0, 0.0, 1.0)))
    c.SetViewAngle(cam.get("angle", 20.0))
    ren.ResetCameraClippingRange()
    if ids is None:
        ren.AutomaticLightCreationOff()
        for pos, inten in (((0.35, 0.65, 1.0), 0.80), ((-0.7, -0.1, 0.6), 0.35), ((0.0, -1.0, -0.2), 0.12)):
            li = vtk.vtkLight()
            li.SetLightTypeToCameraLight()
            li.SetPosition(*pos)
            li.SetIntensity(inten)
            ren.AddLight(li)
        if ssao:
            ren.UseSSAOOn()
            ren.SetSSAORadius(cam.get("ssao_radius", 12.0))
            ren.SetSSAOBias(0.05)
            ren.SetSSAOKernelSize(128)
            ren.SSAOBlurOn()
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(0)
    if glass:
        win.SetAlphaBitPlanes(1)
    win.SetSize(W, H)
    win.AddRenderer(ren)
    win.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.ReadFrontBufferOff()
    w2i.SetInputBufferTypeToRGB()
    w2i.Update()
    img = vtk_to_numpy(w2i.GetOutput().GetPointData().GetScalars()).reshape(H, W, -1)[::-1].copy()
    # world -> pixel (of the returned, downsampled image)
    P = np.array([[c.GetCompositeProjectionTransformMatrix(W / H, -1, 1).GetElement(i, j) for j in range(4)]
                  for i in range(4)])
    S = np.array([[size[0] / 2, 0, 0, size[0] / 2], [0, -size[1] / 2, 0, size[1] / 2], [0, 0, 1, 0], [0, 0, 0, 1]])
    win.Finalize()
    if ss > 1:
        from PIL import Image
        img = np.asarray(Image.fromarray(img).resize(size, Image.LANCZOS))
    return img, S @ P


def camera_matrix(cam, size):
    """world -> pixel for a camera dict, without rendering."""
    import vtk
    c = vtk.vtkCamera()
    focal, direction = np.asarray(cam["focal"], float), np.asarray(cam["dir"], float)
    direction /= np.linalg.norm(direction)
    c.SetFocalPoint(*focal)
    c.SetPosition(*(focal + cam["dist"] * direction))
    c.SetViewUp(*cam.get("up", (0.0, 0.0, 1.0)))
    c.SetViewAngle(cam.get("angle", 20.0))
    c.SetClippingRange(1.0, 1e5)
    P = np.array([[c.GetCompositeProjectionTransformMatrix(size[0] / size[1], -1, 1).GetElement(i, j) for j in range(4)]
                  for i in range(4)])
    S = np.array([[size[0] / 2, 0, 0, size[0] / 2], [0, -size[1] / 2, 0, size[1] / 2], [0, 0, 1, 0], [0, 0, 0, 1]])
    return S @ P


def scene_points(parts, n=250000):
    import render_actuators as RA
    pts = np.vstack([RA.world_mesh(p).vertices for p in parts])
    step = max(1, len(pts) // n)
    return pts[::step]


def fit_camera(parts, cam, size, frac=0.94, pts=None):
    """Move the focal point and distance so the whole scene fills `frac` of the frame, centred."""
    pts = scene_points(parts) if pts is None else pts
    cam = dict(cam)
    cam["focal"] = tuple((pts.min(0) + pts.max(0)) / 2)
    d = np.asarray(cam["dir"], float) / np.linalg.norm(cam["dir"])
    up = np.asarray(cam.get("up", (0, 0, 1.0)), float)
    right = np.cross(up, d)
    right /= np.linalg.norm(right)
    upv = np.cross(d, right)
    for _ in range(6):
        xy = project(camera_matrix(cam, size), pts)
        lo, hi = xy.min(0), xy.max(0)
        zoom = max((hi[0] - lo[0]) / size[0], (hi[1] - lo[1]) / size[1]) / frac
        cam["dist"] *= zoom
        # pan so the projected box is centred (pixels -> mm at the focal plane)
        mm_per_px = 2 * cam["dist"] * math.tan(math.radians(cam.get("angle", 20.0)) / 2) / size[1]
        cx, cy = (lo + hi) / 2 - np.array(size) / 2
        cam["focal"] = tuple(np.asarray(cam["focal"]) + mm_per_px * (cx * right - cy * upv) / max(zoom, 1e-6))
    return cam


def project(M, pts):
    pts = np.atleast_2d(pts)
    h = np.c_[pts, np.ones(len(pts))] @ M.T
    return h[:, :2] / h[:, 3:4]


def id_colors(n):
    k = np.arange(1, n + 1)
    return [((v & 0xFF) / 255.0, ((v >> 8) & 0xFF) / 255.0, 0.5) for v in k * 7]   # 7 apart: robust to rounding


def id_image(parts, cam, size):
    """Which part is visible at each pixel (-1: background)."""
    cols = id_colors(len(parts))
    img, _ = render(parts, cam, size, ids=cols)
    code = img[..., 0].astype(int) + 256 * img[..., 1].astype(int)
    lut = {int(round(c[0] * 255)) + 256 * int(round(c[1] * 255)): k for k, c in enumerate(cols)}
    out = np.full(code.shape, -1, int)
    for v, k in lut.items():
        out[code == v] = k
    out[img[..., 2] != 128] = -1
    return out


def anchors(idimg, parts, keys, prefer=None):
    """For each key: the visible pixel deepest inside its largest visible instance (so the leader lands on it)."""
    from scipy import ndimage
    res = {}
    for key in keys:
        best = None
        for k, p in enumerate(parts):
            if p["key"] != key or (prefer and key in prefer and p.get("module") != prefer[key]):
                continue
            mask = idimg == k
            n = int(mask.sum())
            if n == 0:
                continue
            lab, nl = ndimage.label(mask)
            sizes = ndimage.sum(mask, lab, range(1, nl + 1))
            big = lab == (1 + int(np.argmax(sizes)))
            dt = ndimage.distance_transform_edt(big)
            y, x = np.unravel_index(int(np.argmax(dt)), dt.shape)
            cand = dict(x=float(x), y=float(y), pixels=n, part=k, depth=float(dt.max()))
            best = best or []
            best.append(cand)
        if best:
            best.sort(key=lambda c: -c["pixels"])
            res[key] = dict(best[0], candidates=best)
    return res


# --------------------------------------------------------------------------- #
# callouts
# --------------------------------------------------------------------------- #
def layout_side(items, top, bottom, gap):
    """items: [(anchor_y, height)] sorted by anchor_y -> label centre ys, spread so none overlap."""
    ys = [a for a, _ in items]
    hs = [h for _, h in items]
    for _ in range(200):
        moved = False
        for i in range(1, len(ys)):
            need = (hs[i - 1] + hs[i]) / 2 + gap
            if ys[i] - ys[i - 1] < need:
                d = (need - (ys[i] - ys[i - 1])) / 2
                ys[i - 1] -= d
                ys[i] += d
                moved = True
        if ys and ys[0] - hs[0] / 2 < top:
            s = top - (ys[0] - hs[0] / 2)
            ys = [y + s for y in ys]
        if ys and ys[-1] + hs[-1] / 2 > bottom:
            s = ys[-1] + hs[-1] / 2 - bottom
            ys = [y - s for y in ys]
        if not moved:
            break
    return ys


def _cross(p1, p2, p3, p4):
    """Do segments p1-p2 and p3-p4 cross?"""
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(p3, p4, p1), orient(p3, p4, p2)
    d3, d4 = orient(p1, p2, p3), orient(p1, p2, p4)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def callouts(img, anc, labels, margin, out, title=None, subtitle=None, sides=None, name_px=56, sub_px=42,
             transparent_mask=None, insets=(), dot=9, line_w=4, imbalance=2):
    """Put the render in the middle, labels in the side margins with leader lines to their anchors.
    insets: [(PIL image, (x, y) in the render's pixels)] pasted over the render before the leaders are drawn."""
    from PIL import Image, ImageDraw
    H, W = img.shape[:2]
    fb, fr = pil_font(name_px, True), pil_font(sub_px)
    head = 0
    if title:
        head = int(name_px * 2.6 + (sub_px * 1.6 if subtitle else 0))
    canvas = Image.new("RGB", (W + 2 * margin, H + head), "white")
    canvas.paste(Image.fromarray(img), (margin, head))
    for im, (x, y) in insets:
        canvas.paste(im, (margin + int(x), head + int(y)))
    d = ImageDraw.Draw(canvas)
    ink, grey, line = (25, 25, 25), (110, 110, 110), (128, 128, 128)
    if title:
        d.text((40, 30), title, font=pil_font(int(name_px * 1.25), True), fill=ink)
        if subtitle:
            d.text((40, 30 + int(name_px * 1.6)), subtitle, font=fr, fill=grey)
    entries = {"L": [], "R": []}
    todo = [(key, name, sub) for key, (name, sub) in labels if key in anc]

    def good(key):
        """The copies of a part worth pointing at: well visible, not a sliver."""
        a = anc[key]
        c = [c for c in a.get("candidates", [a]) if c["pixels"] >= max(0.25 * a["pixels"], 60) and c["depth"] >= 2.5]
        return c or [a]

    def toward(key, side):
        """The good copy nearest that side's margin."""
        return (min if side == "L" else max)(good(key), key=lambda c: c["x"])
    # sides: by where the best copy is, then balanced to within `imbalance`; a label moves across only if it has a
    # good copy on the other half, and the one whose copy is nearest the other margin moves first
    side_of = {k: (sides or {}).get(k) or ("L" if anc[k]["x"] < W / 2 else "R") for k, _, _ in todo}
    for _ in range(len(todo)):
        nl = sum(1 for v in side_of.values() if v == "L")
        nr = len(side_of) - nl
        if abs(nl - nr) <= imbalance:
            break
        big = "L" if nl > nr else "R"
        other = "R" if big == "L" else "L"
        movable = [k for k, _, _ in todo if side_of[k] == big and k not in (sides or {})
                   and ((toward(k, other)["x"] >= W / 2) if other == "R" else (toward(k, other)["x"] < W / 2))]
        if not movable:
            movable = [k for k, _, _ in todo if side_of[k] == big and k not in (sides or {})]
        if not movable:
            break
        k = (max if other == "R" else min)(movable, key=lambda q: toward(q, other)["x"])
        side_of[k] = other
    for key, name, sub in todo:
        a = toward(key, side_of[key])
        h = name_px * 1.05 + (sub_px * 1.15 if sub else 0)
        entries[side_of[key]].append(dict(key=key, name=name, sub=sub, ax=a["x"] + margin, ay=a["y"] + head, h=h))
    placed = []
    for side, es in entries.items():
        es.sort(key=lambda e: e["ay"])
        ys = layout_side([(e["ay"], e["h"]) for e in es], head + 20, head + H - 20, gap=name_px * 0.45)
        # uncross: the slots stay where they are; swap which label takes which slot while two leaders cross
        ex = margin - 10 if side == "L" else W + margin + 10
        for _ in range(60):
            swapped = False
            for i in range(len(es)):
                for j in range(i + 1, len(es)):
                    if _cross((ex, ys[i]), (es[i]["ax"], es[i]["ay"]), (ex, ys[j]), (es[j]["ax"], es[j]["ay"])):
                        es[i], es[j] = es[j], es[i]
                        swapped = True
            if not swapped:
                break
        if any(abs(a["h"] - b["h"]) > 1 for a, b in zip(es, es[1:])):     # heights differ: re-spread in the new order
            ys = layout_side([(y, e["h"]) for e, y in zip(es, ys)], head + 20, head + H - 20, gap=name_px * 0.45)
        for e, y in zip(es, ys):
            wn = max(d.textlength(e["name"], font=fb), d.textlength(e["sub"] or "", font=fr))
            if side == "L":
                tx = margin - 30 - wn
                elbow = margin - 10
            else:
                tx = W + margin + 30
                elbow = W + margin + 10
            ty = y - e["h"] / 2
            ly = ty + name_px * 0.55                       # leader meets the name's mid-height
            path = [(e["ax"], e["ay"]), (elbow, ly), (tx - 12 if side == "R" else tx + wn + 12, ly)]
            d.line(path, fill="white", width=line_w + 7, joint="curve")   # halo: keeps the leader visible on dark parts
            d.line(path, fill=line, width=line_w, joint="curve")
            r = dot
            d.ellipse((e["ax"] - r, e["ay"] - r, e["ax"] + r, e["ay"] + r), fill=(40, 40, 40), outline="white",
                      width=max(2, r // 3))
            al = "la" if side == "R" else "ra"
            xx = tx if side == "R" else tx + wn
            d.text((xx, ty), e["name"], font=fb, fill=ink, anchor=al)
            if e["sub"]:
                d.text((xx, ty + name_px * 1.05), e["sub"], font=fr, fill=grey, anchor=al)
            placed.append(dict(key=e["key"], name=e["name"], anchor=[round(e["ax"]), round(e["ay"])], label_y=round(y),
                               side=side))
    canvas.save(out, dpi=(300, 300))
    return placed


# --------------------------------------------------------------------------- #
# figure 1: the station, labelled
# --------------------------------------------------------------------------- #
def view_dir(az, el):
    """Unit vector from the focal point toward the camera: azimuth from +x (degrees, counter-clockwise seen from
    above) and elevation above the bench."""
    a, e = math.radians(az), math.radians(el)
    return (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))


# 1 Dec (first poster render): azimuth 257.3, elevation 23.8.  view_study() compared 57 views; from 15 deg (VIEW),
# the same azimuth shows more of both the doser heads and the stand (poster/view_study.json), and takes two and three
# used it.  Take four (Ethan, 1 Dec): he picked the first render as the one to update, so the station is viewed from
# exactly where that render looked from (FIRST_DIR; OLD_VIEW is its azimuth and elevation, rounded).
OLD_VIEW = (257.3, 23.8)
VIEW = (257.3, 15.0)
FIRST_DIR = (-0.21, -0.93, 0.42)
STATION_CAM = dict(focal=(0.0, 0.0, -100.0), dir=FIRST_DIR, dist=2700.0, angle=17.0)
LABEL_KEYS = ["auger", "cap", "stepper", "pinion", "bracket", "tap", "solenoid", "plate", "clevis", "housing",
              "ubracket", "base", "leg", "tube", "height_pin", "foot"]
# Take three (Ethan, 1 Dec) drew every part's name 1.5x bigger: 84 px, 20 pt at 300 dpi (it was 56 px, 13 pt).
# Take four (Ethan, 1 Dec): every part by its name only, with no grey description under it, and each label on the
# side it had in the first render, except the drive pinion: from the right, its leader ran through the auger's dot,
# so it comes in from the left.
NAME_PX = 84
FIRST_SIDES = dict(cap="L", pinion="L", stepper="L", clevis="L", leg="L", height_pin="L", ubracket="L", tube="L",
                   foot="L", auger="R", bracket="R", plate="R", tap="R", solenoid="R", base="R", housing="R")
LABEL_MARGIN = 820            # px each side of the render for the labels
HEAD_KEYS = ["auger", "cap", "stepper", "pinion", "bracket", "tap", "solenoid", "plate", "clevis", "spring"]
STAND_KEYS = ["housing", "ubracket", "base", "leg", "tube", "height_pin", "foot"]


def visibility(parts, cam, size):
    """For each labelled part (and the solenoids' springs): the visible pixels of its best-shown copy."""
    ids = id_image(parts, cam, size)
    cnt = np.bincount(ids[ids >= 0].ravel(), minlength=len(parts))
    vis = {}
    for key in LABEL_KEYS + ["spring"]:
        if key == "solenoid":                      # one solenoid = all its pieces in one module
            vis[key] = max(int(sum(cnt[i] for i, p in enumerate(parts) if p["key"] == key and p.get("module") == m))
                           for m in range(3))
        elif key == "spring":
            vis[key] = max(int(cnt[i]) for i, p in enumerate(parts) if p.get("piece") == "spring")
        else:
            vis[key] = max([int(cnt[i]) for i, p in enumerate(parts) if p["key"] == key] or [0])
    return vis, float((ids >= 0).mean())


def view_study(parts, size=(760, 800)):
    """Which camera angle shows the most of every labelled part?  ID renders over one 120 deg sector of azimuth
    (the station is three-fold symmetric) and seven elevations, plus the 1 Dec view.  Each part's score is its
    visible pixels over its best in any view; the doser heads (HEAD_KEYS) and the stand (STAND_KEYS) are scored
    separately as geometric means."""
    t0 = time.time()
    pts = scene_points(parts)
    views = [OLD_VIEW] + [((OLD_VIEW[0] + 15 * k) % 360, el) for el in (15, 24, 32, 40, 48, 56, 65) for k in range(8)]
    rows = []
    for az, el in views:
        cam = fit_camera(parts, dict(STATION_CAM, dir=view_dir(az, el)), size, frac=0.96, pts=pts)
        vis, fill = visibility(parts, cam, size)
        rows.append(dict(az=round(az, 1), el=el, px=vis, fill=round(fill, 3)))
    best = {k: max(r["px"][k] for r in rows) for k in rows[0]["px"]}

    def geo(r, ks):
        return math.exp(float(np.mean([math.log(max(r["px"][k] / best[k], 1e-3)) for k in ks])))
    for r in rows:
        r["rel"] = {k: round(r["px"][k] / best[k], 3) for k in best}
        r["heads"], r["stand"] = round(geo(r, HEAD_KEYS), 3), round(geo(r, STAND_KEYS), 3)
        r["all"] = round(geo(r, HEAD_KEYS + STAND_KEYS), 3)
    old = rows[0]
    front = [r for r in rows if not any(q["heads"] >= r["heads"] and q["stand"] >= r["stand"] and
                                        (q["heads"] > r["heads"] or q["stand"] > r["stand"]) for q in rows)]
    rank = sorted(rows, key=lambda r: -r["all"])
    res = dict(size=list(size), seconds=round(time.time() - t0, 1), old_view=dict(az=OLD_VIEW[0], el=OLD_VIEW[1]),
               chosen=dict(az=VIEW[0], el=VIEW[1]), best_px=best,
               old_rank_of=[1 + rank.index(old), len(rows)],
               pareto_front=[dict(az=r["az"], el=r["el"], heads=r["heads"], stand=r["stand"]) for r in front],
               rows=rows)
    (POSTER / "view_study.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def view_sheet(parts, study, size=(700, 740)):
    """Six of the views side by side, each with its heads / stand scores against the 1 Dec view."""
    from PIL import Image, ImageDraw
    pts = scene_points(parts)
    rows = {(r["az"], r["el"]): r for r in study["rows"]}
    old = rows[(round(OLD_VIEW[0], 1), OLD_VIEW[1])]
    pick = [(OLD_VIEW, "1 Dec poster"), (VIEW, "new"), ((272.3, 24), ""), ((317.3, 32), ""), ((272.3, 40), ""),
            ((272.3, 56), "")]
    tiles = []

    def pct(v):
        v = round(100 * v)
        return f"{v:+d}%" if v else "0%"
    for (az, el), tag in pick:
        cam = fit_camera(parts, dict(STATION_CAM, dir=view_dir(az, el)), size, frac=0.94, pts=pts)
        img, _ = render(parts, cam, size)
        im = Image.new("RGB", (size[0], size[1] + 96), "white")
        im.paste(Image.fromarray(img), (0, 96))
        d = ImageDraw.Draw(im)
        r = rows[(round(az, 1), el)]
        head = f"azimuth {az:.0f}, elevation {el:.0f}" + (f"  ({tag})" if tag else "")
        d.text((18, 12), head, font=pil_font(30, True), fill=(25, 25, 25))
        txt = (f"doser heads {pct(r['heads'] / old['heads'] - 1)}   stand {pct(r['stand'] / old['stand'] - 1)}"
               if r is not old else "doser heads 0%   stand 0%  (reference)")
        d.text((18, 52), txt, font=pil_font(26), fill=(90, 90, 90))
        if tag == "new":
            d.rectangle((2, 2, im.width - 3, im.height - 3), outline=(106, 76, 226), width=5)
        tiles.append(np.asarray(im))
    sheet = np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:])])
    Image.fromarray(sheet).save(POSTER / "view_options.png", dpi=(300, 300))
    return "view_options.png"


SOLENOID_LABELS = [("spring", "Return spring", "resets it after a tap"), ("eclip", "E-clip", "holds the spring"),
                   ("armature", "Plunger", "pulled in to tap"), ("coil", "Coil", "12 V, 40 ohm"),
                   ("frame", "Frame", "on the bracket"), ("lead_red", "Leads", "to the driver")]


def solenoid_inset(parts, module, size=(500, 470), margin=300, name_px=44, sub_px=26):
    """A close-up of one module's solenoid (the station's other parts drawn round it), labelled; returns a PIL image.
    Third pass: its part names are 44 px (was 32), in step with the station's bigger names; the margins widen to fit."""
    import render_actuators as RA
    from PIL import Image, ImageDraw
    sol = [p for p in parts if p["key"] == "solenoid" and p.get("module") == module]
    M = sol[0]["M"]
    d_local = np.array([-0.55, 0.70, 0.45])                   # from the open side, the spring end and off the bracket
    cam = dict(focal=(0, 0, 0), dir=tuple(M[:3, :3] @ (d_local / np.linalg.norm(d_local))), dist=300.0, angle=18.0)
    keep = [p for p in sol if p["piece"] not in ("ear_screw", "lead_black")]
    cam = fit_camera(keep, cam, size, frac=0.80)
    near = [p for p in parts if p.get("module") == module or p["key"] == "base"]
    img, _ = render(near, cam, size, supersample=3)
    mine = {id(p) for p in sol}
    view = [dict(p, key=p["piece"]) if id(p) in mine else dict(p, key="ctx") for p in near]
    ids = id_image(view, cam, size)
    anc = anchors(ids, view, [k for k, _, _ in SOLENOID_LABELS])
    tmp = Path("/tmp") / "solenoid_inset.png"
    callouts(img, anc, [(k, (n, s)) for k, n, s in SOLENOID_LABELS], margin=margin, out=tmp, name_px=name_px,
             sub_px=sub_px, dot=6, line_w=3)
    im = Image.open(tmp).convert("RGB")
    title_h = int(name_px * 1.9)
    out = Image.new("RGB", (im.width, im.height + title_h), "white")
    out.paste(im, (0, title_h))
    d = ImageDraw.Draw(out)
    d.text((24, 14), "The tap solenoid, close up (Adafruit 412, at rest)", font=pil_font(int(name_px * 0.95), True),
           fill=(25, 25, 25))
    d.rounded_rectangle((2, 2, out.width - 3, out.height - 3), radius=18, outline=(160, 160, 160), width=3)
    return out, dict(module=module, labels=sorted(anc), missing=[k for k, _, _ in SOLENOID_LABELS if k not in anc])


def fig_labeled(parts, size=(2200, 2300)):
    t0 = time.time()
    cam = fit_camera(parts, STATION_CAM, size, frac=0.96)
    img, Mp = render(parts, cam, size)
    ids = id_image(parts, cam, size)
    keys = LABEL_KEYS
    anc = anchors(ids, parts, keys)
    # take four: every part by its name only, and no close-up on the figure
    labels = [(k, (NAMES[k][0], None)) for k in keys]
    out = POSTER / "tristar_labeled.png"
    placed = callouts(img, anc, labels, margin=LABEL_MARGIN, out=out, name_px=NAME_PX, sides=FIRST_SIDES)
    # the close-up of one solenoid, as a figure of its own (takes two and three put it between the front legs)
    from PIL import Image
    sm = parts[anc["solenoid"]["part"]]["module"]
    close, info = solenoid_inset(parts, sm)
    close.save(POSTER / "solenoid_detail.png", dpi=(300, 300))
    # the same render on a transparent background, for laying out the poster
    rgba = np.dstack([img, np.where(ids >= 0, 255, 0).astype(np.uint8)])
    from scipy import ndimage
    alpha = ndimage.binary_dilation(ids >= 0, iterations=2)
    rgba[..., 3] = np.where(alpha, 255, 0)
    Image.fromarray(rgba, "RGBA").save(POSTER / "tristar_render.png", dpi=(300, 300))
    return dict(file=out.name, seconds=round(time.time() - t0, 1),
                view=dict(az=OLD_VIEW[0], el=OLD_VIEW[1], dir=list(FIRST_DIR)), labels=placed,
                missing=[k for k in keys if k not in anc], name_px=NAME_PX, descriptions=False,
                margin_px=LABEL_MARGIN, close_up=dict(info, file="solenoid_detail.png", on_figure=False))


# --------------------------------------------------------------------------- #
# figure 2: one module, its leg and the base, exploded
# --------------------------------------------------------------------------- #
# (name, quantity in the station, where it comes from)
EXPLODED_LABELS = [
    ("auger", "Auger", "x3, reused from today's doser"),
    ("cap", "Auger cap", "x3, reused"),
    ("bracket", "Rear bracket", "x3, reused"),
    ("tap", "Tap bracket (#203)", "x3, new"),
    ("solenoid", "Solenoid, Adafruit 412", "x3, reused"),
    ("stepper", "Stepper motor, NEMA 11", "x3, reused"),
    ("pinion", "Drive pinion, 20T", "x3, reused"),
    ("plate", "Mounting plate", "x3, today's without its gears"),
    ("cb_screw", "M3 x 10 screws and nuts", "x6, hold the clevis block"),
    ("clevis", "Clevis block", "x3, new"),
    ("clevis_pin", "M4 x 20 screw and nyloc nut", "x3, the actuator's top pin"),
    ("hinge_screw", "M5 x 25 hinge screws", "x6"),
    ("base", "Tri-star base", "x1, new"),
    ("leg_screw", "M4 x 25 countersunk screws, nuts", "x12, hold the legs"),
    ("rod", "Actuator rod", "part of the P16-200"),
    ("housing", "Linear actuator, Actuonix P16-200", "x3, bought"),
    ("rear_pin", "#8-32 screw and lock nut", "x3, ship with the P16"),
    ("ubracket", "U-bracket", "x3, ships with the P16"),
    ("ub_screw", "M3 x 12 screw and nut", "x3, hold the U-bracket"),
    ("leg", "Leg head", "x3, new"),
    ("height_pin", "M5 x 40 bolt, wing nut", "x3, set the height"),
    ("tube", "Leg tube, 20 x 20 aluminium", "x3, bought"),
    ("foot_screw", "M4 x 35 screw, nyloc nut", "x3, hold the feet"),
    ("foot", "Foot", "x3, new"),
]


def rot_x(phi, about=(0.0, 0.0, 0.0)):
    c, s = math.cos(phi), math.sin(phi)
    R = np.eye(4)
    R[1:3, 1:3] = [[c, -s], [s, c]]
    T = np.eye(4)
    T[:3, 3] = about
    Ti = np.eye(4)
    Ti[:3, 3] = -np.asarray(about, float)
    return T @ R @ Ti


def rot_about(axis, angle, point):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    R3 = np.eye(3) + math.sin(angle) * K + (1 - math.cos(angle)) * K @ K
    M = np.eye(4)
    M[:3, :3] = R3
    M[:3, 3] = np.asarray(point, float) - R3 @ np.asarray(point, float)
    return M


def module_frame(m):
    """module -> world: origin on the hinge axis at the module's centre line; X along the hinge, Y outward, Z up."""
    cp = np.asarray(m["clevis_pin"], float)
    u = cp[:2] / np.linalg.norm(cp[:2])
    F = np.eye(4)
    F[:3, 0], F[:3, 1], F[:3, 2] = (u[1], -u[0], 0.0), (u[0], u[1], 0.0), (0.0, 0.0, 1.0)
    F[:3, 3] = (32.0 * u[0], 32.0 * u[1], 37.25)
    return F


LIFT, LEG, UB, TUBE, FOOT = 150.0, -105.0, 40.0, 120.0, 75.0    # explode distances (mm)


def exploded_parts(parts, mods, k=0):
    """Module k with its leg and the base, in the module frame, at 0 deg tilt, then pulled apart."""
    import render_actuators as RA
    F = module_frame(mods[k])
    Fi = np.linalg.inv(F)
    sel = [dict(p, M=Fi @ p["M"]) for p in parts if p.get("module") == k or p["key"] == "base"]
    plate = next(p for p in sel if p["key"] == "plate")
    n = plate["M"][:3, 2]
    phi = math.atan2(n[1], n[2])
    Ru = rot_x(phi)                                          # untilt: about the hinge axis (the module X axis)
    for p in sel:
        if p["key"] in TILTS:
            p["M"] = Ru @ p["M"]
    # the actuator follows: housing turns about its rear pin onto the new clevis pin; the rod slides
    rear = Fi @ np.r_[mods[k]["rear_pin"], 1.0]
    cp0 = Ru @ Fi @ np.r_[mods[k]["clevis_pin"], 1.0]
    a = (cp0 - rear)[:3]
    L0 = float(np.linalg.norm(a))
    a /= L0
    hs = next(p for p in sel if p["key"] == "housing")
    z_old = hs["M"][:3, 2]
    xa = hs["M"][:3, 0]
    ang = math.atan2(float(np.cross(z_old, a) @ xa), float(z_old @ a))
    Rp = rot_about(xa, ang, rear[:3])
    hs["M"] = Rp @ hs["M"]
    rod = next(p for p in sel if p["key"] == "rod")
    Tz = np.eye(4)
    Tz[2, 3] = L0 - RA.CLOSED
    rod["M"] = hs["M"] @ Tz
    # explode offsets, module frame (X along the hinge, Y outward, Z up).  Each part moves with what it is fixed to
    # (GROUP) and then by its own amount; screws and nuts back out along their own axes (FASTENER).
    cen = {id(p): RA.world_mesh(p).bounds.mean(axis=0) for p in sel}
    sol_x = float(np.mean([cen[id(p)][0] for p in sel if p["key"] == "solenoid"]))
    G = dict(base=(0, 0, 0), plate=(0, 0, LIFT), clevis=(0, 0, LIFT - 62), leg=(0, 0, LEG),
             tube=(0, 0, LEG - TUBE), foot=(0, 0, LEG - TUBE - FOOT), ub=(0, 0, LEG + UB))
    G = {k: np.asarray(v, float) for k, v in G.items()}
    G["housing"] = G["ub"] + 28 * a
    G["rod"] = G["housing"] + 50 * a
    OWN = {   # key: (group, extra offset)
        "base": ("base", (0, 0, 0)), "plate": ("plate", (0, 0, 0)),
        "bracket": ("plate", (0, 0, 70)), "tap": ("plate", (0, 0, 70)),
        "solenoid": ("plate", (np.sign(sol_x) * 65, 0, 70)), "plunger": ("plate", (np.sign(sol_x) * 65, 0, 70)),
        "auger": ("plate", (0, 0, 150)), "cap": ("plate", (0, 75, 150)),
        "stepper": ("plate", (0, 75, 0)), "pinion": ("plate", (0, -35, 0)),
        "clevis": ("clevis", (0, 0, 0)), "housing": ("housing", (0, 0, 0)), "rod": ("rod", (0, 0, 0)),
        "leg": ("leg", (0, 0, 0)), "tube": ("tube", (0, 0, 0)), "foot": ("foot", (0, 0, 0)),
        "ubracket": ("ub", (0, 0, 0)),
    }
    FASTENER = {   # key: (group, distance along the part's own z; negative: along -z)
        "cb_screw": ("plate", 38), "cb_nut": ("clevis", -26), "clevis_pin": ("clevis", -40),
        "clevis_nut": ("clevis", 40), "hinge_screw": ("base", 70), "leg_screw": ("base", 62),
        "leg_nut": ("leg", -30), "height_pin": ("leg", 70), "wing_nut": ("leg", 55), "foot_screw": ("foot", 45),
        "foot_nut": ("foot", 40), "ub_screw": ("ub", 42), "ub_nut": ("leg", -30), "rear_pin": ("ub", -42),
        "rear_nut": ("ub", 42),
    }
    off = {}
    for p in sel:
        key = p["key"]
        if key in FASTENER:
            grp, dist = FASTENER[key]
            v = G[grp] + dist * p["M"][:3, 2]
        else:
            grp, extra = OWN[key]
            v = G[grp] + np.asarray(extra, float)
        T = np.eye(4)
        T[:3, 3] = v
        p["M"] = T @ p["M"]
        off.setdefault(key, np.round(v, 1).tolist())
    return sel, dict(module=k, untilt_deg=round(math.degrees(phi), 2), hole_to_hole_at_0=round(L0, 2),
                     rod_out_at_0=round(L0 - RA.CLOSED, 2), offsets_mm=off)


EXPLODED_CAM = dict(focal=(0.0, 150.0, -200.0), dir=(0.80, -0.38, 0.55), dist=3000.0, angle=17.0)


def fig_exploded(parts, mods, defn=None, size=(2000, 2600)):
    t0 = time.time()
    sel, info = exploded_parts(parts, mods)
    cam = fit_camera(sel, EXPLODED_CAM, size, frac=0.95)
    img, Mp = render(sel, cam, size)
    ids = id_image(sel, cam, size)
    keys = [k for k, _, _ in EXPLODED_LABELS]
    anc = anchors(ids, sel, keys)
    labels = [(k, (n, s)) for k, n, s in EXPLODED_LABELS]
    out = POSTER / "tristar_exploded.png"
    placed = callouts(img, anc, labels, margin=900, out=out, name_px=50, sub_px=38)
    return dict(file=out.name, seconds=round(time.time() - t0, 1), labels=placed,
                missing=[k for k in keys if k not in anc], **info)


# --------------------------------------------------------------------------- #
# figure 3: cost
# --------------------------------------------------------------------------- #
# Single-unit USD.  Electronics prices are the repo's bill of materials (branch
# copilot/vertical-cloud-labpowder-doser-114-bill-of-materia, BILL-OF-MATERIALS.md 2 and 5), the same sources
# behind today's doser's $200; the actuator and its board were looked up on 1 Dec 2026.
BOM = [  # (item, qty per station, unit USD, source)
    ("Actuonix P16-200-22-12-P linear actuator", 3, 111.77,
     "RobotShop, 1 Dec 2026 (tariffs included); U-bracket and #8-32 screw ship with it"),
    ("Actuonix LAC actuator control board", 3, 50.00, "DigiKey, 1 Dec 2026"),
    ("NEMA 11 stepper 11HS18-0674S", 3, 14.00, "BOM: StepperOnline, $13-15"),
    ("Pololu Tic T500 stepper controller", 3, 32.95, "BOM: Pololu #3135"),
    ("Pololu #3776 shunt regulator", 3, 14.95, "BOM: required per channel"),
    ("Adafruit 412 solenoid", 3, 7.50, "BOM"),
    ("Adafruit DRV8871 solenoid driver", 3, 7.50, "BOM: Adafruit #3190"),
    ("Raspberry Pi Pico W", 1, 6.00, "BOM"),
    ("Mean Well GST60A12-P1J 12 V supply, cord and pigtail", 1, 26.10, "BOM: $18.60 + $5 + $2.50"),
    ("Pololu D24V22F5 5 V regulator", 1, 18.95, "BOM: Pololu #2858"),
    ("Waveshare Pico-2CH-RS232 (balance link)", 1, 8.95, "BOM"),
    ("Breadboard, wires, capacitors", 1, 10.00, "BOM: about $10"),
    ("20 x 20 x 1.5 mm aluminium tube, 3 x 280 mm", 1, 15.00, "estimate"),
    ("Screws, nuts, pins", 1, 15.00, "estimate: about 90 pieces, M3-M5"),
]
# printed parts (Ethan's Onshape parts, 1 Dec 2026): solid volume (cm3) and number in the station
PRINTED = {"base": (232.48, 1), "leg": (741.12, 3), "foot": (28.84, 3), "plate": (59.68, 3), "auger": (53.19, 3),
           "cap": (4.33, 3), "bracket": (10.77, 3), "tap": (26.93, 3), "pinion": (3.16, 3), "clevis": (3.85, 3)}
PLA = dict(density_g_cm3=1.24, fill=0.60, usd_per_kg=20.0)      # fill: as stands.py (printed parts at 60 % of solid)
BALANCE_USD = 1500                                             # as on the last poster ("+ $1500 (scale)")
TODAY_USD = 200                                                # today's doser, as on the last poster
COMMERCIAL = ("Mettler Toledo Quantos", 75000, "the last poster's figure; paper/background/01 puts a standalone "
              "Quantos at $30k-50k, and an integrated CHRONECT above $100k")


def cost_table(parts=None):
    vols = dict(PRINTED)
    if parts is not None:                     # re-measure from the meshes when the model is loaded
        for key in vols:
            ps = [p for p in parts if p["key"] == key]
            if ps:
                vols[key] = (round(float(ps[0]["mesh"].volume) / 1000.0, 2), len(ps))
    solid = sum(v * n for v, n in vols.values())
    grams = solid * PLA["density_g_cm3"] * PLA["fill"]
    rows = [dict(item=i, qty=q, unit_usd=u, usd=round(q * u, 2), source=s) for i, q, u, s in BOM]
    rows.append(dict(item="PLA for the printed parts", qty=round(grams), unit_usd=PLA["usd_per_kg"] / 1000,
                     usd=round(grams * PLA["usd_per_kg"] / 1000, 2),
                     source=f"{solid:.0f} cm3 solid x {PLA['fill']:.0%} x {PLA['density_g_cm3']} g/cm3, "
                            f"${PLA['usd_per_kg']:.0f}/kg"))
    total = round(sum(r["usd"] for r in rows), 2)
    groups = {
        "actuators and their boards": sum(r["usd"] for r in rows if r["item"].startswith("Actuonix")),
        "augers' motors, drivers, solenoids": sum(r["usd"] for r in rows if r["qty"] == 3 and not
                                                  r["item"].startswith("Actuonix")),
        "controller, power, balance link": sum(r["usd"] for r in rows[7:12]),
        "printed parts, tube, hardware": sum(r["usd"] for r in rows[12:]),
    }
    return dict(rows=rows, total_usd=total, groups={k: round(v, 2) for k, v in groups.items()},
                printed_volume_cm3={k: v for k, v in vols.items()}, printed_grams=round(grams))


def fig_cost(parts=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import FancyBboxPatch, Rectangle
    for b in (False, True):
        font_manager.fontManager.addfont(font_path(b))
    fam = font_manager.FontProperties(fname=font_path()).get_name()
    plt.rcParams.update({"font.family": fam, "font.size": 15, "text.parse_math": False})
    ct = cost_table(parts)
    tri = round(ct["total_usd"], -1)
    INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
    ACCENT, GREY, LIGHT, DARK = "#6a4ce2", "#9aa0a8", "#d3d6db", "#7a8089"
    fig = plt.figure(figsize=(11, 6.4), dpi=300)
    gs = fig.add_gridspec(2, 1, height_ratios=[3.0, 2.2], hspace=0.62, left=0.25, right=0.95, top=0.86, bottom=0.13)
    ax1, ax2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])

    def bar(ax, y, x0, x1, color, h, round_end=True):
        r = min(h * 0.18, (x1 - x0) / 2) if round_end else 0
        ax.add_patch(FancyBboxPatch((x0, y - h / 2), x1 - x0, h, boxstyle="square,pad=0", fc=color, ec="none"))

    def style(ax, xmax, ticks, fmt):
        ax.set_xlim(0, xmax)
        ax.set_xticks(ticks)
        ax.set_xticklabels([fmt(t) for t in ticks], color=INK2, fontsize=13)
        ax.tick_params(axis="x", length=0, pad=6)
        ax.tick_params(axis="y", length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)

    # panel A: everything on one linear scale
    rows = [(COMMERCIAL[0], COMMERCIAL[1], DARK, "balance included"),
            ("Today's doser, 1 auger", TODAY_USD + BALANCE_USD, GREY, f"${TODAY_USD:,} + ${BALANCE_USD:,} balance"),
            ("Tri-star, 3 augers (estimate)", tri + BALANCE_USD, ACCENT, f"${tri:,.0f} + ${BALANCE_USD:,} balance")]
    h = 0.52
    for i, (name, v, col, note) in enumerate(rows):
        y = len(rows) - 1 - i
        bar(ax1, y, 0, v, col, h)
        ax1.text(v + 900, y + 0.02, f"${v:,.0f}", va="center", ha="left", fontsize=19, fontweight="bold", color=INK)
        ax1.text(v + 900, y - 0.36, note, va="center", ha="left", fontsize=12.5, color=INK2)
    ax1.set_ylim(-0.75, len(rows) - 0.35)
    ax1.set_yticks(range(len(rows)))
    ax1.set_yticklabels([r[0] for r in rows][::-1], fontsize=16, color=INK)
    style(ax1, 90000, [0, 20000, 40000, 60000, 80000], lambda t: "$0" if t == 0 else f"${t / 1000:.0f}k")
    ax1.set_title("All three on one scale", loc="left", fontsize=15, color=INK2, pad=8)

    # panel B: our two, zoomed in, parts and balance
    zrows = [("Today's doser, 1 auger", TODAY_USD, GREY), ("Tri-star, 3 augers (estimate)", tri, ACCENT)]
    for i, (name, v, col) in enumerate(zrows):
        y = len(zrows) - 1 - i
        bar(ax2, y, 0, v, col, h)
        bar(ax2, y, v + 12, v + 12 + BALANCE_USD, LIGHT, h)         # 2 px-like surface gap between the segments
        ax2.text(v / 2, y, f"${v:,.0f}" if v > 300 else "", va="center", ha="center", fontsize=14,
                 color="white", fontweight="bold")
        if v <= 300:
            ax2.text(v + 30, y + h / 2 + 0.08, f"parts ${v:,.0f}", va="bottom", ha="left", fontsize=12.5, color=INK2)
        ax2.text(v + 12 + BALANCE_USD / 2, y, f"balance ${BALANCE_USD:,}", va="center", ha="center", fontsize=13,
                 color=INK)
        ax2.text(v + 12 + BALANCE_USD + 40, y, f"${v + BALANCE_USD:,.0f}", va="center", ha="left", fontsize=16,
                 fontweight="bold", color=INK)
    ax2.set_ylim(-0.6, len(zrows) - 0.4)
    ax2.set_yticks(range(len(zrows)))
    ax2.set_yticklabels([r[0] for r in zrows][::-1], fontsize=16, color=INK)
    style(ax2, 2800, [0, 500, 1000, 1500, 2000, 2500], lambda t: f"${t:,.0f}")
    ax2.set_title("Zoomed in: our two dosers, parts and balance", loc="left", fontsize=15, color=INK2, pad=8)

    ratio = COMMERCIAL[1] / (tri + BALANCE_USD)
    fig.text(0.02, 0.95, f"Three powders for about 1/{ratio:.0f} of the price of a commercial doser", fontsize=21,
             fontweight="bold", color=INK, va="center")
    g = ct["groups"]
    fig.text(0.02, 0.04, f"Tri-star parts: actuators and their boards ${g['actuators and their boards']:,.0f}, "
             f"auger motors, drivers and solenoids ${g[chr(97) + 'ugers' + chr(39) + ' motors, drivers, solenoids']:,.0f}, "
             f"controller and power ${g['controller, power, balance link']:,.0f}, prints, tube and hardware "
             f"${g['printed parts, tube, hardware']:,.0f}.\nThe commercial price, today's doser and the balance are the "
             f"last poster's figures.", fontsize=11, color=INK2, va="center", linespacing=1.4)
    out = POSTER / "cost_comparison.png"
    fig.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    res = dict(file=out.name, commercial=dict(name=COMMERCIAL[0], usd=COMMERCIAL[1], note=COMMERCIAL[2]),
               today=dict(parts_usd=TODAY_USD, balance_usd=BALANCE_USD, source="the last poster"),
               tristar=dict(parts_usd=tri, balance_usd=BALANCE_USD, **ct), ratio=round(ratio, 1))
    (POSTER / "cost.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="refresh poster/assembly_definition.json from Onshape")
    ap.add_argument("--cost-only", action="store_true")
    ap.add_argument("--only", choices=["labeled", "exploded", "cost"], help="make just one figure")
    ap.add_argument("--views", action="store_true", help="also compare camera angles (poster/view_study.json, "
                    "poster/view_options.png; about 1 min)")
    a = ap.parse_args()
    POSTER.mkdir(exist_ok=True)
    res = {}
    if not a.cost_only and a.only in (None, "labeled", "exploded"):
        defn = definition(a.fetch)
        parts, mods, stats, fits = station(defn)
        plate = next(p for p in parts if p["key"] == "plate")
        res["model"] = dict(parts=len(parts), plates_tilt_deg=round(math.degrees(math.acos(float(plate["M"][2, 2]))), 2),
                            onshape_stl_exports=stats["exports"], http_requests=stats["http_requests"],
                            solenoid_fit=fits)
        if a.views:
            st = view_study(parts)
            res["views"] = dict({k: v for k, v in st.items() if k != "rows"}, sheet=view_sheet(parts, st))
        if a.only in (None, "labeled"):
            res["labeled"] = fig_labeled(parts)
        if a.only in (None, "exploded"):
            res["exploded"] = fig_exploded(parts, mods, defn)
        if a.only is None:
            res["cost"] = fig_cost(parts)
    if a.cost_only or a.only == "cost":
        res["cost"] = fig_cost()
    fj = POSTER / "figures.json"
    if (a.only or a.cost_only) and fj.exists():     # keep the other figures' records
        res = dict(json.loads(fj.read_text()), **res)
    fj.write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(json.dumps({k: (v if k != "cost" else v.get("tristar", {}).get("total_usd")) for k, v in res.items()},
                     indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
