"""Write poster.html and poster-portrait.html: the multi-doser poster on the first powder-doser poster's layouts.

    python make_poster.py                                  # -> poster.html, poster-portrait.html
    python build.py && python build.py poster-portrait.html  # -> PDF, PNG and checks (type size, overflow)
    (cd .. && python html_to_pptx.py landscape-c/poster.html)  # PowerPoint copy in build/, then cp build/poster.pptx .

Landscape, 54 x 36 in: the first poster's geometry (original/poster.html, from powder-doser-betterposter.pptx):
plum column 0-20.37 in; title top right; one white card across the top row with a heading in each half;
two headings and cards below; footer with the QR code, the authors' headshots with names, and the logos.
Portrait, 36 x 48 in: the first poster's portrait arrangement (powder-doser-poster.pptx, 36 x 46 in): a band
across the top, the title row, the same wide card, two cards below, the footer. The band is taller here because
it carries the pictograph beside the billboard, so the page is 2 in taller.
Headings use the first poster's three-line style: plain, bold, grey, 48 pt.
Provenance (who said what, where each number and picture comes from) is in SOURCES.md, not on the poster.
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUM, YELLOW, INK, GREY = "#31092d", "#fbe2a3", "#000000", "#808080"
CLAUDE = "#d9653b"

AUTHORS = [  # (first, last, headshot, mark)
    ("Ethan", "Webster", "ethan", ""),
    ("Sam", "Charles", "sam", ""),
    ("William", "Mulberry", "will", ""),
    ("Brandon", "Munk", "brandon", ""),
    ("Philip", "Lampkin", "philip", "*"),
    ("Sterling", "Baird", "sterling", ""),
]

# headings: (plain, bold, grey), the first poster's pattern; the cost one is word for word its own
H_CHEM = ("When polymer chains grow dose by dose,", "the dosing schedule sets the polymer", "so chemists dose by hand, hour by hour")
H_COST = ("As scientists build autonomous labs,", "powder dispensing is a major bottleneck", "even with large research budgets")
H_CHAIN = ("We prototyped the doser with an AI agent:", "each prompt in plain words became CAD", "and each result set up the next prompt")
H_HW = ("In our design, three augers share", "one beaker and one balance,", "so nobody would swap augers by hand")

CHAIN = [  # (who, headshot, words before, highlighted words, words after, output image, output caption)
    ("Ethan", "ethan", "“…combine ", "2-3 of the existing dispensing setups on a single base", "…”",
     "assets/out1_concept.jpg", "Tri-star, 45 min later"),
    ("Philip (chemist)", "philip", "“", "what clearance under the doser would be possible?", "”",
     "assets/out2_clearance.jpg", "Room under it, on a stand"),
    ("Ethan", "ethan", "“…create one of the ", "tripod stand adjustable units", " … in Onshape”",
     "assets/out3_legs.jpg", "Leg units, in Onshape"),
]


AR = f'fill="none" stroke="{INK}" stroke-width="0.045" stroke-linecap="round" stroke-linejoin="round"'
AR2 = f'fill="none" stroke="{CLAUDE}" stroke-width="0.045" stroke-linecap="round" stroke-linejoin="round"'
OVERLAYS = []


def overlay(name, left, top, w, h, parts):
    """Arrows and leader lines as their own SVG over the card (page inches as user units), with a PNG twin
    made by render_overlays(), so the PowerPoint copy (html_to_pptx.py) keeps them as pictures."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left} {top} {w} {h}" width="{w * 96:.1f}" height="{h * 96:.1f}">'
           + "".join(parts) + "</svg>\n")
    (HERE / "assets" / f"{name}.svg").write_text(svg)
    OVERLAYS.append((name, w, h))
    return (f'<img class="abs" src="assets/{name}.svg" alt="" style="left:{left}in;top:{top}in;width:{w}in;height:{h}in">')


def render_overlays(dpi=200):
    from playwright.sync_api import sync_playwright
    import os
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"))
        for name, w, h in OVERLAYS:
            pg = b.new_page(viewport={"width": round(w * 96), "height": round(h * 96)}, device_scale_factor=dpi / 96)
            pg.goto((HERE / "assets" / f"{name}.svg").as_uri())
            pg.screenshot(path=str(HERE / "assets" / f"{name}.png"), omit_background=True)
            pg.close()
        b.close()


def heading(h, left, top, width, size=48):
    a, b, c = h
    return (f'<div class="hd" style="left:{left}in;top:{top}in;width:{width}in;font-size:{size}pt">'
            f'<span>{a}</span><br><b>{b}</b><br><span class="q">{c}</span></div>')


def chain_card(left, top, w, h, name="overlay_chain", pw=6.45):
    out = [f'<div class="card" style="left:{left}in;top:{top}in;width:{w}in;height:{h}in"></div>']
    row_h = 3.22
    y = top + 0.33
    px0 = left + 0.33            # prompt bubble
    ox0 = px0 + pw + 0.77        # output image, after the arrow
    ow = w - (ox0 - left) - 0.33
    oh = 2.98
    svg = []
    for i, (who, head, pre, hl, post, img, cap) in enumerate(CHAIN):
        by = y + i * (row_h + 0.11)
        out.append(
            f'<div class="prompt" style="left:{px0:.3f}in;top:{by:.3f}in;width:{pw}in">'
            f'<div class="who"><img src="assets/heads/{head}_round.png" alt=""><span>{who}</span></div>'
            f'<p>{pre}<mark>{hl}</mark>{post}</p></div>')
        out.append(
            f'<figure class="out" style="left:{ox0:.3f}in;top:{by:.3f}in;width:{ow:.3f}in;height:{oh}in">'
            f'<img src="{img}" alt="{cap}"><figcaption>{cap}</figcaption></figure>')
        # the agent's output gets Claude's orange frame (in the overlay, so PowerPoint draws it the same)
        svg.append(f'<rect x="{ox0:.3f}" y="{by:.3f}" width="{ow:.3f}" height="{oh:.3f}" rx="0.14" fill="none" '
                   f'stroke="{CLAUDE}" stroke-width="0.05"/>')
        # prompt -> output
        ay = by + oh / 2
        svg.append(f'<path d="M{px0 + pw + 0.1:.2f},{ay:.2f} L{ox0 - 0.12:.2f},{ay:.2f}" {AR}/>'
                   f'<path d="M{ox0 - 0.32:.2f},{ay - 0.16:.2f} L{ox0 - 0.12:.2f},{ay:.2f} L{ox0 - 0.32:.2f},{ay + 0.16:.2f}" {AR}/>')
        if i < len(CHAIN) - 1:   # output -> next prompt: down from the image, left, down into the next bubble
            ny = by + row_h + 0.11
            x_out = ox0 + ow * 0.18
            x_in = px0 + pw * 0.62
            ym = by + oh + 0.17
            svg.append(f'<path d="M{x_out:.2f},{by + oh + 0.04:.2f} L{x_out:.2f},{ym:.2f} L{x_in:.2f},{ym:.2f} L{x_in:.2f},{ny - 0.06:.2f}" {AR2}/>'
                       f'<path d="M{x_in - 0.14:.2f},{ny - 0.24:.2f} L{x_in:.2f},{ny - 0.06:.2f} L{x_in + 0.14:.2f},{ny - 0.24:.2f}" {AR2}/>')
    out.append(overlay(name, left, top, w, h, svg))
    return "\n".join(out)


def hardware_card(left, top, w, h, name="overlay_hardware"):
    out = [f'<div class="card" style="left:{left}in;top:{top}in;width:{w}in;height:{h}in"></div>']
    ih = 8.85
    iw = ih * 2188 / 2300
    ix, iy = left + 0.2, top + 0.3
    out.append(f'<img class="abs" src="../panels/assets/tristar_balance_clean.jpg" alt="Design render of the three-auger doser '
               f'over one beaker on one balance" style="left:{ix:.3f}in;top:{iy:.3f}in;width:{iw:.3f}in;height:{ih:.3f}in">')
    # badges at the auger tips (fractions of the render, from panels/p3_design.html)
    svg = []
    for L, fx, fy, col in (("A", 0.4845, 0.038, "#ec4647"), ("B", 0.1503, 0.1251, "#257de0"), ("C", 0.8381, 0.0819, "#00b894")):
        cx, cy = ix + fx * iw, iy + fy * ih   # badges drawn in the overlay, so PowerPoint gets them as they look here
        svg.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="0.305" fill="#ffffff" stroke="{col}" stroke-width="0.11"/>'
                   f'<text x="{cx:.3f}" y="{cy + 0.165:.3f}" text-anchor="middle" font-family="Lato, PosterSans, Arial, sans-serif" '
                   f'font-weight="900" font-size="0.47" fill="#191919">{L}</text>')
    svg += dosing_steps(out, ix, iy, iw, ih)
    lx = left + iw + 0.55
    labels = [
        (0.10, '<b>Three augers,</b><br>one per powder', None),
        (0.4348, 'into <b>one beaker</b>', (0.5018, 0.4348)),
        (0.7783, 'on <b>one balance</b>', (0.6079, 0.7783)),
    ]
    for fy, html, pt in labels:
        y = iy + fy * ih
        out.append(f'<div class="lab" style="left:{lx:.3f}in;top:{y - 0.30:.3f}in;width:{left + w - lx - 0.2:.3f}in">{html}</div>')
        if pt:
            x1, y1 = ix + pt[0] * iw, iy + pt[1] * ih
            svg.append(f'<path d="M{lx - 0.12:.3f},{y1:.3f} L{x1:.3f},{y1:.3f}" fill="none" stroke="#666666" stroke-width="0.03"/>'
                       f'<circle cx="{x1:.3f}" cy="{y1:.3f}" r="0.09" fill="#666666"/>')
    # the price, set the way the first poster set it ($200 + $1500 (scale))
    out.append(f'<div class="price" style="left:{left + 0.45:.3f}in;top:{iy + ih + 0.18:.3f}in;width:{w - 0.9:.3f}in">'
               f'<b>≈ $860</b> <span class="q">+ $1500 (scale)</span></div>')
    out.append(overlay(name, left, top, w, h, svg))
    return "\n".join(out)


def arrowhead(tip, d, length=0.27, half=0.14, col=PLUM):
    """A filled arrowhead with its point at tip, pointing along the unit vector d (page inches)."""
    import math
    nx, ny = -d[1], d[0]
    bx, by = tip[0] - length * d[0], tip[1] - length * d[1]
    return (f'<path d="M{tip[0]:.3f},{tip[1]:.3f} L{bx + half * nx:.3f},{by + half * ny:.3f} '
            f'L{bx - half * nx:.3f},{by - half * ny:.3f} Z" fill="{col}"/>')


def unit(dx, dy):
    import math
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def dosing_steps(out, ix, iy, iw, ih):
    """The dosing animation's three steps (1 Tilt, 2 Rotate, 3 Tap), drawn on the render for readers who won't watch
    it, the way the first poster labelled its doser (Rotation, Tapping, Tilt): a plum arrow at each motion, a numbered
    plum disc and the step's name beside it. Tilt is shown on C, whose tube end and actuator are in view; Rotate and Tap
    on A, whose gear and red solenoid are in view. All three augers have all three. Positions are fractions of the
    render (panels/assets/tristar_balance_clean.jpg). Returns SVG for the overlay; appends the names (live text) to out."""
    import math
    at = lambda fx, fy: (ix + fx * iw, iy + fy * ih)
    stroke = f'fill="none" stroke="{PLUM}" stroke-width="0.065" stroke-linecap="round" stroke-linejoin="round"'
    svg = []

    # 1 Tilt: C's tube end swings up from lying flat (a curved arrow beside it)
    s0, c1, e0 = at(0.838, 0.352), at(0.912, 0.272), at(0.818, 0.192)
    d = unit(e0[0] - c1[0], e0[1] - c1[1])
    b = (e0[0] - 0.25 * d[0], e0[1] - 0.25 * d[1])
    svg.append(f'<path d="M{s0[0]:.3f},{s0[1]:.3f} Q{c1[0]:.3f},{c1[1]:.3f} {b[0]:.3f},{b[1]:.3f}" {stroke}/>')
    svg.append(arrowhead(e0, d))

    # 2 Rotate: a ring round A's tube near its top, with an arrowhead (the auger turns)
    t0, t1 = at(0.465, 0.29), at(0.395, 0.02)            # A's tube axis, bottom to top
    u = unit(t1[0] - t0[0], t1[1] - t0[1])
    n = (-u[1], u[0]) if -u[1] > 0 else (u[1], -u[0])     # across the tube, pointing right
    cx, cy = at(0.4163, 0.097)
    a_, b_ = 0.42, 0.13
    P = lambda th: (cx + a_ * math.cos(th) * n[0] + b_ * math.sin(th) * u[0],
                    cy + a_ * math.cos(th) * n[1] + b_ * math.sin(th) * u[1])
    th0, th1 = math.radians(-62), math.radians(206)    # the arrowhead ends at the left, away from badge A
    pts = [P(th0 + (th1 - th0) * k / 48) for k in range(49)]
    svg.append('<path d="M' + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + f'" {stroke}/>')
    tang = (-a_ * math.sin(th1) * n[0] + b_ * math.cos(th1) * u[0], -a_ * math.sin(th1) * n[1] + b_ * math.cos(th1) * u[1])
    d = unit(*tang)
    tip = (pts[-1][0] + 0.2 * d[0], pts[-1][1] + 0.2 * d[1])
    svg.append(arrowhead(tip, d, 0.25, 0.13))

    # 3 Tap: A's solenoid knocks its plunger into the tube (a short arrow along it, pointing at the tube)
    a0, a1 = at(0.552, 0.198), at(0.487, 0.198)
    d = unit(a1[0] - a0[0], a1[1] - a0[1])
    svg.append(f'<path d="M{a0[0]:.3f},{a0[1]:.3f} L{a1[0] - 0.22 * d[0]:.3f},{a1[1]:.3f}" {stroke}/>')
    svg.append(arrowhead(a1, d, 0.25, 0.13))

    # numbered discs and names; a thin leader where the name sits away from its arrow
    r = 0.25
    for num, word, fx, fy, lead in (("1", "Tilt", 0.892, 0.252, None),
                                    ("2", "Rotate", 0.108, 0.040, (0.364, 0.060, 0.377, 0.093)),
                                    ("3", "Tap", 0.545, 0.113, (0.566, 0.145, 0.556, 0.186))):
        x0, yc = at(fx, fy)
        svg.append(f'<circle cx="{x0 + r:.3f}" cy="{yc:.3f}" r="{r}" fill="{PLUM}"/>'
                   f'<text x="{x0 + r:.3f}" y="{yc + 0.125:.3f}" text-anchor="middle" font-family="Lato, PosterSans, Arial, sans-serif" '
                   f'font-weight="900" font-size="0.36" fill="#ffffff">{num}</text>')
        out.append(f'<div class="lab step" style="left:{x0 + 2 * r + 0.1:.3f}in;top:{yc - 0.30:.3f}in"><b>{word}</b></div>')
        if lead:
            p0, p1 = at(lead[0], lead[1]), at(lead[2], lead[3])
            svg.append(f'<path d="M{p0[0]:.3f},{p0[1]:.3f} L{p1[0]:.3f},{p1[1]:.3f}" fill="none" stroke="#666666" stroke-width="0.03"/>')
    return svg


def footer(left=22.75, right=51.47, top=30.6):
    """QR code and address at the left, headshots with names in the middle, the logos at the right."""
    out = []
    qx, qy, qs = left, top + 0.15, 2.75
    out.append(f'<img class="abs" src="assets/qr_project_page.svg" alt="QR code: vertical-cloud-lab.github.io/powder-doser" '
               f'style="left:{qx}in;top:{qy:.3f}in;width:{qs}in;height:{qs}in">')
    out.append(f'<div class="url" style="left:{qx + qs + 0.3:.3f}in;top:{qy + 0.18:.3f}in;width:3.6in">Project page<br>'
               f'<b>vertical-cloud-lab<br>.github.io/<br>powder-doser</b></div>')
    lw = 5.72                       # VCL logo width; BYU's sits centred under it
    lx = right - lw
    x0, x1 = left + 7.0, lx - 0.6
    tw = (x1 - x0) / len(AUTHORS)
    ps = 2.15
    for i, (first, last, head, mark) in enumerate(AUTHORS):
        tx = x0 + i * tw
        out.append(f'<img class="head" src="assets/heads/{head}.jpg" alt="{first} {last}" '
                   f'style="left:{tx + (tw - ps) / 2:.3f}in;top:{top}in;width:{ps}in;height:{ps}in">')
        nm = f'<b>{first}</b><br>{last}{mark}'
        out.append(f'<div class="name" style="left:{tx:.3f}in;top:{top + ps + 0.08:.3f}in;width:{tw:.3f}in">{nm}</div>')
    out.append(f'<div class="affil" style="left:{x0:.3f}in;top:{top + 3.4:.3f}in;width:{x1 - x0:.3f}in">'
               'Mechanical Engineering, Brigham Young University · *Chemistry, University of Utah</div>')
    ac = (x0 + x1) / 2              # HIYER asks for the program to be acknowledged; same axis as the affiliation
    out.append(f'<div class="affil" style="left:{ac - 13:.3f}in;top:{top + 3.93:.3f}in;width:26in">'
               'This work was performed within the High Impact BYU Experiential Research (HIYER) program, '
               'BYU Department of Mechanical Engineering.</div>')
    out.append(f'<img class="abs" src="assets/vcl_logo.png" alt="Vertical Cloud Laboratory" '
               f'style="left:{lx:.3f}in;top:{top + 0.15:.3f}in;width:{lw}in;height:1.551in">')
    out.append(f'<img class="abs" src="assets/byu_logo.png" alt="Brigham Young University" '
               f'style="left:{lx + (lw - 3.52) / 2:.3f}in;top:{top + 2.0:.3f}in;width:3.52in;height:1.775in">')
    return "\n".join(out)


PICTO_ALT = ('A dose of A or B every hour. Two 24-hour strips from 8 AM to 8 AM. By hand, dosing stops after work. '
             'With the doser, dosing would continue overnight while the chemist sleeps.')
CHEM_ALT = ('Three dosing schedules with the same powders A, B and C: all at once gives a mixed chain; one after another '
            'gives three long blocks; taking turns hourly gives six short blocks')
COST_ALT = ('Commercial powder dispensers at $75k, $100k and $300k, and a $500 trickler with a $1,500 balance, which jams '
            'on fine powders')
BILL = ('We designed a <strong>three-powder doser</strong> to <strong class="tw">run overnight</strong>')
TITLE = 'Generative prototyping of a three-feed{br}powder doser for self-driving chemistry labs'
CARD_H, LOW_H = 10.8813, 10.5267       # the first poster's card heights
P0_SVG = "../panels/out/p0_pictograph_c.svg"
# Landscape plum column: the billboard, then the pictograph PIC_GAP below its last line. No status line under the
# billboard ("no need for 'not built yet'", PR 227, 5 Dec 2026), so the pictograph takes its room. The two together
# sit in the middle of the column. A billboard with more lines starts higher (set BILL_LINES); the pictograph stays.
PIC_TOP, PIC_GAP = 13.935, 1.6
BILL_PT, BILL_LINES = 125, 3
BILL_TOP = round(PIC_TOP - PIC_GAP - BILL_LINES * BILL_PT * 1.13 / 72, 2)     # 6.45 in for three lines
PORTRAIT_PIC_H = 14.03                 # the pictograph's height in the portrait's band, which keeps its height


def p0_size() -> tuple[float, float]:
    """The pictograph's print size (in), from its panel page: make_panels.py sets the height its rows need."""
    import re
    m = re.search(r'data-w="([\d.]+)" data-h="([\d.]+)"', (HERE.parent / "panels" / "p0_pictograph_c.html").read_text())
    return float(m.group(1)), float(m.group(2))


def top_card(left, top, w, chem_x, cost_x):
    """One white card, chemistry in the left half and the cost comparison in the right half."""
    return "\n".join([
        f'<div class="card" style="left:{left}in;top:{top:.4f}in;width:{w:.4f}in;height:{CARD_H}in"></div>',
        heading(H_CHEM, chem_x + 0.04, top + 0.516, 13.9),
        f'<img class="abs" src="../panels/out/chem_v3.svg" alt="{CHEM_ALT}" '
        f'style="left:{chem_x:.3f}in;top:{top + 3.536:.3f}in;width:13.40in;height:7.05in">',
        heading(H_COST, cost_x - 0.15, top + 0.516, 14.56),
        f'<img class="abs" src="../figures/bottleneck_panel.png" alt="{COST_ALT}" '
        f'style="left:{cost_x:.3f}in;top:{top + 3.586:.3f}in;width:14.0in;height:7.2in">',
    ])


def poster_landscape() -> str:
    """54 x 36 in, the first poster's landscape geometry: plum column at the left, cards at the right."""
    body = []
    pw, ph = p0_size()
    body.append('<div class="plum" style="left:0;top:0;width:20.37in;height:36in"></div>')
    body.append(f'<h1 class="bill" style="left:1.42in;top:{BILL_TOP}in;width:18.6in">{BILL}</h1>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:1.30in;top:{PIC_TOP:.3f}in;width:{pw}in;height:{ph}in">')
    body.append(f'<h2 class="title" style="left:22.75in;top:0.62in;width:29in">{TITLE.format(br="<br>")}</h2>')
    body.append(top_card(22.75, 4.664, 28.7165, 23.10, 37.05))
    body.append(heading(H_CHAIN, 22.62, 16.30, 14.2))
    body.append(chain_card(22.75, 19.136, 13.2917, LOW_H))
    body.append(heading(H_HW, 38.51, 16.30, 13.9))
    body.append(hardware_card(38.51, 19.136, 12.96, LOW_H))
    body.append(footer())
    return "\n".join(body)


def poster_portrait() -> str:
    """36 x 48 in, the first poster's portrait arrangement: a plum band across the top (here with the pictograph
    beside the billboard, as the landscape keeps it in the plum column), the title row, one wide card with two
    halves, two cards below, and the footer."""
    L, R = 1.84, 34.16
    cw = R - L
    # the pictograph with its roomier rows, set at 91 % so the band (and the page) keep their height; its smallest
    # words (32 pt in the panel) print at 29 pt here
    pw0, ph0 = p0_size()
    pic_h, pad = PORTRAIT_PIC_H, 0.28
    pic_w = pw0 * pic_h / ph0
    band = pic_h + 2 * pad
    body = [f'<div class="plum" style="left:0;top:0;width:36in;height:{band:.3f}in"></div>']
    px = R - pic_w
    bill_pt = 104
    bill_h = 3 * bill_pt * 1.13 / 72
    by = (band - bill_h) / 2          # no status line under it any more: the billboard is centred in the band
    body.append(f'<h1 class="bill" style="left:{L}in;top:{by:.3f}in;width:{px - 0.55 - L:.3f}in;font-size:{bill_pt}pt">{BILL}</h1>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:{px:.3f}in;top:{pad}in;width:{pic_w:.3f}in;height:{pic_h}in">')
    ty = band + 0.36
    body.append(f'<h2 class="title" style="left:{L}in;top:{ty:.3f}in;width:{cw:.3f}in">{TITLE.format(br=" ").replace("powder doser ", "powder doser<br>")}</h2>')
    T = ty + 2 * 80 * 1.15 / 72 + 0.30   # (0.12 in less than before, for the HIYER line at the foot)
    w1, gap2 = 16.0, 1.2              # chain card, gap; the hardware card takes the rest
    x2 = L + w1 + gap2
    # top card: chemistry inset like the landscape's; the cost half lines up with the hardware card below
    body.append(top_card(L, T, cw, L + 0.40, x2 + 0.15))
    hb = T + CARD_H + 0.62
    cy = hb + 2.836
    body.append(heading(H_CHAIN, L - 0.13, hb, w1))
    body.append(chain_card(L, cy, w1, LOW_H, name="overlay_chain_portrait", pw=8.5))
    body.append(heading(H_HW, x2, hb, R - x2))
    body.append(hardware_card(x2, cy, R - x2, LOW_H, name="overlay_hardware_portrait"))
    body.append(footer(L, R, cy + LOW_H + 0.40))
    return "\n".join(body)


def css(w, h) -> str:
    return f"""
@page {{ size: {w}in {h}in; margin: 0; }}
@font-face {{ font-family: "PosterSans"; font-weight: 300; src: url("../fonts/PosterSans-Light.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 400; src: url("../fonts/PosterSans-Regular.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 400; font-style: italic; src: url("../fonts/PosterSans-Italic.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 700; src: url("../fonts/PosterSans-Bold.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 900; src: url("../fonts/PosterSans-Black.woff2") format("woff2"); }}
html, body {{ margin: 0; padding: 0; background: #8c8c8c; }}
.poster-page {{ position: relative; width: {w}in; height: {h}in; overflow: hidden; background: #fff; color: {INK};
               font-family: "PosterSans", "Lato", sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
@media screen {{ .poster-page {{ transform-origin: 0 0; transform: scale(var(--preview-scale, 1)); }} }}
.poster-page > * {{ position: absolute; margin: 0; box-sizing: border-box; }}
.abs {{ position: absolute; object-fit: contain; }}
.plum {{ background: {PLUM}; }}
.bill {{ font-size: 125pt; line-height: 1.13; font-weight: 400; color: #fff; }}
.bill strong {{ font-weight: 900; white-space: nowrap; }}
.bill .tw {{ color: {YELLOW}; }}
.status {{ font-size: 60pt; font-weight: 700; color: #eee6ed; line-height: 1.15; }}
.title {{ font-size: 80pt; font-weight: 700; line-height: 1.15; color: {INK}; }}
.card {{ background: #fff; box-shadow: 0.0884in 0.0884in 0.7917in rgba(0,0,0,0.10); }}
.hd {{ line-height: 1.33; color: {INK}; white-space: nowrap; }}
.hd b {{ font-weight: 700; }}
.q {{ color: {GREY}; }}
.prompt {{ background: #f4f4f4; border-radius: 0.28in; padding: 0.22in 0.3in 0.26in; }}
.prompt .who {{ display: flex; align-items: center; gap: 0.18in; font-size: 30pt; font-weight: 700; line-height: 1; margin-bottom: 0.14in; }}
.prompt .who img {{ width: 0.72in; height: 0.72in; border-radius: 50%; object-fit: cover; }}
.prompt p {{ margin: 0; font-size: 32pt; line-height: 1.28; }}
.prompt mark {{ background: #fff1a8; color: inherit; padding: 0 0.04in; }}
.out {{ margin: 0; border-radius: 0.14in; overflow: hidden; background: #fff; }}
.out img {{ width: 100%; height: 100%; object-fit: contain; display: block; }}
.out figcaption {{ position: absolute; left: 0; right: 0; bottom: 0; background: rgba(255,255,255,0.92); font-size: 30pt; white-space: nowrap;
                   font-weight: 700; line-height: 1.2; padding: 0.06in 0.16in 0.1in; }}
.lab {{ font-size: 36pt; line-height: 1.2; white-space: nowrap; }}
.price {{ font-size: 44pt; line-height: 1.2; }}
.url {{ font-size: 30pt; line-height: 1.2; }}
.head {{ object-fit: cover; }}
.name {{ font-size: 32pt; line-height: 1.12; text-align: center; }}
.affil {{ font-size: 30pt; line-height: 1.2; text-align: center; white-space: nowrap; }}
"""


def page(body, w, h, title) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<!-- Made by make_poster.py on the first powder-doser poster's layout. Edit that, not this file.
     Sources for every word, number and picture: SOURCES.md. -->
<style>{css(w, h)}</style>
</head>
<body>
<main class="poster-page">
{body}
</main>
<script>
// fit the poster to the window on screen; printing uses the real size
function fit() {{ const s = Math.min(innerWidth / ({w} * 96), innerHeight / ({h} * 96)); document.documentElement.style.setProperty('--preview-scale', s); }}
if (!matchMedia('print').matches) {{ addEventListener('resize', fit); fit(); }}
</script>
</body>
</html>
"""


def main() -> None:
    (HERE / "poster.html").write_text(page(poster_landscape(), 54, 36,
        "We designed a three-powder doser to run overnight (multi-doser poster C, landscape, 54 x 36 in)"))
    (HERE / "poster-portrait.html").write_text(page(poster_portrait(), 36, 48,
        "We designed a three-powder doser to run overnight (multi-doser poster C, portrait, 36 x 48 in)"))
    render_overlays()
    print("wrote poster.html, poster-portrait.html and", ", ".join(n for n, _, _ in OVERLAYS))


if __name__ == "__main__":
    main()
