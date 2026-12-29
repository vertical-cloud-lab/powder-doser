"""Poster figure: a doser on the market, today's BYU VCL dispenser and the new 3-auger model (issue #204, 1 Dec 2026).

Ethan asked for one figure that compares the Mettler Toledo Quantos, "today's BYU VCL dispenser, 1 auger" and "the
new 3 auger model": an image of each (the new model is a render), their cost, and their efficiency, i.e. that the
new model doesn't need its augers swapped by hand between powders the way the 1-auger dispenser does.  He then asked
for it to be more concise: the three images in a row with an arrow from each to the next, each one's cost by its
image, and on each arrow how that step improves on the one before (cost, or fewer manual steps).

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
    10 three-powder blends, one blend at a time = 10 vessels put on the balance + the swaps (30 today, 10 new).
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
INK, INK2 = "#191919", "#5c5c5c"
INK3 = "#767676"                                # the small grey text: 4.5:1 on white (the chart's #8a8a8a is 3.5:1)
ACCENT, ACCENT_TINT = "#6a4ce2", "#e9e4fb"

NAMES = ["Mettler Toledo Quantos", "Today's BYU VCL dispenser, 1 auger", "New 3-auger model"]
BLENDS = 10                                       # three-powder blends, for the hands-on steps
DPI = 300

# layout, in inches (y measured down from the top) and points (text)
IMG_H, IMG_MAXW = 3.3, 3.75                       # each image fits a box this size, centred on its column
MARGIN, GAP_PAD, GAP_MIN = 0.35, 0.22, 1.9        # outer margin; callout text to the images; narrowest arrow gap
NAME_PT, COST_PT, SUB_PT, LOADED_PT = 19, 34, 13.5, 16
HEAD_PT, DETAIL_PT, TAG_PT, FOOT_PT = 23, 15.5, 9.5, 10.5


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
# what the figure says
# --------------------------------------------------------------------------- #
def numbers(cost):
    q = cost["commercial"]["usd"]
    today = cost["today"]["parts_usd"] + cost["today"]["balance_usd"]
    new = cost["tristar"]["parts_usd"] + cost["tristar"]["balance_usd"]
    swaps = [2, 2, 0]                              # by hand, per three-powder blend
    steps = [BLENDS + BLENDS * s for s in swaps]   # vessels on the balance + swaps, for BLENDS blends
    return dict(price_usd=[q, today, new], swaps_per_blend=swaps, steps=steps, loaded=[1, 1, 3],
                price_ratio_quantos_to_today=q / today, price_ratio_quantos_to_new=q / new,
                extra_usd_new_over_today=new - today, steps_ratio_new_to_today=steps[2] / steps[1],
                per_powder_loaded_usd=[q, today, new / 3])


def wording(cost, n):
    """Every string on the figure: one column per doser, one callout per arrow, the footnote."""
    q, today, new = n["price_usd"]
    ct, cn = cost["today"], cost["tristar"]
    cols = [
        dict(name=NAMES[0], tag="photo: Mettler Toledo", cost=f"${q:,.0f}", sub="balance included",
             loaded="1 dosing head at a time"),
        dict(name=NAMES[1], tag="photo: 30 Sep 2026", cost=f"${today:,.0f}",
             sub=f"${ct['parts_usd']:,.0f} parts + ${ct['balance_usd']:,.0f} balance", loaded="1 auger at a time"),
        dict(name=NAMES[2], tag="render", cost=f"${new:,.0f}",
             sub=f"${cn['parts_usd']:,.0f} parts + ${cn['balance_usd']:,.0f} balance", loaded="3 augers loaded at once"),
    ]
    frac = n["steps_ratio_new_to_today"]
    frac_s = next((g for v, g in ((1 / 3, "⅓"), (1 / 2, "½"), (2 / 3, "⅔")) if abs(frac - v) < 1e-9),
                  f"{frac:.2f}×")
    arrows = [
        dict(head=f"1/{n['price_ratio_quantos_to_today']:.0f} the price", lines=["open source, 3D printed"]),
        dict(head="No auger swaps", lines=[f"{frac_s} the hands-on steps*",
                                           f"for ${n['extra_usd_new_over_today']:,.0f} more"]),
    ]
    sw = n["swaps_per_blend"][1] * BLENDS
    foot = (f"* {BLENDS} three-powder blends, one at a time: {BLENDS} beakers on the balance, instead of {BLENDS} "
            f"beakers and {sw} auger swaps (counted, not timed).")
    return cols, arrows, foot


# --------------------------------------------------------------------------- #
# the figure
# --------------------------------------------------------------------------- #
def figure(photos, cost):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import FancyBboxPatch, Polygon
    for b in (False, True):
        font_manager.fontManager.addfont(font_path(b))
    fam = font_manager.FontProperties(fname=font_path()).get_name()
    plt.rcParams.update({"font.family": fam, "text.parse_math": False})

    n = numbers(cost)
    cols, arrows, foot = wording(cost, n)

    # ---- measure the text, so the layout can be worked out ------------------------------------------------- #
    probe = plt.figure(figsize=(4, 4), dpi=DPI)
    rend = probe.canvas.get_renderer()

    def width(s, pt, bold=False):
        t = probe.text(0, 0, s, fontsize=pt, fontweight="bold" if bold else "normal")
        w = t.get_window_extent(renderer=rend).width / DPI
        t.remove()
        return w

    sizes = []
    for im in photos:                                # fit each image in an IMG_MAXW x IMG_H box
        ar = im.width / im.height
        sizes.append((IMG_MAXW, IMG_MAXW / ar) if ar > IMG_MAXW / IMG_H else (IMG_H * ar, IMG_H))
    text_w = [max(width(c["name"], NAME_PT, True), width(c["cost"], COST_PT, True), width(c["sub"], SUB_PT),
                  width(c["loaded"], LOADED_PT)) for c in cols]
    call_w = [max([width(a["head"], HEAD_PT, True)] + [width(s, DETAIL_PT) for s in a["lines"]]) for a in arrows]
    foot_w = width(foot, FOOT_PT)
    plt.close(probe)

    # columns left to right: equal gaps between the images, wide enough for the widest callout
    half = [max(sizes[i][0], text_w[i]) / 2 for i in range(3)]
    gap = max(GAP_MIN, max(call_w) + 2 * GAP_PAD)
    cx = [MARGIN + half[0]]
    cx.append(cx[0] + sizes[0][0] / 2 + gap + sizes[1][0] / 2)
    cx.append(cx[1] + sizes[1][0] / 2 + gap + sizes[2][0] / 2)
    W = max(cx[2] + half[2] + MARGIN, foot_w + 2 * MARGIN)

    NAME_Y = 0.62                                    # baselines and tops, down from the top edge
    IMG_TOP = NAME_Y + 0.24
    IMG_BOT = IMG_TOP + IMG_H
    COST_Y = IMG_BOT + 0.68
    SUB_Y = COST_Y + 0.34
    LOADED_Y = SUB_Y + 0.46
    FOOT_Y = LOADED_Y + 0.52
    H = FOOT_Y + 0.28
    ARROW_Y = IMG_TOP + IMG_H / 2

    fig = plt.figure(figsize=(W, H), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    texts = []

    def text(x, y, s, pt, color=INK, bold=False, ha="center", **kw):
        t = ax.text(x, y, s, fontsize=pt, color=color, fontweight="bold" if bold else "normal", ha=ha,
                    va="baseline", **kw)
        texts.append(t)
        return t

    # ---- the three dosers ---------------------------------------------------------------------------------- #
    boxes = []
    for i, (im, c) in enumerate(zip(photos, cols)):
        w, h = sizes[i]
        x0, y0 = cx[i] - w / 2, IMG_BOT - h          # bottoms aligned: the dosers stand on one line
        art = ax.imshow(np.asarray(im), extent=(x0, x0 + w, y0 + h, y0), interpolation="lanczos", zorder=2)
        if i == 1:                                   # the photo is a full rectangle: round its corners
            clip = FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=0.09", fc="none",
                                  ec="none", transform=ax.transData)
            ax.add_patch(clip)
            art.set_clip_path(clip)
        boxes.append((x0, y0, w, h))
        text(x0 + w, IMG_BOT + 0.16, c["tag"], TAG_PT, color=INK3, ha="right")
        text(cx[i], NAME_Y, c["name"], NAME_PT, bold=True, color=ACCENT if i == 2 else INK)
        text(cx[i], COST_Y, c["cost"], COST_PT, bold=True, color=ACCENT if i == 2 else INK)
        text(cx[i], SUB_Y, c["sub"], SUB_PT, color=INK2)
        text(cx[i], LOADED_Y, c["loaded"], LOADED_PT, color=INK, bold=i == 2)

    # ---- arrows, each with what that step improves ----------------------------------------------------------- #
    arrow_geo = []
    for k, a in enumerate(arrows):
        xa = boxes[k][0] + boxes[k][2] + GAP_PAD * 0.75
        xb = boxes[k + 1][0] - GAP_PAD * 0.75
        t, hw, hl = 0.05, 0.17, 0.3                   # shaft half-thickness, head half-width, head length
        y = ARROW_Y
        ax.add_patch(Polygon([(xa, y - t), (xb - hl, y - t), (xb - hl, y - hw), (xb, y), (xb - hl, y + hw),
                              (xb - hl, y + t), (xa, y + t)], closed=True, fc=ACCENT, ec="none", zorder=3))
        xm = (xa + xb) / 2
        text(xm, y - 0.26, a["head"], HEAD_PT, bold=True, color=ACCENT)
        for j, s in enumerate(a["lines"]):
            text(xm, y + 0.52 + 0.32 * j, s, DETAIL_PT, color=INK2)
        arrow_geo.append(dict(from_in=round(xa, 3), to_in=round(xb, 3), y_in=round(y, 3)))

    text(MARGIN, FOOT_Y, foot, FOOT_PT, color=INK3, ha="left")

    # ---- check: no two pieces of text overlap, none runs off the page or onto an image ----------------------- #
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    bb = [(t.get_text(), t.get_window_extent(renderer=r)) for t in texts]
    page = fig.bbox
    overlaps = [(a[0], b[0]) for i, a in enumerate(bb) for b in bb[i + 1:] if a[1].overlaps(b[1])]
    off_page = [s for s, e in bb if e.x0 < page.x0 or e.x1 > page.x1 or e.y0 < page.y0 or e.y1 > page.y1]
    on_image = []
    for s, e in bb:
        for (x0, y0, w, h) in boxes:
            (px0, py1), (px1, py0) = ax.transData.transform([(x0, y0), (x0 + w, y0 + h)])
            if e.x1 > px0 and e.x0 < px1 and e.y1 > py0 and e.y0 < py1:
                on_image.append(s)
    POSTER.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=DPI, facecolor="white")
    plt.close(fig)

    def usd(v):                                     # whole dollars as integers in the JSON
        return int(v) if float(v).is_integer() else round(v, 2)

    return dict(
        size_in=[round(W, 2), round(H, 2)], size_px=[round(W * DPI), round(H * DPI)],
        prices_usd=dict(zip(NAMES, [usd(p) for p in n["price_usd"]])),
        per_powder_loaded_usd=dict(zip(NAMES, [usd(p) for p in n["per_powder_loaded_usd"]])),
        powders_loaded=dict(zip(NAMES, n["loaded"])),
        swaps_per_three_powder_blend=dict(zip(NAMES, n["swaps_per_blend"])),
        hands_on_steps_for_blends=dict(blends=BLENDS, steps=dict(zip(NAMES, n["steps"]))),
        arrows=[dict(step=f"{NAMES[k]} -> {NAMES[k + 1]}", says=[a["head"]] + a["lines"], **arrow_geo[k])
                for k, a in enumerate(arrows)],
        ratios=dict(quantos_to_today=round(n["price_ratio_quantos_to_today"], 1),
                    quantos_to_new=round(n["price_ratio_quantos_to_new"], 1),
                    steps_new_to_today=round(n["steps_ratio_new_to_today"], 3)),
        extra_usd_new_over_today=usd(n["extra_usd_new_over_today"]),
        footnote=foot,
        layout_check=dict(text_overlaps=overlaps, text_off_page=off_page, text_on_images=on_image,
                          arrow_gap_in=round(gap, 3), widest_callout_in=round(max(call_w), 3)))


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
    (POSTER / "comparison.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
