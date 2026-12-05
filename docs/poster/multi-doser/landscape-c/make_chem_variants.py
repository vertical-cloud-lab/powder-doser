"""Draw the chemistry-motivation options for the poster's top-left panel.

    python make_chem_variants.py            # writes ../panels/chem_v*.html
    cd ../panels && python build_panels.py chem_v1.html chem_v2.html chem_v3.html chem_v4.html --dpi 200

Each option is one SVG at print size (1 unit = 1 pt), the same pipeline as the other panels, so
build_panels.py checks the type (>= 28 pt), overlaps and edges, and writes out/chem_v*.{svg,png,pdf}.
The heading is not in the drawing: on the poster it is live text above it, in the first poster's
three-line style (plain, bold, grey).

v1  doses become blocks: one run on a clock, each dose making the next block of the chain
v2  every chain grows at once: four flasks, one dose apart
v3  same powders, different order: three schedules with the same powders, three different chains
v4  a longer program: by hand the chain stops at the end of the day; with the doser it keeps going
v5  stacking rings: the same three schedules as v3 as a stacking toy (after Szczepaniak et al., JACS 2024, TOC graphic)
v6  draw it, dose it: the polymer you want -> its dosing program -> the doser (after Walsh et al., Nat. Commun. 2020, Fig. 1)
All four are illustrations of the idea (living polymerization: the chain end stays active, so a dose
adds a block), not data. Bead counts are schematic.
"""
from __future__ import annotations

import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANELS = HERE.parent / "panels"
COL = {"A": "#ec4647", "B": "#257de0", "C": "#00b894"}
INK, GREY, RULE = "#191919", "#666666", "#c2c2c2"
W_IN, H_IN = 13.40, 7.05          # the top card's left half, under its heading
W, H = W_IN * 72, H_IN * 72


def page(name: str, title: str, body: str, w_in: float = W_IN, h_in: float = H_IN) -> None:
    w, h = w_in * 72, h_in * 72
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="stylesheet" href="panels.css">
<style>@page {{ size: {w_in:.3f}in {h_in:.3f}in; margin: 0; }}</style>
</head>
<!-- Made by ../landscape-c/make_chem_variants.py. Edit that, not this file. -->
<body data-w="{w_in:.3f}" data-h="{h_in:.3f}">
<svg class="art" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" width="{w_in:.3f}in" height="{h_in:.3f}in" role="img" aria-label="{title}">
<rect width="{w:.1f}" height="{h:.1f}" fill="#ffffff"/>
{body}
</svg>
</body>
</html>
"""
    (PANELS / f"{name}.html").write_text(html)
    print("wrote", PANELS / f"{name}.html")


def text(x, y, s, size=32, weight=400, fill=INK, anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'style="fill:{fill};white-space:pre"{extra}>{s}</text>')


def badge(x, y, letter, r=19):
    col = COL[letter]
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#ffffff" stroke="{col}" stroke-width="{r * 0.32:.1f}"/>'
            + text(x, y + r * 0.5, letter, size=int(r * 1.45), weight=900, anchor="middle"))


def heap(x, y, letters, w=34, h=26):
    """A powder heap sitting on y, centred on x; striped when it holds more than one powder."""
    out = []
    n = len(letters)
    clip = f"heap{abs(hash((round(x), round(y), letters))) % 10**8}"
    path = f"M{x - w:.1f},{y:.1f} C{x - w * 0.55:.1f},{y - h * 1.25:.1f} {x + w * 0.55:.1f},{y - h * 1.25:.1f} {x + w:.1f},{y:.1f} Z"
    out.append(f'<clipPath id="{clip}"><path d="{path}"/></clipPath>')
    for i, L in enumerate(letters):
        x0 = x - w + 2 * w * i / n
        out.append(f'<rect x="{x0:.1f}" y="{y - h * 1.3:.1f}" width="{2 * w / n + 0.5:.1f}" height="{h * 1.3:.1f}" '
                   f'fill="{COL[L]}" clip-path="url(#{clip})"/>')
    return "".join(out)


def chain(x0, y, seq, r=10.5, gap=23.0, end=True):
    """Beads left to right; seq is a string of A/B/C. The living end is a dark ring."""
    out = []
    x1 = x0 + gap * (len(seq) - 1)
    out.append(f'<path d="M{x0:.1f},{y:.1f} L{x1 + (gap if end else 0):.1f},{y:.1f}" stroke="{INK}" stroke-width="3"/>')
    for i, L in enumerate(seq):
        out.append(f'<circle cx="{x0 + gap * i:.1f}" cy="{y:.1f}" r="{r}" fill="{COL[L]}"/>')
    if end:
        out.append(f'<circle cx="{x1 + gap:.1f}" cy="{y:.1f}" r="{r * 0.62:.1f}" fill="#ffffff" stroke="{INK}" stroke-width="4"/>')
    return "".join(out), x1 + gap


def arrow(x0, y0, x1, y1, col=INK, w=4, head=13):
    import math
    a = math.atan2(y1 - y0, x1 - x0)
    hx1, hy1 = x1 - head * math.cos(a - 0.45), y1 - head * math.sin(a - 0.45)
    hx2, hy2 = x1 - head * math.cos(a + 0.45), y1 - head * math.sin(a + 0.45)
    return (f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{hx1:.1f},{hy1:.1f} L{x1:.1f},{y1:.1f} L{hx2:.1f},{hy2:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


# --------------------------------------------------------------------------------------------------
def v1() -> None:
    """Doses become blocks: the clock on top, the chain underneath, block k under hour k."""
    x0, x1 = 60.0, W - 60.0
    hours = 5
    px = (x1 - x0) / hours
    ax_y = 196
    body = [f'<path d="M{x0:.1f},{ax_y} L{x1:.1f},{ax_y}" stroke="{RULE}" stroke-width="3"/>']
    doses = [("A", 1.0), ("B", 0.8), ("C", 0.55), ("AB", 0.8), ("A", 0.6)]
    for h in range(hours + 1):
        x = x0 + h * px
        body.append(f'<path d="M{x:.1f},{ax_y} L{x:.1f},{ax_y + 12}" stroke="{RULE}" stroke-width="3"/>')
        body.append(text(x, ax_y + 50, f"{h} h", size=32, fill=GREY, anchor="middle"))
    for h, (letters, size) in enumerate(doses):
        x = x0 + h * px + 8
        body.append(heap(x + 34, ax_y - 4, letters, w=30 + 22 * size, h=22 + 26 * size))
        bx = x + 34 - (24 if len(letters) == 2 else 0)
        for i, L in enumerate(letters):
            body.append(badge(bx + i * 48, ax_y - 102, L, r=20))
    # the chain: block k fills hour k, bead count ~ dose size
    cy = 352
    seq = []
    rng = random.Random(4)
    counts = [8, 6, 5, 6, 5]
    for (letters, _), n in zip(doses, counts):
        if len(letters) == 1:
            seq += [letters] * n
        else:
            mix = list("AB" * (n // 2 + 1))[:n]
            rng.shuffle(mix)
            seq += mix
    gap = (x1 - x0 - 30) / len(seq)
    c, xe = chain(x0 + 12, cy, "".join(seq), r=12, gap=gap)
    body.append(c)
    # each dose's block, bracketed under the chain
    i = 0
    names = ["A block", "B block", "C block", "mixed", "A block"]
    for k, n in enumerate(counts):
        xa = x0 + 12 + gap * i - 10
        xb = x0 + 12 + gap * (i + n - 1) + 10
        body.append(f'<path d="M{xa:.1f},{cy + 26} L{xa:.1f},{cy + 36} L{xb:.1f},{cy + 36} L{xb:.1f},{cy + 26}" fill="none" stroke="{RULE}" stroke-width="3"/>')
        body.append(text((xa + xb) / 2, cy + 78, names[k], size=32, anchor="middle"))
        i += n
    body.append(text(x0, 40, "Each dose goes in on the hour …", size=32))
    body.append(text(x0, 300, "… and becomes the next block of every growing chain", size=32, weight=400))
    page("chem_v1", "Each dose becomes the next block of every growing chain", "\n".join(body))


def flask(cx, top, w=190, h=250, neck=54, neck_h=70):
    """An Erlenmeyer outline; returns svg and the inner box for the chains."""
    y0, y1 = top, top + h
    d = (f"M{cx - neck / 2:.1f},{y0:.1f} L{cx - neck / 2:.1f},{y0 + neck_h:.1f} L{cx - w / 2:.1f},{y1 - 14:.1f} "
         f"Q{cx - w / 2:.1f},{y1:.1f} {cx - w / 2 + 14:.1f},{y1:.1f} L{cx + w / 2 - 14:.1f},{y1:.1f} "
         f"Q{cx + w / 2:.1f},{y1:.1f} {cx + w / 2:.1f},{y1 - 14:.1f} L{cx + neck / 2:.1f},{y0 + neck_h:.1f} "
         f"L{cx + neck / 2:.1f},{y0:.1f}")
    liquid = (f"M{cx - w / 2 + 34:.1f},{y0 + neck_h + 60:.1f} L{cx - w / 2 + 4:.1f},{y1 - 12:.1f} "
              f"Q{cx - w / 2 + 4:.1f},{y1 - 4:.1f} {cx - w / 2 + 16:.1f},{y1 - 4:.1f} L{cx + w / 2 - 16:.1f},{y1 - 4:.1f} "
              f"Q{cx + w / 2 - 4:.1f},{y1 - 4:.1f} {cx + w / 2 - 4:.1f},{y1 - 12:.1f} L{cx + w / 2 - 34:.1f},{y0 + neck_h + 60:.1f} Z")
    return (f'<path d="{liquid}" fill="#f3f1ea"/>'
            f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')


def v2() -> None:
    """Every chain grows at once: four flasks one dose apart."""
    centers = [125, 365, 605, 845]
    steps = [("A", "A"), ("B", "AB"), ("C", "ABC"), ("AB", "ABCM")]
    rng = random.Random(7)
    body = []
    for k, (cx, (dose, have)) in enumerate(zip(centers, steps)):
        top = 150
        body.append(flask(cx, top))
        # dose above the flask
        body.append(heap(cx, top - 18, dose, w=34, h=24))
        for i, L in enumerate(dose):
            body.append(badge(cx - (22 if len(dose) == 2 else 0) + 44 * i, top - 76, L, r=20))
        # chains inside: three chains, each with the blocks so far
        for j in range(3):
            seq = ""
            for blk in have:
                if blk == "M":
                    mix = list("AB"); rng.shuffle(mix); seq += "".join(mix[:2])
                else:
                    seq += blk * 2
            n = len(seq)
            gap = 17.0
            span = gap * n
            y = top + 160 + j * 30
            xs = cx - span / 2 + 6
            c, _ = chain(xs, y, seq, r=7.6, gap=gap)
            body.append(c)
        body.append(text(cx, top + 296, f"{k} h", size=32, fill=GREY, anchor="middle"))
        if k < 3:
            body.append(arrow(cx + 112, top + 150, cx + 128, top + 150, col=RULE, w=4, head=10))
    body.append(text(30, 40, "Every chain in the flask grows the same new block", size=32))
    page("chem_v2", "Every chain in the flask grows the same new block at each dose", "\n".join(body))


def v3() -> None:
    """Same powders, different order, different polymer."""
    rows = [
        ("All at once", [(0, "ABC")], None),
        ("One after another", [(0, "A"), (1, "B"), (2, "C")], "A" * 8 + "B" * 8 + "C" * 8),
        ("Taking turns, hourly", [(0, "A"), (1, "B"), (2, "C"), (3, "A"), (4, "B"), (5, "C")], ("A" * 4 + "B" * 4 + "C" * 4) * 2),
    ]
    rng = random.Random(11)
    mix = list("ABC" * 8)
    rng.shuffle(mix)
    body = []
    ax0, ax1 = 24.0, 372.0
    cx0 = 455.0
    body.append(text(ax0, 40, "Dosing schedule", size=32, weight=400))
    body.append(text(cx0 - 10, 40, "Polymer chain it makes", size=32, weight=400))
    for r, (label, doses, seq) in enumerate(rows):
        yb = 172 + r * 140          # axis line
        body.append(text(ax0, yb - 68, label, size=32, weight=700))
        body.append(f'<path d="M{ax0:.1f},{yb} L{ax1:.1f},{yb}" stroke="{RULE}" stroke-width="3"/>')
        px = (ax1 - ax0 - 40) / 5
        for h in range(6):
            x = ax0 + 20 + h * px
            body.append(f'<path d="M{x:.1f},{yb} L{x:.1f},{yb + 9}" stroke="{RULE}" stroke-width="3"/>')
        for h, letters in doses:
            x = ax0 + 20 + h * px
            big = 3 if len(doses) == 1 else (2 if len(doses) == 3 else 1)
            body.append(heap(x + (8 if big == 3 else 0), yb - 3, letters, w=14 + 8 * big, h=12 + 8 * big))
        if r == 2:
            body.append(text(ax0 + 20, yb + 42, "0 h", size=28, fill=GREY, anchor="middle"))
            body.append(text(ax0 + 20 + 5 * px, yb + 42, "5 h", size=28, fill=GREY, anchor="middle"))
        body.append(arrow(ax1 + 14, yb - 16, cx0 - 28, yb - 16, col=INK, w=4, head=12))
        s = "".join(mix) if seq is None else seq
        c, _ = chain(cx0, yb - 16, s, r=10.5, gap=20.0)
        body.append(c)
    page("chem_v3", "Same powders, different order, different polymer", "\n".join(body))


def v4() -> None:
    """A longer program: by hand the chain stops when the chemist goes home; the doser keeps adding blocks."""
    body = []
    x0 = 30.0
    gap = 13.0
    order = "ABC"
    def seq_for(nblocks, per=3):
        return "".join(order[i % 3] * per for i in range(nblocks))
    rows = [("By hand, 8 AM to 5 PM", 9, "the chemist goes home"),
            ("With the doser, around the clock", 21, "")]
    for r, (label, nb, tail) in enumerate(rows):
        y = 120 + r * 210
        body.append(text(x0, y - 50, label, size=36, weight=700))
        s = seq_for(nb)
        c, xe = chain(x0 + 10, y, s, r=5.8, gap=gap, end=(r == 1))
        body.append(c)
        body.append(text(x0 + 10, y + 56, f"{nb} blocks", size=32))
        if tail:
            body.append(text(xe + 18, y + 11, tail, size=32))
    body.append(text(x0, 470, "Same chemistry, same powders: the program just keeps going", size=32))
    page("chem_v4", "By hand the sequence stops at the end of the day; with the doser it keeps growing", "\n".join(body))


def ring(cx, y, h, col, w=150, mixed=False):
    """One ring of a stacking toy seen from the side: y is its bottom edge."""
    r = min(h / 2, 16)
    if not mixed:
        return f'<rect x="{cx - w / 2:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="{col}" stroke="#ffffff" stroke-width="3"/>'
    clip = f"mix{int(cx)}{int(y)}"
    out = [f'<clipPath id="{clip}"><rect x="{cx - w / 2:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}"/></clipPath>']
    cols = [COL["A"], COL["B"], COL["C"]]
    n = 9
    for i in range(n):
        out.append(f'<rect x="{cx - w / 2 + i * w / n:.1f}" y="{y - h:.1f}" width="{w / n + 0.5:.1f}" height="{h:.1f}" fill="{cols[(i * 2) % 3]}" clip-path="url(#{clip})"/>')
    out.append(f'<rect x="{cx - w / 2:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="none" stroke="#ffffff" stroke-width="3"/>')
    return "".join(out)


def v5() -> None:
    """Stacking rings: three schedules, three stacks (after the stacking-toy picture in Szczepaniak et al. 2024)."""
    body = [text(30, 40, "Same three powders, three schedules, three different stacks", size=32)]
    pegs = [
        (170, "All at once", [("M", 300)]),
        (482, "One after another", [("A", 100), ("B", 100), ("C", 100)]),
        (794, "Taking turns", [("A", 50), ("B", 50), ("C", 50), ("A", 50), ("B", 50), ("C", 50)]),
    ]
    base_y = 420
    for cx, label, rings in pegs:
        body.append(f'<rect x="{cx - 120:.1f}" y="{base_y:.1f}" width="240" height="22" rx="6" fill="#d9d4c7"/>')
        body.append(f'<rect x="{cx - 7:.1f}" y="{base_y - 330:.1f}" width="14" height="330" rx="7" fill="#b9b1a0"/>')
        y = base_y
        for L, h in rings:
            body.append(ring(cx, y, h - 2, COL.get(L, "#999"), mixed=(L == "M")))
            y -= h
        body.append(text(cx, base_y + 70, label, size=32, weight=700, anchor="middle"))
    page("chem_v5", "Same three powders, three schedules, three different stacks", "\n".join(body))


def doser_icon(cx, by, s=1.0):
    """Three augers (A, B, C) over a beaker on a balance, after the poster's pictograph."""
    out = []
    for L, ang in (("A", -38), ("B", 0), ("C", 38)):
        import math
        a = math.radians(ang)
        x0, y0 = cx + math.sin(a) * 26 * s, by - 150 * s
        x1, y1 = cx + math.sin(a) * 120 * s, by - 150 * s - math.cos(a) * 95 * s
        out.append(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{COL[L]}" stroke-width="{16 * s:.1f}" stroke-linecap="round"/>')
    out.append(f'<path d="M{cx - 42 * s:.1f},{by - 128 * s:.1f} L{cx - 36 * s:.1f},{by - 40 * s:.1f} L{cx + 36 * s:.1f},{by - 40 * s:.1f} L{cx + 42 * s:.1f},{by - 128 * s:.1f}" fill="#eef3f8" stroke="{INK}" stroke-width="4"/>')
    out.append(f'<rect x="{cx - 70 * s:.1f}" y="{by - 40 * s:.1f}" width="{140 * s:.1f}" height="{36 * s:.1f}" rx="6" fill="#d9d4c7" stroke="{INK}" stroke-width="3"/>')
    return "".join(out)


def v6() -> None:
    """Draw the polymer you want; the doser turns it into a dosing program (after Walsh et al. 2020, Fig. 1)."""
    body = []
    want = [("A", 6), ("B", 3), ("C", 5), ("A", 3), ("B", 4)]
    # 1: the polymer you want
    body.append(text(30, 40, "1  Draw it", size=32, weight=700))
    seq = "".join(L * n for L, n in want)
    c, _ = chain(40, 190, seq, r=6.6, gap=13.4, end=True)
    body.append(c)
    # 2: the program, dose size = block length, one an hour
    body.append(text(380, 40, "2  Program it", size=32, weight=700))
    x0, yb = 380, 300
    body.append(f'<path d="M{x0:.1f},{yb} L{x0 + 270:.1f},{yb}" stroke="{RULE}" stroke-width="3"/>')
    for i, (L, n) in enumerate(want):
        x = x0 + 20 + i * 54
        hgt = n * 26
        body.append(f'<rect x="{x:.1f}" y="{yb - hgt:.1f}" width="34" height="{hgt:.1f}" fill="{COL[L]}"/>')
    body.append(text(x0, yb + 42, "dose size, hour by hour", size=28))
    # 3: the doser runs it
    body.append(text(712, 40, "3  Dose it", size=32, weight=700))
    body.append(doser_icon(820, 330, s=1.05))
    body.append(arrow(330, 190, 368, 190, col=INK, w=4, head=12))
    body.append(arrow(660, 180, 720, 180, col=INK, w=4, head=12))
    body.append(text(30, 440, "Dose size sets block length; the schedule sets their order", size=32))
    page("chem_v6", "Draw the polymer, get the dosing program, let the doser run it", "\n".join(body))


if __name__ == "__main__":
    v1(); v2(); v3(); v4(); v5(); v6()
