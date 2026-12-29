"""The cost comparison with fewer, bigger pictures: one commercial dispenser against the $500 trickler.

    python make_cost_focus.py                     # crops -> assets/cost/*.png; ../panels/cost_focus_*.html
    (cd ../panels && python build_panels.py cost_focus_a.html cost_focus_b.html cost_focus_c.html cost_focus_d.html --dpi 200)

Asked for on PR 227 (Ethan, 10 Dec 2026): "This will be printed very small, so also adjust the cost comparison figure to
focus on only a few of the most relevant pictures in it so that they can be bigger (maybe only one market comparison)."
Until then poster C had the first poster's whole figure (../figures/bottleneck_panel.png: Quantos $75k, MTI $100k,
CHRONECT XPR $300k, the Autotrickler v4 with "Rotation-only" and "$500 + $1500 (scale)", and "Jamming (fine powders)"),
word for word, as Sterling asked on 5 Dec 2026.

Every picture here is cut, unchanged, from that figure (200 dpi), so the prices and labels baked into the photos are the
first poster's own: "$75k" and the Mettler Toledo logo on the Quantos, "$300k" on the CHRONECT XPR, "Autotrickler v4"
and "Jamming (fine powders)" on the trickler's photos. The one line set here, "$500 + $1500 (scale)", is the same
words as the figure's. The pictures keep their aspect ratios.

  a  (on the poster since 10 Dec 2026) Quantos $75k | Autotrickler v4 and its jammed tube side by side, $500 + $1500
     (scale) under them; with a "Rotation-only" band across the foot of the Autotrickler photo (Ethan, PR 227: "For the
     cost comparison, go with option a and add the note about rotation only for the autotrickler"), the first figure's
     own words for that trickler, set like the photo's "Autotrickler v4" band (white on a dark band) with a turning arrow
  b  (on the poster for a day) Quantos $75k | the jammed tube alone, biggest, with $500 + $1500 (scale) on it
  c  Quantos $75k | the Autotrickler alone, with the price and "Jamming (fine powders)" as words
  d  CHRONECT XPR $300k (the dearest) | Autotrickler v4 and its jammed tube, $500 + $1500 (scale)
Each page is 14.0 x 7.2 in, the slot the whole figure had on the 54 x 36 in poster (make_poster.top_card).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PANELS = HERE.parent / "panels"
sys.path.insert(0, str(PANELS))
from svgkit import PT_PER_IN, esc, page  # noqa: E402

SRC = HERE.parent / "figures" / "bottleneck_panel.png"       # 2800 x 1440 px, 14 x 7.2 in at 200 dpi
CROPS = {   # px boxes in SRC
    "quantos": (60, 40, 700, 1395),      # with its "$75k" and the Mettler Toledo logo
    "chronect": (890, 700, 1730, 1380),  # with its "$300k"
    "trickler": (1874, 63, 2300, 592),   # "Autotrickler v4"
    "jamming": (1874, 721, 2727, 1332),  # "Jamming (fine powders)"
}
OUT = HERE / "assets" / "cost"
W_IN, H_IN = 14.0, 7.2
W, H = W_IN * PT_PER_IN, H_IN * PT_PER_IN
GREY = "#808080"                          # the "+ $1500 (scale)" grey of the first poster's figure and of the price card


def crops() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    im = Image.open(SRC).convert("RGB")
    size = {}
    for k, box in CROPS.items():
        c = im.crop(box)
        c.save(OUT / f"{k}.png", optimize=True)
        size[k] = c.size
    return size


def img(k, x, y, h, size, frame=False):
    w = h * size[k][0] / size[k][1]
    s = (f'<image href="../landscape-c/assets/cost/{k}.png" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
         f'preserveAspectRatio="none"/>')
    return s, w


def price(x, y, size=56, anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" style="white-space:pre">'
            f'<tspan>$500</tspan><tspan style="fill:{GREY}"> + $1500 (scale)</tspan></text>')


def rotation_band(x, y, w, h=56.0, size=31):
    """'Rotation-only' (the first figure's note on the Autotrickler) on a dark band across the foot of its photo, after
    a white turning arrow: the same look as the photo's own 'Autotrickler v4' band."""
    import math
    cx, cy, r = x + 12 + 13, y + h / 2, 12.5
    a0, a1 = math.radians(-70), math.radians(230)
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * k / 30), cy + r * math.sin(a0 + (a1 - a0) * k / 30)) for k in range(31)]
    tx, ty = pts[-1]
    d = (-math.sin(a1), math.cos(a1))
    n = (-d[1], d[0])
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#000000" fill-opacity="0.58"/>'
            '<path d="M' + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + '" fill="none" stroke="#ffffff" '
            'stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M{tx + 9 * d[0]:.1f},{ty + 9 * d[1]:.1f} L{tx - 3 * d[0] + 8 * n[0]:.1f},{ty - 3 * d[1] + 8 * n[1]:.1f} '
            f'L{tx - 3 * d[0] - 8 * n[0]:.1f},{ty - 3 * d[1] - 8 * n[1]:.1f} Z" fill="#ffffff"/>'
            f'<text x="{cx + r + 11:.1f}" y="{cy + size * 0.36:.1f}" font-size="{size}" style="fill:#ffffff">Rotation-only</text>')


def layout_a(size, big="quantos", rotation=False):
    """big | trickler + jammed tube side by side, the price under them. rotation=True adds the 'Rotation-only' band on
    the trickler's photo (poster C, since 10 Dec 2026)."""
    body = []
    if big == "quantos":      # tall: the full height at the left
        s, wq = img(big, 0, 0, H, size)
        x0 = wq + 34
    else:                     # the CHRONECT is wide: it takes the left at about the photos' height, centred
        hc = 0.62 * H
        s, wq = img(big, 0, (H - hc) / 2 - 20, hc, size)
        x0 = wq + 30
    body.append(s)
    gap = 22
    rt, rj = size["trickler"][0] / size["trickler"][1], size["jamming"][0] / size["jamming"][1]
    hp = (W - x0 - gap) / (rt + rj)
    y0 = (H - hp - 96) / 2
    s, wt = img("trickler", x0, y0, hp, size)
    body.append(s)
    if rotation:
        body.append(rotation_band(x0, y0 + hp - 56, wt * 0.985))   # the crop's last few px are the figure's white
    s, _ = img("jamming", x0 + wt + gap, y0, hp, size)
    body.append(s)
    body.append(price(x0 + 6, y0 + hp + 76))
    return body


def layout_b(size):
    """Quantos | the jammed tube alone at full height, with the price on a white band across its foot."""
    body = []
    s, wq = img("quantos", 0, 0, H, size)
    body.append(s)
    x0 = wq + 34
    rj = size["jamming"][0] / size["jamming"][1]
    hj = min(H, (W - x0) / rj)
    yj = (H - hj) / 2
    s, wj = img("jamming", x0, yj, hj, size)
    body.append(s)
    body.append(f'<rect x="{x0:.1f}" y="{yj + hj - 92:.1f}" width="{wj:.1f}" height="92" fill="#ffffff" fill-opacity="0.9"/>')
    body.append(price(x0 + 26, yj + hj - 26, 58))
    return body


def layout_c(size):
    """Quantos | the Autotrickler alone at full height, the price and the jamming as words beside it."""
    body = []
    s, wq = img("quantos", 0, 0, H, size)
    body.append(s)
    x0 = wq + 40
    s, wt = img("trickler", x0, 0, H, size)
    body.append(s)
    xt = x0 + wt + 34
    body.append(f'<text x="{xt:.1f}" y="{H * 0.42:.1f}" font-size="72">$500</text>')
    body.append(f'<text x="{xt:.1f}" y="{H * 0.42 + 68:.1f}" font-size="48" style="fill:{GREY}">+ $1500</text>')
    body.append(f'<text x="{xt:.1f}" y="{H * 0.42 + 126:.1f}" font-size="48" style="fill:{GREY}">(scale)</text>')
    body.append(f'<text x="{xt:.1f}" y="{H * 0.42 + 230:.1f}" font-size="40" font-weight="700">Jamming</text>')
    body.append(f'<text x="{xt:.1f}" y="{H * 0.42 + 280:.1f}" font-size="40" font-weight="700">(fine powders)</text>')
    return body


LAYOUTS = {
    "a": ("One market comparison: a Mettler Toledo Quantos at $75k, and the Autotrickler v4 (rotation only) and its "
          "jammed tube at $500 + $1500 (scale)", lambda size: layout_a(size, rotation=True)),
    "b": ("A Mettler Toledo Quantos at $75k, and the Autotrickler's jammed tube with fine powder at $500 + $1500 (scale)",
          layout_b),
    "c": ("A Mettler Toledo Quantos at $75k, and the Autotrickler v4 at $500 + $1500 (scale), which jams on fine powders",
          layout_c),
    "d": ("A CHRONECT XPR workstation at $300k, and the Autotrickler v4 and its jammed tube at $500 + $1500 (scale)",
          lambda size: layout_a(size, big="chronect")),
}


def main() -> None:
    size = crops()
    for k, (title, fn) in LAYOUTS.items():
        (PANELS / f"cost_focus_{k}.html").write_text(page(title, W_IN, H_IN, "\n".join(fn(size))))
        print(f"wrote ../panels/cost_focus_{k}.html")


if __name__ == "__main__":
    main()
