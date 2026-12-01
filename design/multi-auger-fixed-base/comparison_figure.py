"""Poster figure: a doser on the market, today's BYU VCL dispenser and the new 3-auger model (issue #204, 1 Dec 2026).

Ethan asked for one figure that compares the Mettler Toledo Quantos, "today's BYU VCL dispenser, 1 auger" and "the
new 3 auger model": an image of each (the new model is a render), their cost, and their efficiency, i.e. that the
new model doesn't need its augers swapped by hand between powders the way the 1-auger dispenser does.

    python comparison_figure.py            # poster/doser_comparison.png (300 dpi) and poster/comparison.json

Where everything comes from:
  * Quantos photo: the image on the last poster (docs/poster/powder-doser-poster.pdf), read out of the PDF here.
    It is Mettler Toledo's product photo, so it isn't committed on its own.
  * Today's dispenser: a frame (17 s) of the 30 Sep 2026 Al 4047 dosing video (#174's slide video,
    docs/videos/2026-09-30-al4047-claude-dose/al4047_claude_dose_slide.mp4 at ed26df4), the phone camera on the
    bench, with the filled auger fitted over the A&D balance.  The crop is committed as poster/photo_today_1auger.jpg,
    so the figure rebuilds without the video; --photo-from-video re-cuts it.
  * New model: poster/tristar_render.png from poster_figures.py (Ethan's Onshape assembly as of 1 Dec, unlabelled).
  * Prices: poster/cost.json (the Quantos and today's doser are the last poster's figures; the new model's parts are
    poster_figures.py's bill of materials; the same $1,500 balance for both BYU VCL dosers).
  * Efficiency: counted, not measured.  One powder head (Quantos) or auger (today's) is on the balance at a time, so a
    3-powder blend needs at least 2 swaps by hand; the new model keeps all three augers loaded.  Hands-on steps for
    10 three-powder blends = 10 vessels put on the balance + the swaps.
"""
from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
POSTER = HERE / "poster"
OUT = POSTER / "doser_comparison.png"
LAST_POSTER = REPO / "docs" / "poster" / "powder-doser-poster.pdf"
QUANTOS_BBOX = (165, 1254, 403, 1733)          # where the Quantos photo sits on the last poster (PDF points)
PHOTO_TODAY = POSTER / "photo_today_1auger.jpg"
VIDEO = dict(commit="ed26df4", path="docs/videos/2026-09-30-al4047-claude-dose/al4047_claude_dose_slide.mp4",
             t_s=17.0, crop=(0, 390, 870, 1080))   # left panel: the phone camera on the bench
RENDER_NEW = POSTER / "tristar_render.png"
FONT_DIR = Path("/tmp/fonts")
CARLITO = "https://raw.githubusercontent.com/google/fonts/main/ofl/carlito/"   # OFL; metric clone of Calibri

# the cost chart's colours (poster_figures.fig_cost), so the poster's figures read as one set
INK, INK2, INK3, GRID = "#191919", "#5c5c5c", "#8a8a8a", "#e3e3e3"
ACCENT, GREY, DARK, LIGHT = "#6a4ce2", "#9aa0a8", "#7a8089", "#d3d6db"

NAMES = ["Mettler Toledo Quantos", "Today's BYU VCL dispenser, 1 auger", "New 3-auger model"]
BLENDS = 10                                       # three-powder blends, for the hands-on row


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


# --------------------------------------------------------------------------- #
# images
# --------------------------------------------------------------------------- #
def quantos_photo():
    """The Quantos photo on the last poster: the image drawn at QUANTOS_BBOX."""
    import pymupdf
    from PIL import Image
    doc = pymupdf.open(LAST_POSTER)
    page = doc[0]
    best = None
    for info in page.get_image_info(xrefs=True):
        b = info["bbox"]
        err = sum(abs(a - c) for a, c in zip(b, QUANTOS_BBOX))
        if best is None or err < best[0]:
            best = (err, info["xref"])
    pix = pymupdf.Pixmap(doc, best[1])
    if pix.alpha or pix.n > 4:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"), best


def photo_from_video():
    """Cut today's dispenser out of the 30 Sep dosing video and save the crop."""
    import imageio_ffmpeg
    from PIL import Image
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    tmp = Path("/tmp/comparison_video.mp4")
    blob = subprocess.run(["git", "-C", str(REPO), "show", f"{VIDEO['commit']}:{VIDEO['path']}"],
                          capture_output=True)
    if blob.returncode == 0 and blob.stdout:
        tmp.write_bytes(blob.stdout)
    else:                                                     # shallow clone: fetch the pinned file
        url = (f"https://github.com/vertical-cloud-lab/powder-doser/raw/{VIDEO['commit']}/{VIDEO['path']}")
        urllib.request.urlretrieve(url, tmp)
    frame = Path("/tmp/comparison_frame.png")
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-ss", str(VIDEO["t_s"]), "-i", str(tmp),
                    "-frames:v", "1", str(frame)], check=True)
    im = Image.open(frame).convert("RGB").crop(VIDEO["crop"])
    im.save(PHOTO_TODAY, quality=93)
    return im


def render_new():
    from PIL import Image
    im = Image.open(RENDER_NEW).convert("RGBA")
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.nonzero(a > 8)
    pad = 20
    im = im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width),
                  min(ys.max() + pad, im.height)))
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


# --------------------------------------------------------------------------- #
# the figure
# --------------------------------------------------------------------------- #
def figure(photos, cost):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import FancyBboxPatch, Rectangle
    from matplotlib.transforms import Affine2D
    for b in (False, True):
        font_manager.fontManager.addfont(font_path(b))
    fam = font_manager.FontProperties(fname=font_path()).get_name()
    plt.rcParams.update({"font.family": fam, "text.parse_math": False})

    W, H = 14.0, 11.25                             # inches
    fig = plt.figure(figsize=(W, H), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)                              # y measured down from the top, in inches
    ax.axis("off")

    LABEL_W, RIGHT = 2.75, 0.25
    COL_W = (W - LABEL_W - RIGHT) / 3
    cx = [LABEL_W + COL_W * (i + 0.5) for i in range(3)]
    colour = [DARK, GREY, ACCENT]
    BAR_W = COL_W - 0.75                           # the bar tracks' length inside each column

    def text(x, y, s, size, color=INK, bold=False, ha="left", va="baseline", **kw):
        return ax.text(x, y, s, fontsize=size, color=color, fontweight="bold" if bold else "normal", ha=ha, va=va,
                       **kw)

    def bar(x0, y, length, h, color, round_left=True, round_right=True):
        """A thin bar from x0, centred on y; small rounding on its data end (and its base when asked)."""
        if length <= 0:
            return
        r = min(0.035, length / 2, h / 2)
        ax.add_patch(FancyBboxPatch((x0 + r, y - h / 2 + r), max(length - 2 * r, 1e-4), h - 2 * r,
                                    boxstyle=f"round,pad={r}", fc=color, ec="none", lw=0))
        if not round_left:                         # square the baseline end
            ax.add_patch(Rectangle((x0, y - h / 2), min(r * 2, length), h, fc=color, ec="none", lw=0))

    # ---- title -------------------------------------------------------------------------------------------- #
    tri_total = cost["tristar"]["parts_usd"] + cost["tristar"]["balance_usd"]
    today_total = cost["today"]["parts_usd"] + cost["today"]["balance_usd"]
    q_usd = cost["commercial"]["usd"]
    ratio = q_usd / tri_total
    text(0.35, 0.62, "Three powders, no auger swaps", 30, bold=True)
    text(0.35, 1.02, f"The new 3-auger model: a third of the hands-on steps for 3-powder blends, at about "
                     f"1/{ratio:.0f} the price of a doser on the market", 15.5, color=INK2)

    # ---- images ------------------------------------------------------------------------------------------- #
    IMG_TOP, IMG_H = 1.4, 3.3
    for i, im in enumerate(photos):
        box_w, box_h = COL_W - 0.3, IMG_H
        ar = im.width / im.height
        w, h = (box_w, box_w / ar) if ar > box_w / box_h else (box_h * ar, box_h)
        x0, y0 = cx[i] - w / 2, IMG_TOP + (box_h - h) / 2
        ax.imshow(np.asarray(im), extent=(x0, x0 + w, y0 + h, y0), interpolation="lanczos", zorder=2)
        tag = ["photo: Mettler Toledo", "photo: 30 Sep 2026, dosing Al 4047", "render"][i]
        text(cx[i] + box_w / 2 - 0.05, IMG_TOP + box_h + 0.16, tag, 9.5, color=INK3, ha="right", zorder=3)

    # names and what each one is
    NAME_Y = IMG_TOP + IMG_H + 0.62
    subs = ["on the market: an automatic balance with a dosing head", "3D printed, tilts, turns and taps one auger",
            "three of today's augers on one fixed base"]
    for i in range(3):
        text(cx[i], NAME_Y, NAMES[i], 16.5, bold=True, ha="center")
        text(cx[i], NAME_Y + 0.3, subs[i], 11.5, color=INK2, ha="center")
        ax.add_patch(Rectangle((cx[i] - 0.45, NAME_Y + 0.42), 0.9, 0.045, fc=colour[i], ec="none"))

    # ---- rows --------------------------------------------------------------------------------------------- #
    ROW_TOP = NAME_Y + 0.62
    rows_h = [1.05, 0.78, 0.78, 1.0, 0.72]
    ys = np.cumsum([ROW_TOP] + rows_h)

    def row_frame(k, title, sub):
        y0, y1 = ys[k], ys[k + 1]
        ax.plot([0.35, W - RIGHT], [y0, y0], color=GRID, lw=1.0, zorder=1)
        text(0.35, y0 + 0.36, title, 14, bold=True)
        if sub:
            text(0.35, y0 + 0.62, sub, 10.5, color=INK2)
        return y0, y1

    # 1. price, on one scale
    y0, y1 = row_frame(0, "Price", "bars on one scale, $0 to $75k")
    prices = [q_usd, today_total, tri_total]
    notes = ["balance included",
             f"${cost['today']['parts_usd']:,.0f} parts + ${cost['today']['balance_usd']:,.0f} balance",
             f"${cost['tristar']['parts_usd']:,.0f} parts + ${cost['tristar']['balance_usd']:,.0f} balance"]
    per = [q_usd, today_total, tri_total / 3]
    for i in range(3):
        x0 = cx[i] - BAR_W / 2
        text(x0, y0 + 0.4, f"${prices[i]:,.0f}", 22, bold=True)
        text(x0, y0 + 0.64, notes[i] + (f"; ${per[i]:,.0f} per powder loaded" if i == 2 else ""), 10.5, color=INK2)
        ax.add_patch(Rectangle((x0, y0 + 0.86 - 0.004), BAR_W, 0.008, fc=GRID, ec="none"))   # the track
        bar(x0, y0 + 0.86, BAR_W * prices[i] / q_usd, 0.13, colour[i], round_left=False)

    # 2. powders loaded at once
    y0, y1 = row_frame(1, "Powders loaded at once", "ready to dose with nobody touching it")
    loaded = [1, 1, 3]
    unit = ["head", "auger", "augers"]
    for i in range(3):
        x0 = cx[i] - BAR_W / 2
        text(x0, y0 + 0.5, f"{loaded[i]}", 24, bold=True)
        text(x0 + 0.32, y0 + 0.5, unit[i], 13, color=INK2)
        for k in range(loaded[i]):                 # one icon per powder container
            gx, gy = x0 + 1.45 + k * 0.62, y0 + 0.4
            if i == 0:                             # a powder bottle on its dosing head
                ax.add_patch(FancyBboxPatch((gx - 0.07, gy - 0.25), 0.14, 0.27,
                                            boxstyle="round,pad=0,rounding_size=0.04", fc=colour[i], ec="none"))
                ax.add_patch(Rectangle((gx - 0.11, gy + 0.04), 0.22, 0.09, fc=colour[i], ec="none"))
                ax.add_patch(Rectangle((gx - 0.025, gy + 0.13), 0.05, 0.07, fc=colour[i], ec="none"))
            else:                                  # an auger tube, tilted, with its flights
                tr = Affine2D().rotate_deg_around(gx, gy, 22) + ax.transData
                ax.add_patch(FancyBboxPatch((gx - 0.24, gy - 0.075), 0.48, 0.15,
                                            boxstyle="round,pad=0,rounding_size=0.06", fc=colour[i], ec="none",
                                            transform=tr))
                for f in range(5):
                    fx = gx - 0.17 + f * 0.085
                    ax.plot([fx - 0.025, fx + 0.025], [gy - 0.055, gy + 0.055], color="white", lw=1.6,
                            solid_capstyle="round", transform=tr)

    # 3. swaps per three-powder blend
    y0, y1 = row_frame(2, "Swaps by hand", "per 3-powder blend, one blend at a time")
    swaps = [2, 2, 0]
    snote = ["head swaps: one powder head on at a time", "auger swaps: take one off, fit the next",
             "all three stay loaded"]
    for i in range(3):
        x0 = cx[i] - BAR_W / 2
        text(x0, y0 + 0.5, f"{swaps[i]}", 24, bold=True, color=INK)
        text(x0 + 0.32, y0 + 0.5, snote[i], 12, color=INK2)

    # 4. hands-on steps for ten blends (stacked: vessels on the balance + swaps), one scale
    y0, y1 = row_frame(3, "Hands-on steps", f"for {BLENDS} three-powder blends")
    vessels = [BLENDS] * 3
    sw = [s * BLENDS for s in swaps]
    vname = ["vials", "beakers", "beakers"]
    swname = ["head swaps", "auger swaps", "swaps"]
    smax = max(v + s for v, s in zip(vessels, sw))
    for i in range(3):
        x0 = cx[i] - BAR_W / 2
        tot = vessels[i] + sw[i]
        text(x0, y0 + 0.42, f"{tot}", 22, bold=True)
        text(x0 + 0.42, y0 + 0.42, (f"{vessels[i]} {vname[i]} + {sw[i]} {swname[i]}" if sw[i]
                                    else f"{vessels[i]} {vname[i]}, no swaps"), 12, color=INK2)
        ax.add_patch(Rectangle((x0, y0 + 0.72 - 0.004), BAR_W, 0.008, fc=GRID, ec="none"))
        lv = BAR_W * vessels[i] / smax
        bar(x0, y0 + 0.72, lv, 0.15, LIGHT, round_left=False, round_right=sw[i] == 0)
        if sw[i]:
            ax.add_patch(Rectangle((x0 + lv - 0.04, y0 + 0.72 - 0.075), 0.04, 0.15, fc=LIGHT, ec="none"))
            bar(x0 + lv + 0.025, y0 + 0.72, BAR_W * sw[i] / smax - 0.025, 0.15, colour[i], round_left=False)

    # 5. powders dosing at the same time
    y0, y1 = row_frame(4, "Powders dosing at once", "")
    at_once = ["1", "1", "up to 3 *"]
    for i in range(3):
        x0 = cx[i] - BAR_W / 2
        text(x0, y0 + 0.48, at_once[i], 22 if i < 2 else 20, bold=True)
    ax.plot([0.35, W - RIGHT], [ys[5], ys[5]], color=GRID, lw=1.0)

    # ---- footnote ----------------------------------------------------------------------------------------- #
    foot = (f"Prices: the Quantos ($75,000, balance included) and today's dispenser ($200 + $1,500 balance) are the last "
            f"poster's figures; the new model's ${cost['tristar']['parts_usd']:,.0f} of parts is its bill of materials. Swaps and steps are counted, not "
            "timed: one powder head or auger fits\n"
            "at a time, so a 3-powder blend needs at least 2 swaps; a Quantos sample changer (up to 30 vials) can instead "
            "dose one powder into every vial before each swap. * The balance weighs the total, so each powder's last "
            "milligrams go one at a time.\n"
            "Images: Mettler Toledo's photo (as on the last poster); today's dispenser dosing Al 4047 on 30 Sep 2026; "
            "a render of the new model from its Onshape assembly (1 Dec 2026).")
    text(0.35, ys[5] + 0.32, foot, 9.2, color=INK3, va="top", linespacing=1.45)

    POSTER.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=300, facecolor="white")
    plt.close(fig)
    return dict(prices_usd=dict(zip(NAMES, [round(p, 2) for p in prices])),
                per_powder_loaded_usd=dict(zip(NAMES, [round(p, 2) for p in per])),
                ratio_quantos_to_new=round(ratio, 1),
                powders_loaded=dict(zip(NAMES, loaded)), swaps_per_three_powder_blend=dict(zip(NAMES, swaps)),
                hands_on_steps_for_blends=dict(blends=BLENDS, steps=dict(zip(NAMES, [v + s for v, s in zip(vessels, sw)])),
                                               vessels=dict(zip(NAMES, vessels)), swaps=dict(zip(NAMES, sw))),
                dosing_at_once=dict(zip(NAMES, at_once)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo-from-video", action="store_true", help="re-cut poster/photo_today_1auger.jpg")
    a = ap.parse_args()
    from PIL import Image
    q, (err, xref) = quantos_photo()
    today = photo_from_video() if (a.photo_from_video or not PHOTO_TODAY.exists()) else Image.open(PHOTO_TODAY)
    new = render_new()
    cost = json.loads((POSTER / "cost.json").read_text())
    res = figure([q, today.convert("RGB"), new], cost)
    res.update(file=OUT.name, images=dict(
        quantos=dict(source=str(LAST_POSTER.relative_to(REPO)), pdf_xref=xref, bbox_match_err_pt=round(err, 2),
                     size_px=list(q.size)),
        today=dict(source=f"{VIDEO['path']} at {VIDEO['commit']}, {VIDEO['t_s']} s, crop {VIDEO['crop']}",
                   file=PHOTO_TODAY.name, size_px=list(today.size)),
        new=dict(source=RENDER_NEW.name, size_px=list(new.size))))
    (POSTER / "comparison.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    sys.exit(main())
