"""Design-review media for the tri-auger doser (issue #228, 4 Dec 2026).

Sterling asked (#228) for an exploded render, a bill of materials and animated visualizations for the tri-auger
design review, plus a narrated video everyone can watch beforehand.  This script makes the CAD media:

  media/station_now.png            the station as Ethan's Onshape assembly has it on 4 Dec (plates at 19.1 deg)
  media/exploded_station.png       every part of all three modules, the base and the legs, pulled apart, labelled
  media/exploded_status.png        the same view, coloured by where each part comes from (new print, modified
                                   print, reused print, bought), with a legend
  media/explode.mp4                the station turns, its plates tilt back to 0 deg, it comes apart, turns, and goes
                                   back together (1920 x 1080, 24 fps)
  model.json                       what was drawn: every part key and its count (bom.py reads this), the pose, the
                                   API calls, and the printed parts' volumes against those of 1 Dec

Where the model comes from: poster_figures.station(), unchanged, on Ethan's Onshape assembly as it is on 4 Dec
(assembly_definition_2026-12-04.json, 1 API call).  Ethan's 14 parts are exported as STL by
render_actuators.export_stl (28 requests, cached in /tmp/render_cache).  Actuonix's P16-200 comes from
p16_actuonix.py (run it once; its STEP isn't committed).  The pieces pulled apart, and how far, are
poster_figures.exploded_parts()'s, done for all three modules here, with each module also moved outward.

    xvfb-run -a python review_media.py              # stills and the animation (about 15 min on 4 cores)
    xvfb-run -a python review_media.py --stills     # just the PNGs (about 2 min)
    xvfb-run -a python review_media.py --frames 48  # a short test animation
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import poster_figures as PF      # noqa: E402
import render_actuators as RA    # noqa: E402

DEFN = HERE / "assembly_definition_2026-12-04.json"
MEDIA = HERE / "media"
FPS = 24
VIDEO = (1920, 1080)

# where each part comes from (the labels of poster_figures.EXPLODED_LABELS, grouped)
STATUS = {
    "new": ("New print", (0.17, 0.55, 0.82), ["base", "leg", "foot", "clevis", "tap"]),
    "modified": ("Modified print (today's plate, no gears)", (0.93, 0.62, 0.20), ["plate"]),
    "reused": ("Reused design from today's doser", (0.66, 0.69, 0.73),
               ["auger", "cap", "bracket", "pinion", "stepper", "solenoid", "plunger"]),
    "bought": ("Bought: actuators, tube, hardware", (0.30, 0.30, 0.33),
               ["housing", "rod", "ubracket", "tube", "clevis_pin", "clevis_nut", "cb_screw", "cb_nut", "hinge_screw",
                "leg_screw", "leg_nut", "height_pin", "wing_nut", "foot_screw", "foot_nut", "ub_screw", "ub_nut",
                "rear_pin", "rear_nut"]),
}
STATUS_OF = {k: s for s, (_, _, keys) in STATUS.items() for k in keys}

# the explode of poster_figures.exploded_parts (1 Dec), module frame: X along the hinge, Y outward, Z up
LIFT, LEG, UB, TUBE, FOOT = PF.LIFT, PF.LEG, PF.UB, PF.TUBE, PF.FOOT
OUTWARD = 150.0                     # mm: each module also moves out from the beaker axis, so the three don't overlap
OWN = {
    "plate": ("plate", (0, 0, 0)), "bracket": ("plate", (0, 0, 70)), "tap": ("plate", (0, 0, 70)),
    "solenoid": ("plate", "sol"), "plunger": ("plate", "sol"),
    "auger": ("plate", (0, 0, 150)), "cap": ("plate", (0, 75, 150)),
    "stepper": ("plate", (0, 75, 0)), "pinion": ("plate", (0, -35, 0)),
    "clevis": ("clevis", (0, 0, 0)), "housing": ("housing", (0, 0, 0)), "rod": ("rod", (0, 0, 0)),
    "leg": ("leg", (0, 0, 0)), "tube": ("tube", (0, 0, 0)), "foot": ("foot", (0, 0, 0)), "ubracket": ("ub", (0, 0, 0)),
}
FASTENER = {
    "cb_screw": ("plate", 38), "cb_nut": ("clevis", -26), "clevis_pin": ("clevis", -40), "clevis_nut": ("clevis", 40),
    "hinge_screw": ("base", 70), "leg_screw": ("base", 62), "leg_nut": ("leg", -30), "height_pin": ("leg", 70),
    "wing_nut": ("leg", 55), "foot_screw": ("foot", 45), "foot_nut": ("foot", 40), "ub_screw": ("ub", 42),
    "ub_nut": ("leg", -30), "rear_pin": ("ub", -42), "rear_nut": ("ub", 42),
}
# order the pieces come apart in the animation (0 first)
STAGE = {**{k: 0 for k in FASTENER}, **{k: 1 for k in ("auger", "cap", "stepper", "pinion", "solenoid", "plunger",
                                                        "bracket", "tap")},
         **{k: 2 for k in ("plate", "clevis", "housing", "rod", "ubracket")}, **{k: 3 for k in ("leg", "tube", "foot")}}


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def translate(v):
    T = np.eye(4)
    T[:3, 3] = v
    return T


# --------------------------------------------------------------------------- #
# the model
# --------------------------------------------------------------------------- #
def load():
    defn = json.loads(DEFN.read_text())
    parts, mods, stats, fits = PF.station(defn)
    return defn, parts, mods, stats, fits


class Module:
    """One module in its own frame, ready to be posed at any tilt and pulled apart by any fraction."""

    def __init__(self, parts, mods, k):
        self.k = k
        self.F = PF.module_frame(mods[k])
        Fi = np.linalg.inv(self.F)
        self.parts = [dict(p, M0=Fi @ p["M"]) for p in parts if p.get("module") == k]
        plate = next(p for p in self.parts if p["key"] == "plate")
        n = plate["M0"][:3, 2]
        self.phi = math.atan2(n[1], n[2])            # rot_x(phi) takes the plate back to 0 deg
        self.tilt_now = -math.degrees(self.phi)
        self.rear = (Fi @ np.r_[mods[k]["rear_pin"], 1.0])[:3]
        self.cp = (Fi @ np.r_[mods[k]["clevis_pin"], 1.0])[:3]
        # explode offsets, worked out at 0 deg as poster_figures.exploded_parts does
        pose0 = self.pose(0.0)
        a = self.actuator_axis(0.0)
        cen = {id(p): RA.world_mesh(dict(p, M=M)).bounds.mean(axis=0) for p, M in zip(self.parts, pose0)}
        sol_x = float(np.mean([cen[id(p)][0] for p in self.parts if p["key"] == "solenoid"]))
        G = dict(base=(0, 0, 0), plate=(0, 0, LIFT), clevis=(0, 0, LIFT - 62), leg=(0, 0, LEG),
                 tube=(0, 0, LEG - TUBE), foot=(0, 0, LEG - TUBE - FOOT), ub=(0, 0, LEG + UB))
        G = {key: np.asarray(v, float) for key, v in G.items()}
        G["housing"] = G["ub"] + 28 * a
        G["rod"] = G["housing"] + 50 * a
        self.off = []
        for p, M in zip(self.parts, pose0):
            key = p["key"]
            if key in FASTENER:
                grp, dist = FASTENER[key]
                v = G[grp] + dist * M[:3, 2]
            else:
                grp, extra = OWN[key]
                extra = (np.sign(sol_x) * 65, 0, 70) if extra == "sol" else extra
                v = G[grp] + np.asarray(extra, float)
            self.off.append(v)
        self.out = np.array([0.0, OUTWARD, 0.0])      # the whole module moves out with its plate

    def actuator_axis(self, theta):
        R = PF.rot_x(self.phi + math.radians(theta))
        cp = (R @ np.r_[self.cp, 1.0])[:3]
        a = cp - self.rear
        return a / np.linalg.norm(a)

    def pose(self, theta):
        """Module-frame matrices of every part with the plate at theta degrees (0: level)."""
        R = PF.rot_x(self.phi + math.radians(theta))
        out = [R @ p["M0"] if p["key"] in PF.TILTS else p["M0"].copy() for p in self.parts]
        cp = (R @ np.r_[self.cp, 1.0])[:3]
        a = cp - self.rear
        L = float(np.linalg.norm(a))
        a /= L
        ih = next(i for i, p in enumerate(self.parts) if p["key"] == "housing")
        ir = next(i for i, p in enumerate(self.parts) if p["key"] == "rod")
        H = self.parts[ih]["M0"]
        z_old, xa = H[:3, 2], H[:3, 0]
        ang = math.atan2(float(np.cross(z_old, a) @ xa), float(z_old @ a))
        out[ih] = PF.rot_about(xa, ang, self.rear) @ H
        out[ir] = out[ih] @ translate((0, 0, L - RA.CLOSED))
        self.rod_out = L - RA.CLOSED
        return out

    def world(self, theta, frac):
        """World-frame part dicts at tilt theta, pulled apart by frac (a number, or a function of the part key)."""
        res = []
        fo = frac("plate") if callable(frac) else frac
        for p, M, v in zip(self.parts, self.pose(theta), self.off):
            f = frac(p["key"]) if callable(frac) else frac
            res.append(dict(p, M=self.F @ translate(f * v + fo * self.out) @ M))
        return res


def scene(base, modules, theta, frac, colour=None):
    parts = [dict(base, M=base["M"])]
    for m in modules:
        parts += m.world(theta, frac)
    if colour:
        parts = [dict(p, color=colour(p["key"])) for p in parts]
    return parts


# --------------------------------------------------------------------------- #
# stills
# --------------------------------------------------------------------------- #
EX_DIR = PF.view_dir(-90.0, 32.0)          # module A behind the base, B and C to either side (picked from 8 views)


def status_colour(key):
    return STATUS[STATUS_OF.get(key, "new" if key == "base" else "bought")][1]


def still_now(parts):
    from PIL import Image, ImageDraw
    size = (2400, 2200)
    cam = PF.fit_camera(parts, dict(PF.STATION_CAM), size, frac=0.95)
    img, _ = PF.render(parts, cam, size)
    im = Image.new("RGB", (size[0], size[1] + 240), "white")
    im.paste(Image.fromarray(img), (0, 240))
    d = ImageDraw.Draw(im)
    d.text((60, 50), "The tri-auger station in Onshape, 4 Dec 2026", font=PF.pil_font(70, True), fill=(25, 25, 25))
    d.text((60, 140), "Ethan's assembly with all three P16-200s patterned; plates at 19.1°",
           font=PF.pil_font(48), fill=(100, 100, 100))
    out = MEDIA / "station_now.png"
    im.save(out, dpi=(300, 300))
    return dict(file=str(out.relative_to(HERE)), size=list(size))


def still_exploded(base, modules, coloured=False):
    from PIL import Image, ImageDraw
    sel = scene(base, modules, 0.0, 1.0, status_colour if coloured else None)
    size = (2600, 2600)
    cam = PF.fit_camera(sel, dict(focal=(0, 0, 0), dir=EX_DIR, dist=3000.0, angle=17.0), size, frac=0.95)
    img, _ = PF.render(sel, cam, size)
    out = MEDIA / ("exploded_status.png" if coloured else "exploded_station.png")
    if not coloured:
        ids = PF.id_image(sel, cam, size)
        keys = [k for k, _, _ in PF.EXPLODED_LABELS]
        anc = PF.anchors(ids, sel, keys)
        labels = [(k, (n, s)) for k, n, s in PF.EXPLODED_LABELS]
        placed = PF.callouts(img, anc, labels, margin=1000, out=out, name_px=54, sub_px=40,
                             title="Every part of the tri-auger station, pulled apart",
                             subtitle="All three modules at 0°, each moved out from the beaker axis; "
                                      "counts are for the whole station")
        return dict(file=str(out.relative_to(HERE)), labels=len(placed), missing=[k for k in keys if k not in anc])
    W, H = size
    canvas = Image.new("RGB", (W + 1000, H + 200), "white")
    canvas.paste(Image.fromarray(img), (0, 200))
    d = ImageDraw.Draw(canvas)
    d.text((60, 40), "Where each part comes from", font=PF.pil_font(80, True), fill=(25, 25, 25))
    y = 700
    for s, (name, col, keys) in STATUS.items():
        c = tuple(int(255 * v) for v in col)
        d.rounded_rectangle((W + 20, y, W + 120, y + 100), 16, fill=c)
        lines = name.split(" (") if "(" in name else [name]
        d.text((W + 150, y + 6), lines[0].split(":")[0], font=PF.pil_font(58, True), fill=(25, 25, 25))
        sub = ("(" + lines[1]) if len(lines) > 1 else (name.split(": ")[1] if ":" in name else "")
        if sub:
            d.text((W + 150, y + 76), sub, font=PF.pil_font(38), fill=(100, 100, 100))
        y += 260
    canvas.save(out, dpi=(300, 300))
    return dict(file=str(out.relative_to(HERE)))


# --------------------------------------------------------------------------- #
# animation
# --------------------------------------------------------------------------- #
# timeline (s): turn assembled at today's tilt, level the plates, come apart in stages, turn, go back together
T_TURN, T_LEVEL, T_APART, T_HOLD, T_BACK, T_END = 0.0, 3.0, 5.0, 11.0, 16.0, 21.0
CAPTIONS = [
    (T_TURN, T_LEVEL, "The station as it is in Onshape today: three modules on one base, plates at 19°"),
    (T_LEVEL, T_APART, "The actuators bring the plates back to level"),
    (T_APART, T_APART + 1.6, "Screws, nuts and pins back out"),
    (T_APART + 1.6, T_APART + 3.2, "Auger, cap, brackets, stepper, pinion and solenoid lift off each plate"),
    (T_APART + 3.2, T_HOLD, "Plates, clevis blocks and actuators, then the legs"),
    (T_HOLD, T_BACK, "One base, three identical modules, legs and actuators, and 84 screws, nuts and pins"),
    (T_BACK, T_END, "And back together"),
]


def timeline(t, tilt_now):
    """(theta, frac(key), azimuth, caption) at time t."""
    if t < T_LEVEL:
        theta = tilt_now
    elif t < T_APART:
        theta = tilt_now * (1 - ease((t - T_LEVEL) / (T_APART - T_LEVEL - 0.4)))
    else:
        theta = 0.0

    def frac(key):
        if t < T_APART:
            return 0.0
        if t < T_BACK:
            s0 = T_APART + 1.0 * STAGE.get(key, 1) * 0.8
            return ease((t - s0) / 1.4)
        return 1.0 - ease((t - T_BACK - 0.3) / 3.2)
    az = -100.0 + 170.0 * (t / T_END)
    cap = next((c for a, b, c in CAPTIONS if a <= t < b), "")
    return theta, frac, az, cap


def frame_image(img, caption, t):
    from PIL import Image, ImageDraw
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    W, H = im.size
    d.text((60, 44), "Tri-auger doser", font=PF.pil_font(46, True), fill=(25, 25, 25))
    d.text((60, 104), "exploded view, from the CAD", font=PF.pil_font(30), fill=(110, 110, 110))
    if caption:
        f = PF.pil_font(38)
        w = d.textlength(caption, font=f)
        d.rounded_rectangle(((W - w) / 2 - 28, H - 118, (W + w) / 2 + 28, H - 50), 14, fill=(245, 245, 245),
                            outline=(220, 220, 220))
        d.text((W / 2, H - 84), caption, font=f, fill=(30, 30, 30), anchor="mm")
    return im


def animate(base, modules, n_frames=None):
    from PIL import Image
    tilt_now = modules[0].tilt_now
    total = int(T_END * FPS) if n_frames is None else n_frames
    # one camera distance per azimuth for the fully apart station, and one for it together; blend by how apart it is
    def cam_for(az, frac_all, theta):
        d = PF.view_dir(az, 22.0)
        sel = scene(base, modules, theta, frac_all)
        return PF.fit_camera(sel, dict(focal=(0, 0, 0), dir=d, dist=3000.0, angle=17.0), VIDEO, frac=0.84)
    fdir = Path("/tmp/review_frames")
    fdir.mkdir(exist_ok=True)
    for f in fdir.glob("*.png"):
        f.unlink()
    # camera: fit at a few azimuths, apart and together, then interpolate
    az_keys = np.linspace(-100.0, 70.0, 7)
    fits = {}
    for az in az_keys:
        for state in (0, 1):
            c = cam_for(az, float(state), 0.0 if state else tilt_now)
            fits[(round(az, 3), state)] = (np.asarray(c["focal"]), c["dist"])
    t0 = time.time()
    for i in range(total):
        t = i / FPS * (T_END * FPS / total)
        theta, frac, az, caption = timeline(t, tilt_now)
        sel = scene(base, modules, theta, frac)
        spread = max(frac(k) for k in ("plate", "leg", "auger"))
        j = int(np.clip(np.searchsorted(az_keys, az) - 1, 0, len(az_keys) - 2))
        u = (az - az_keys[j]) / (az_keys[j + 1] - az_keys[j])
        foc, dist = [], []
        for state in (0, 1):
            f0, d0 = fits[(round(az_keys[j], 3), state)]
            f1, d1 = fits[(round(az_keys[j + 1], 3), state)]
            foc.append((1 - u) * f0 + u * f1)
            dist.append((1 - u) * d0 + u * d1)
        w = ease(spread)
        cam = dict(focal=tuple((1 - w) * foc[0] + w * foc[1]), dir=PF.view_dir(az, 22.0),
                   dist=(1 - w) * dist[0] + w * dist[1], angle=17.0)
        img, _ = PF.render(sel, cam, VIDEO, supersample=2)
        frame_image(img, caption, t).save(fdir / f"f{i:05d}.png")
        if i % 24 == 0:
            print(f"frame {i}/{total}  {time.time() - t0:.0f} s", flush=True)
    out = MEDIA / "explode.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fdir / "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "slow",
                    "-movflags", "+faststart", str(out)], check=True)
    # a small GIF for the PR description
    gif = MEDIA / "explode.gif"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-vf",
                    "fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer",
                    str(gif)], check=True)
    return dict(file=str(out.relative_to(HERE)), gif=str(gif.relative_to(HERE)), frames=total, fps=FPS,
                seconds=round(total / FPS, 2), render_seconds=round(time.time() - t0))


# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true", help="just the PNGs")
    ap.add_argument("--frames", type=int, help="render this many frames of the animation (a quick test)")
    a = ap.parse_args()
    MEDIA.mkdir(exist_ok=True)
    defn, parts, mods, stats, fits = load()
    base = next(p for p in parts if p["key"] == "base")
    modules = [Module(parts, mods, k) for k in range(3)]
    from collections import Counter
    counts = Counter(p["key"] for p in parts)
    # the printed parts' solid volumes now, against those of 1 Dec (poster_figures.PRINTED)
    vols = {}
    for key, (v1, n1) in PF.PRINTED.items():
        ps = [p for p in parts if p["key"] == key]
        vols[key] = dict(cm3_now=round(float(ps[0]["mesh"].volume) / 1000.0, 2), cm3_1dec=v1, count=len(ps),
                         count_1dec=n1)
    res = dict(
        assembly=str(DEFN.name), parts=len(parts), counts=dict(counts),
        tilt_deg=[round(m.tilt_now, 2) for m in modules],
        rod_out_now_mm=[round(m["rod_out"], 2) for m in mods],
        onshape=dict(stl_exports=stats["exports"], http_requests=stats["http_requests"],
                     note="0 when /tmp/render_cache is warm; plus 1 call for the assembly definition"),
        solenoid_fit_median_mm=[f["median_mm"] for f in fits], printed_volumes=vols,
        modules=[dict(k=m.k, outward=OUTWARD) for m in modules])
    res["station_now"] = still_now([p for p in parts])
    res["exploded"] = still_exploded(base, modules)
    res["exploded_status"] = still_exploded(base, modules, coloured=True)
    if not a.stills:
        res["animation"] = animate(base, modules, a.frames)
    (HERE / "model.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "printed_volumes"}, indent=1, default=str)[:3000])
    print(json.dumps(vols, indent=1))


if __name__ == "__main__":
    main()
