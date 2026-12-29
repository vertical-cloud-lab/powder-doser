"""Other ways to draw the plum column's pictograph (by hand vs. with the doser), for poster C.

    python make_pictograph_options.py        # -> ../panels/p0c_clocks.html, p0c_mass.html, p0c_simple.html
    (cd ../panels && python build_panels.py p0c_clocks.html p0c_mass.html p0c_simple.html --dpi 200)
    python make_options.py --build picto-clocks picto-mass picto-simple   # each in the poster, at HIYER's size

Asked for on PR 227 (Ethan, 10 Dec 2026): "Also provide some other options for that graphic. This will be printed very
small". Same example as the poster's pictograph (../panels/make_panels.py, p0_pictograph_c): a dose of A or B every hour
from 8 AM; by hand the last dose is at 5 PM (10 doses), the doser keeps going (24). An illustration, not data. Every word
is white or the poster's yellow, none grey, and the smallest is 32 pt at the 54 x 36 in poster's size. Each is as wide as
the poster's pictograph (17.76 in) and no taller.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANELS = HERE.parent / "panels"
sys.path.insert(0, str(PANELS))
import cartoon as ct  # noqa: E402
import make_panels as mpn  # noqa: E402
from svgkit import PT_PER_IN, esc, page, text_width  # noqa: E402

W_IN = mpn.P0_W_IN                      # 17.76 in, the poster's pictograph
W = W_IN * PT_PER_IN
PLUM, DAY, NIGHT, WARM, RULE = mpn.PLUM, mpn.PLUM_DAY, mpn.PLUM_NIGHT, mpn.WARM, "#6d4a69"
DOSE = (mpn.A_D, mpn.B_D)
LAB_END = 10                            # 6 PM: the last dose by hand is at 5 PM


def header(y=56.0) -> list[str]:
    """'For example, a dose of (A) or (B) every hour', as on the poster's pictograph."""
    out, x = [], 50.0
    for txt, wt, col in mpn.P0_C_HEAD:
        if wt == 0:
            out.append(mpn.letter_badge(x + 24, y - 11, txt, col=col, r=22.0, size=32))
            x += 48
            continue
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="32" font-weight="{wt}" style="fill:{col};white-space:pre">{esc(txt)}</text>')
        x += text_width(txt, 32, wt)
    return out


def t(x, y, s, size=32, weight=400, fill="#ffffff", anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'style="fill:{fill};white-space:pre">{esc(s)}</text>')


# ---------------------------------------------------------------- two 24-hour clocks
def clocks() -> str:
    body = header()
    R = 250.0
    cy = 140 + 70 + R + 40
    for i, (name, tally, col, n) in enumerate((("By hand", "stops after work", "#ffffff", LAB_END),
                                                ("With the doser", "can continue overnight", WARM, 24))):
        cx = W / 4 + (i * W / 2) + (12 if i == 0 else -12)
        body.append(t(cx, 168, name, 54, 900, anchor="middle"))
        ang = lambda h: math.radians(-90 + h * 15)          # 8 AM at the top, clockwise
        P = lambda h, r: (cx + r * math.cos(ang(h)), cy + r * math.sin(ang(h)))
        # day and night as two sectors of the dial
        for h0, h1, fill in ((0, LAB_END, DAY), (LAB_END, 24, NIGHT)):
            x0, y0 = P(h0, R)
            x1, y1 = P(h1, R)
            large = 1 if (h1 - h0) > 12 else 0
            body.append(f'<path d="M{cx:.1f},{cy:.1f} L{x0:.1f},{y0:.1f} A{R:.1f},{R:.1f} 0 {large} 1 {x1:.1f},{y1:.1f} Z" fill="{fill}"/>')
        body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="none" stroke="{RULE}" stroke-width="4"/>')
        # one dot per hour: a dose (A or B) or an empty ring
        for h in range(24):
            x, y = P(h + 0.5, R - 42)
            if h < n:
                body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{DOSE[h % 2]}"/>')
            else:
                body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="none" stroke="{RULE}" stroke-width="4"/>')
        # sun in the day, moon in the night
        sx, sy = P(LAB_END / 2, R * 0.52)
        body.append(ct.sun(sx, sy, 20))
        mx, my = P((LAB_END + 24) / 2, R * 0.52)
        body.append(ct.moon(mx, my, 24, WARM, NIGHT))
        # times round the outside
        for h, lab, anc, dx, dy in ((0, "8 AM", "middle", 0, -22), (12, "8 PM", "middle", 0, 50)):
            x, y = P(h, R)
            body.append(t(x + dx, y + dy, lab, 32, 400, anchor=anc))
        body.append(t(cx, cy + R + 118, tally, 44, 900, col, "middle"))
    h_in = round((cy + R + 160) / PT_PER_IN, 3)
    return page("Two 24-hour clocks: by hand the doses stop after work; with the doser they can continue overnight",
                W_IN, h_in, "\n".join(body), bg=PLUM)


# ---------------------------------------------------------------- powder added over a day and a night
def mass() -> str:
    body = header()
    xa, xb = 150.0, W - 70.0
    sx = (xb - xa) / 24
    X = lambda h: xa + h * sx
    top, bot = 250.0, 960.0
    step = (bot - top - 40) / 24
    # day and night bands, sun and moon over them
    body.append(f'<rect x="{X(0):.1f}" y="{top:.1f}" width="{X(LAB_END) - X(0):.1f}" height="{bot - top:.1f}" fill="{DAY}"/>')
    body.append(f'<rect x="{X(LAB_END):.1f}" y="{top:.1f}" width="{X(24) - X(LAB_END):.1f}" height="{bot - top:.1f}" fill="{NIGHT}"/>')
    body.append(ct.sun(X(LAB_END / 2), 175, 20))
    body.append(ct.moon(X((LAB_END + 24) / 2), 175, 24, WARM, PLUM))
    # axes
    body.append(f'<path d="M{xa:.1f},{top - 10:.1f} L{xa:.1f},{bot:.1f} L{xb:.1f},{bot:.1f}" fill="none" stroke="#ffffff" stroke-width="4"/>')
    body.append(f'<text transform="translate({xa - 34:.1f},{(top + bot) / 2:.1f}) rotate(-90)" text-anchor="middle" font-size="36" '
                f'font-weight="700" style="fill:#ffffff">Powder added</text>')
    for h, lab in ((0, "8 AM"), (4, "12 PM"), (8, "4 PM"), (12, "8 PM"), (16, "12 AM"), (20, "4 AM"), (24, "8 AM")):
        body.append(f'<path d="M{X(h):.1f},{bot:.1f} L{X(h):.1f},{bot + 12:.1f}" stroke="#ffffff" stroke-width="4"/>')
        body.append(t(X(h), bot + 52, lab, 32, 400, anchor="middle" if 0 < h < 24 else ("start" if h == 0 else "end")))

    def stairs(n, col, w):
        """A step up at each dose (riser in the powder's colour), level in between."""
        out, y = [], bot
        for h in range(24):
            x0, x1 = X(h), X(h + 1)
            if h < n:
                out.append(f'<path d="M{x0:.1f},{y:.1f} L{x0:.1f},{y - step:.1f}" stroke="{DOSE[h % 2]}" stroke-width="{w + 4}" stroke-linecap="round"/>')
                y -= step
            out.append(f'<path d="M{x0:.1f},{y:.1f} L{x1:.1f},{y:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
        return out, y

    s1, y1 = stairs(LAB_END, "#ffffff", 7)
    s2, y2 = stairs(24, WARM, 7)
    body += s2 + s1
    body.append(t(X(23.6), y1 - 80, "By hand", 48, 900, anchor="end"))
    body.append(t(X(23.6), y1 - 22, "stops after work", 40, 700, anchor="end"))
    body.append(t(X(LAB_END + 0.6), y2 + 16, "With the doser", 48, 900, WARM))
    body.append(t(X(LAB_END + 0.6), y2 + 74, "can continue overnight", 40, 700, WARM))
    h_in = round((bot + 100) / PT_PER_IN, 3)
    return page("Powder added over a day and a night: by hand it stops after work; with the doser it can continue overnight",
                W_IN, h_in, "\n".join(body), bg=PLUM)


# ---------------------------------------------------------------- the poster's strips, bigger and simpler
def simple() -> str:
    body = header()
    xa, xb = 84.0, W - 84.0
    sx = (xb - xa) / 24
    X = lambda h: xa + h * sx
    body.append(ct.sun(X(LAB_END / 2), 140, 20))
    body.append(ct.moon(X((LAB_END + 24) / 2), 140, 24, WARM, PLUM))
    for h, lab in ((0, "8 AM"), (4, "12 PM"), (8, "4 PM"), (12, "8 PM"), (16, "12 AM"), (20, "4 AM"), (24, "8 AM")):
        body.append(t(X(h), 222, lab, 36, 400, anchor="middle"))
    hs = 250.0

    def strip(ys, cid):
        x0, x1 = X(0) - 34, X(24) + 34
        return (f'<clipPath id="{cid}"><rect x="{x0:.1f}" y="{ys:.1f}" width="{x1 - x0:.1f}" height="{hs:.1f}" rx="24"/></clipPath>'
                f'<g clip-path="url(#{cid})"><rect x="{x0:.1f}" y="{ys:.1f}" width="{X(LAB_END) - x0:.1f}" height="{hs:.1f}" fill="{DAY}"/>'
                f'<rect x="{X(LAB_END):.1f}" y="{ys:.1f}" width="{x1 - X(LAB_END):.1f}" height="{hs:.1f}" fill="{NIGHT}"/></g>')

    def dots(ys, n):
        out = []
        cy = ys + hs - 62
        for h in range(24):
            if h < n:
                out.append(f'<circle cx="{X(h + 0.5):.1f}" cy="{cy:.1f}" r="19" fill="{DOSE[h % 2]}"/>')
            else:
                out.append(f'<circle cx="{X(h + 0.5):.1f}" cy="{cy:.1f}" r="12" fill="none" stroke="#8d6a89" stroke-width="4"/>')
        return out

    def home(cx, floor):
        return ct.house(cx, floor, 150, 110, stroke="#ffffff") + ct.sleeper_in_bed(cx + 2, floor - 8, 0.5)

    y1 = 330.0
    body.append(t(X(0) - 34, y1 - 30, "By hand", 60, 900))
    body.append(t(X(24) + 34, y1 - 30, "stops after work", 60, 900, anchor="end"))
    body.append(strip(y1, "s1"))
    body.append(t(X(5), y1 + 92, "doses by day", 40, 700, anchor="middle"))
    body.append(t(X(14.2), y1 + 92, "no doses", 40, 700, anchor="middle"))
    body.append(home(X(21.0), y1 + 150))
    body += dots(y1, LAB_END)

    y2 = y1 + hs + 150
    body.append(t(X(0) - 34, y2 - 30, "With the doser", 60, 900))
    body.append(t(X(24) + 34, y2 - 30, "can continue overnight", 54, 900, WARM, "end"))
    body.append(strip(y2, "s2"))
    body.append(t(X(5), y2 + 92, "you load it", 40, 700, anchor="middle"))
    body.append(mpn.icon_tristar(X(12.6) - 78, y2 + 24, 0.98, colors=(mpn.A_D, mpn.B_D, mpn.C_D), ink="#e8dfe7", glass=RULE))
    body.append(t(X(16.6), y2 + 92, "it doses", 40, 700, WARM, "middle"))
    body.append(home(X(21.0), y2 + 150))
    body += dots(y2, 24)
    h_in = round((y2 + hs + 48) / PT_PER_IN, 3)
    return page("By hand the doses stop after work; with the doser they can continue overnight (simpler strips)",
                W_IN, h_in, "\n".join(body), bg=PLUM)


def main() -> None:
    for name, fn in (("p0c_clocks", clocks), ("p0c_mass", mass), ("p0c_simple", simple)):
        (PANELS / f"{name}.html").write_text(fn())
        print(f"wrote ../panels/{name}.html")


if __name__ == "__main__":
    main()
