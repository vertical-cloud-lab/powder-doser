"""Figure 4 for the poster: one module's tilt, rotate and tap, laid out to fill one poster column.

#204's `tristar_module_functions.png` (4210 x 2300 px, from poster_balance_module.py at 8575d60) puts its three
callouts in wide side margins, so at the width of one poster column its text would print at about 10 pt.  This
script keeps the render, pixel for pixel, and only moves the words:

  1. crops the model and its three motion arrows out of the source, unscaled;
  2. keeps the rotate and tap leaders where they cross the model, and sets those two callouts bigger, left of the
     model, with each title ending at its leader's original knee (so the leaders are redrawn on exactly the same
     pixels);
  3. erases the tilt leader, which came in from the right margin across the leg (each erased pixel is interpolated
     straight across the stroke from the pixels just outside it), and sets the tilt callout under the plate with a
     new leader, in the same style, to the same anchor on the actuator.

The wording and the font (Carlito) are the source's.  Callout positions come from `balance_module.json`.

    python module_figure.py        # figures/fig4_module_functions.png and .json

No CAD and no Onshape calls.  Inputs copied from claude/issue-204-20261201-0628 (8575d60).
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
SRC = FIG / "tristar_module_functions.png"
META = FIG / "balance_module.json"
OUT = FIG / "fig4_module_functions.png"

# the source figure's layout (poster_balance_module.fig_module at 8575d60)
ML, W_RENDER = 1250, 1900                      # left margin and render width (px)
TITLE_PX0, BADGE_R0 = 70, 40                   # a callout's leader leaves at text_top + 0.58 x TITLE_PX0
KNEE_X0 = ML - 20                              # where a left callout's leader turns toward its anchors

# this figure
INK, INK2, ACCENT, LEADER = (25, 25, 25), (70, 70, 70), (106, 76, 226), (128, 128, 128)
TITLE_PX, BODY_PX, BADGE_R = 92, 60, 50
LINE_T, LINE_B = 1.16, 1.30                    # line spacing, titles and body
CROP = (1380, 30, 3030, 2250)                  # the model and its arrows, in source pixels
TEXT_W = 1400                                  # the text column left of the model
LEFT = 60 + 2 * BADGE_R + 26                   # text starts here; the number badge sits left of it
TILT_TOP = 1330
TILT_KNEE_X = 2280                             # the tilt leader runs level under the plate, then down to the actuator

CARLITO = "https://raw.githubusercontent.com/google/fonts/main/ofl/carlito/"
FONT_DIR = Path("/tmp/fonts")


def font(px, bold=False):
    name = "Carlito-Bold.ttf" if bold else "Carlito-Regular.ttf"
    p = FONT_DIR / name
    if not p.exists():
        FONT_DIR.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(CARLITO + name, p)
    return ImageFont.truetype(str(p), px)


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def erase_segment(img, p0, p1, hw):
    """Paint over a straight stroke of half-width hw: each pixel within hw of the segment takes the colour
    interpolated straight across the stroke, between the pixels hw + 2 out on either side."""
    h, w, _ = img.shape
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = float(np.hypot(*d))
    u = d / L
    n = np.array([-u[1], u[0]])
    x0, x1 = int(max(min(p0[0], p1[0]) - hw - 4, 0)), int(min(max(p0[0], p1[0]) + hw + 4, w - 1))
    y0, y1 = int(max(min(p0[1], p1[1]) - hw - 4, 0)), int(min(max(p0[1], p1[1]) + hw + 4, h - 1))
    ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    rel = np.stack([xs - p0[0], ys - p0[1]], axis=-1)
    s = rel @ u
    t = rel @ n
    sel = (np.abs(t) <= hw) & (s >= -hw) & (s <= L + hw)
    ss, tt = s[sel], t[sel]
    src = img.astype(float)

    def sample(pts):
        px = np.clip(np.rint(pts[:, 0]).astype(int), 0, w - 1)
        py = np.clip(np.rint(pts[:, 1]).astype(int), 0, h - 1)
        return src[py, px]
    foot = p0 + np.outer(ss, u)
    a = sample(foot - (hw + 2) * n)
    b = sample(foot + (hw + 2) * n)
    f = ((tt + hw) / (2 * hw))[:, None]
    img[ys[sel], xs[sel]] = np.clip(a * (1 - f) + b * f, 0, 255).astype(np.uint8)
    return int(sel.sum())


def leader(d, path, anchors):
    for a in anchors:
        d.line(list(path) + [a], fill="white", width=11, joint="curve")
        d.line(list(path) + [a], fill=LEADER, width=4, joint="curve")
    for ax, ay in anchors:
        d.ellipse((ax - 10, ay - 10, ax + 10, ay + 10), fill=(40, 40, 40), outline="white", width=3)


def main():
    meta = json.loads(META.read_text())
    co = {c["num"]: c for c in meta["module"]["callouts"]}
    src = np.asarray(Image.open(SRC).convert("RGB")).copy()

    # the tilt leader: from the right margin to the actuator (fig_module's right-side path)
    c1 = co["1"]
    ly1 = c1["text_top"] + TITLE_PX0 * 0.58
    erased = erase_segment(src, (ML + W_RENDER + 10, ly1), c1["anchors"][0], 7.5)

    x0, y0, x1, y1 = CROP
    dx, dy = TEXT_W - x0, -y0                    # source -> canvas, a whole-pixel shift
    model = src[y0:y1, x0:x1]
    W, H = TEXT_W + (x1 - x0) + 30, (y1 - y0) + 40
    canvas = Image.new("RGB", (W, H), "white")
    canvas.paste(Image.fromarray(model), (TEXT_W, 0))
    d = ImageDraw.Draw(canvas)
    fb, fr, fn = font(TITLE_PX, True), font(BODY_PX), font(int(BADGE_R * 1.45), True)
    on_model = np.zeros((H, W), bool)
    on_model[0:(y1 - y0), TEXT_W:TEXT_W + (x1 - x0)] = (model < 245).any(axis=2)

    def block(num, title, body, title_center_last, width, body_width):
        """Draw a callout whose last title line is centred at title_center_last; return its boxes and geometry."""
        tl = wrap(d, title, fb, width)
        top = title_center_last - (len(tl) - 1) * TITLE_PX * LINE_T - TITLE_PX * 0.56
        yy, boxes = top, []
        for t in tl:
            d.text((LEFT, yy), t, font=fb, fill=INK)
            boxes.append(d.textbbox((LEFT, yy), t, font=fb))
            yy += TITLE_PX * LINE_T
        yy += 16
        bl = wrap(d, body, fr, body_width)
        for t in bl:
            d.text((LEFT, yy), t, font=fr, fill=INK2)
            boxes.append(d.textbbox((LEFT, yy), t, font=fr))
            yy += BODY_PX * LINE_B
        bx, by = LEFT - 26 - BADGE_R, top + TITLE_PX * 0.56
        d.ellipse((bx - BADGE_R, by - BADGE_R, bx + BADGE_R, by + BADGE_R), fill=ACCENT)
        d.text((bx, by + 2), num, font=fn, fill="white", anchor="mm")
        end = LEFT + d.textlength(tl[-1], font=fb)
        boxes = [tuple(int(round(v)) for v in b) for b in boxes]
        hits = sum(bool(on_model[max(b[1], 0):b[3], max(b[0], 0):b[2]].any()) for b in boxes)
        return dict(num=num, title=tl, body_lines=len(bl), top=round(top), bottom=round(yy), end=end,
                    text_on_model=hits)

    knee_x = KNEE_X0 + dx
    report = []
    # rotate and tap: titles end at the source leaders' knees; the leaders are redrawn on their own pixels
    for num, title in (("2", "Rotate: stepper motor and gears"), ("3", "Tap: solenoid")):
        c = co[num]
        ly = c["text_top"] + TITLE_PX0 * 0.58 + dy
        r = block(num, title, " ".join(c["lines"]), ly, knee_x - 60 - LEFT, TEXT_W - 40 - LEFT)
        anchors = [(ax + dx, ay + dy) for ax, ay in c["anchors"]]
        leader(d, [(r["end"] + 24, ly), (knee_x, ly)], anchors)
        r.update(leader_y=round(ly, 1), anchors=[[round(a[0]), round(a[1])] for a in anchors])
        report.append(r)
    # tilt: under the plate, with a new leader to the same anchor
    ax, ay = c1["anchors"][0][0] + dx, c1["anchors"][0][1] + dy
    ly = TILT_TOP + TITLE_PX * 0.56
    r = block("1", "Tilt: linear actuator", " ".join(c1["lines"]), ly, 2000, 2150)
    leader(d, [(r["end"] + 24, ly), (TILT_KNEE_X, ly)], [(ax, ay)])
    r.update(leader_y=round(ly, 1), anchors=[[round(ax), round(ay)]])
    report.append(r)

    canvas.save(OUT, dpi=(300, 300))
    info = dict(file=OUT.name, size_px=list(canvas.size), source=f"{SRC.name} (8575d60)",
                crop_source_px=list(CROP), shift_px=[dx, dy], tilt_leader_px_erased=erased,
                title_px=TITLE_PX, body_px=BODY_PX, callouts=report)
    OUT.with_suffix(".json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps(info, indent=1))
    clash = [r["num"] for r in report if r["text_on_model"]]
    order = sorted(report, key=lambda r: r["top"])
    overlap = [(a["num"], b["num"]) for a, b in zip(order, order[1:]) if a["bottom"] > b["top"]]
    if clash or overlap:
        print("text on the model:", clash, " blocks overlapping:", overlap)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
