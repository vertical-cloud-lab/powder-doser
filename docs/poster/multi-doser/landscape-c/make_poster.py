"""Write poster.html and poster-portrait.html: the multi-doser poster on the first powder-doser poster's layouts.

    python make_poster.py                                  # -> poster.html, poster-portrait.html
    python build.py && python build.py poster-portrait.html  # -> PDF, PNG and checks (type size, overflow)
    (cd .. && python html_to_pptx.py landscape-c/poster.html)  # PowerPoint copy in build/, then cp build/poster.pptx .

Landscape, 54 x 36 in: the first poster's geometry (original/poster.html, from powder-doser-betterposter.pptx):
plum column 0-20.37 in; one white card across the top row with a heading in each half; two headings and cards
below; footer with the QR code, the authors' headshots with names, and the logos. The first poster had its starship
banner above the top card; this one has no title row (Sterling, PR 227, 5 Dec 2026): the billboard is the title, so
the cards start 2 in from the top. The billboard ends "could allow chemists to go home at night" since 10 Dec 2026
(Ethan; Sterling's line, option 4 of billboard-options/); before that, "could be an answer to chemists' prayers".
Portrait, 36 x 48 in: the first poster's portrait arrangement (powder-doser-poster.pptx, 36 x 46 in): a band
across the top, the same wide card, two cards below, the footer (again no title row). The band is taller here
because it carries the pictograph beside the billboard, so the page is 2 in taller.
Headings use the first poster's three-line style: plain, bold, grey, 48 pt.
HIYER's size (26.7 x 20 in, 4:3): poster-4x3.html is the landscape laid out in that shape at 9/5 of its size, 48.06 x 36 in,
and fit_hiyer.py scales it onto the slide (fit_hiyer.py --portrait does the same for the portrait, upright).
Provenance (who said what, where each number and picture comes from) is in SOURCES.md, not on the poster.
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUM, YELLOW, INK, GREY = "#31092d", "#fbe2a3", "#000000", "#808080"
CLAUDE = "#d9653b"

AUTHORS = [  # (first, last, headshot, affiliation mark: AFFILS' superscript number)
    ("Ethan", "Webster", "ethan", "¹"),
    ("Sam", "Charles", "sam", "¹"),
    ("William", "Mulberry", "will", "¹"),
    ("Brandon", "Munk", "brandon", "¹"),
    ("Philip", "Lampkin", "philip", "²"),
    ("Sterling", "Baird", "sterling", "¹"),
]
# Numbered affiliations, as in a paper's byline. Until 10 Dec 2026 only Philip had a mark, an asterisk, which on an
# author's name usually means the corresponding author (Ethan asked on PR 227 whether it was the standard way).
AFFILS = "¹Mechanical Engineering, Brigham Young University · ²Chemistry, University of Utah"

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
    out = [f'<div class="card" style="left:{left}in;top:{top:.3f}in;width:{w}in;height:{h:.3f}in"></div>']
    row_h = (h - 0.88) / 3       # three rows, 0.33 in from the card's top and bottom and 0.11 in apart (3.22 at LOW_H)
    y = top + 0.33
    px0 = left + 0.33            # prompt bubble
    ox0 = px0 + pw + 0.77        # output image, after the arrow
    ow = w - (ox0 - left) - 0.33
    oh = row_h - 0.24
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
    out = [f'<div class="card" style="left:{left}in;top:{top:.3f}in;width:{w}in;height:{h:.3f}in"></div>']
    # the render takes the card's height above the price (8.85 in at LOW_H) as long as the labels keep 3.7 in at
    # the right; any height left over goes above and below it
    ih = min(h - 1.677, (w - 4.45) * 2300 / 2188)
    iw = ih * 2188 / 2300
    ix, iy = left + 0.2, top + 0.3 + (h - 1.677 - ih) / 2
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


def footer(left=22.75, right=51.47, top=30.6, ps=2.15, lw=5.72, affil_w=None):
    """QR code and address at the left, headshots with names in the middle, the logos at the right. ps is the
    headshots' side, lw the VCL logo's width (BYU's scales with it), affil_w the affiliation line's box (default: the
    width of the names), all in inches."""
    out = []
    qx, qy, qs = left, top + 0.15, 2.75
    out.append(f'<img class="abs" src="{QR_ASSET}" alt="QR code: {QR_URL.split("//")[1]}" '
               f'style="left:{qx}in;top:{qy:.3f}in;width:{qs}in;height:{qs}in">')
    out.append(f'<div class="url" style="left:{qx + qs + 0.3:.3f}in;top:{qy + 0.18:.3f}in;width:3.6in">{QR_LABEL}</div>')
    lk = lw / 5.72                  # VCL logo width (5.72 in on the 54 x 36 in poster); BYU's sits centred under it
    lx = right - lw
    x0, x1 = left + 7.0, lx - 0.6
    tw = (x1 - x0) / len(AUTHORS)
    for i, (first, last, head, mark) in enumerate(AUTHORS):
        tx = x0 + i * tw
        out.append(f'<img class="head" src="assets/heads/{head}.jpg" alt="{first} {last}" '
                   f'style="left:{tx + (tw - ps) / 2:.3f}in;top:{top}in;width:{ps}in;height:{ps}in">')
        nm = f'<b>{first}</b><br>{last}{mark}'
        out.append(f'<div class="name" style="left:{tx:.3f}in;top:{top + ps + 0.08:.3f}in;width:{tw:.3f}in">{nm}</div>')
    ac = (x0 + x1) / 2              # HIYER asks for the program to be acknowledged; same axis as the affiliation
    aw = affil_w or (x1 - x0)
    out.append(f'<div class="affil" style="left:{ac - aw / 2:.3f}in;top:{top + ps + 1.25:.3f}in;width:{aw:.3f}in">'
               f'{AFFILS}</div>')
    out.append(f'<div class="affil" style="left:{ac - 13:.3f}in;top:{top + ps + 1.78:.3f}in;width:26in">'
               'This work was performed within the High Impact BYU Experiential Research (HIYER) program, '
               'BYU Department of Mechanical Engineering.</div>')
    out.append(f'<img class="abs" src="assets/vcl_logo.png" alt="Vertical Cloud Laboratory" '
               f'style="left:{lx:.3f}in;top:{top + 0.15:.3f}in;width:{lw}in;height:{1.551 * lk:.4g}in">')
    out.append(f'<img class="abs" src="assets/byu_logo.png" alt="Brigham Young University" '
               f'style="left:{lx + (lw - 3.52 * lk) / 2:.3f}in;top:{top + 0.15 + 1.85 * lk:.3f}in;width:{3.52 * lk:.4g}in;height:{1.775 * lk:.4g}in">')
    return "\n".join(out)


def write_qr() -> None:
    """The footer's QR code for QR_URL, as an SVG for the HTML and PDF and a PNG twin for the PowerPoint copy. No quiet
    zone of its own: the white footer round it is wider than four modules. Error correction M or better (segno raises
    it when the code's size allows)."""
    import segno
    qr = segno.make(QR_URL, error="m", micro=False)
    svg = HERE / QR_ASSET
    qr.save(str(svg), scale=10, border=0, dark="#000")
    qr.save(str(svg.with_suffix(".png")), scale=20, border=0, dark="#000")
    print(f"QR code: version {qr.version}, error correction {qr.error}, {qr.symbol_size(border=0)[0]} modules, {QR_URL}")


PICTO_ALT = ('A dose of A or B every hour. Two 24-hour strips from 8 AM to 8 AM. By hand, dosing stops after work. '
             'With the doser, dosing can continue overnight while the chemist sleeps.')
CHEM_ALT = ('Three dosing schedules with the same powders A, B and C: all at once gives a mixed chain; one after another '
            'gives three long blocks; taking turns hourly gives six short blocks')
COST_ALT = ('One commercial powder dispenser, a Mettler Toledo Quantos at $75k, and the jammed tube of a $500 trickler '
            '(Autotrickler v4), which needs a $1,500 balance and jams on fine powders')
# The cost figure: since 10 Dec 2026 one market comparison with bigger pictures (Ethan, PR 227: "focus on only a few of
# the most relevant pictures in it so that they can be bigger (maybe only one market comparison)"): layout b of
# make_cost_focus.py, two pictures cut unchanged from the first poster's figure (the Quantos with its "$75k", and the
# trickler's jammed tube with "Jamming (fine powders)"), with the figure's "$500 + $1500 (scale)" on the tube. Until
# then the whole figure, word for word (Sterling, 5 Dec 2026): COST_IMG = "../figures/bottleneck_panel.png" puts it
# back. Layouts a, c and d are the other options (options/cost-*).
COST_IMG = "../panels/out/cost_focus_b.svg"
# The billboard: Ethan on PR 227 (10 Dec 2026): "Change the title again from 'could be an answer to
# chemists' prayers' to 'could allow chemists to go home at night'". The ending is Sterling's line from PR 227
# (4 Dec 2026, 21:54 UTC, written during the poster review): "Our generatively prototyped multi-doser for powders
# allows chemists to go home at night" (option 4 of billboard-options/ has it as "could let chemists go home at night").
# Before: option 2, the student's line in the 2026-12-04 review ([32:01]), from 9 Dec 2026 (Ethan: "change the title to
# the 'answer to chemist's prayers' option"), with "an answer" in place of "the answer" on 10 Dec 2026 ("could be
# an answer to chemists' prayers"). Until 9 Dec it was option 1, "We designed a three-powder doser to run overnight",
# with "via generative prototyping" under it (Sterling, PR 227, 5 Dec 2026, in place of the title). This one says
# "generatively prototyped" itself, so there is no via line.
# The no-break spaces keep "could allow chemists" and "to go home at night" whole, so every layout breaks between them:
# "…powder dispenser / could allow chemists / to go home at night" (5 lines in both landscapes, 6 in the portrait, as
# before). Without them the landscape broke "could / allow" and "go / home".
NW = '<span class="nw">{}</span>'
BILL = (f'Our generatively prototyped <strong>{NW.format("three-auger")} powder dispenser</strong> could&nbsp;allow&nbsp;'
        '<strong class="tw">chemists to&nbsp;go&nbsp;home&nbsp;at&nbsp;night</strong>')
VIA = None          # 'via <b>generative prototyping</b>' under option 1; a string here puts the line back
# The QR code: #204's dosing animation on the lab's YouTube channel (Ethan, PR 227, 10 Dec 2026: "push the dosing
# animation from #204 to the lab YouTube page and make the QR code on the poster link to it"). It is
# docs/static/videos/tristar_dosing.mp4, uploaded public on 10 Dec 2026; its description links the project page's
# three-auger section and the repository. From 9 to 10 Dec the code opened that section
# (https://vertical-cloud-lab.github.io/powder-doser/#three-auger), and before that the top of the project page.
QR_URL = "https://youtu.be/1LzWxOoK2m8"
QR_ASSET = "assets/qr_dosing_video.svg"
# What the scan gives (the video), then the project page's address, which the code no longer opens, for the rest
# (Sterling asked for a link to the project page on the poster, PR 227, 4 Dec 2026). It said "Watch it dose, get the
# CAD:" over the address while the code opened the page's three-auger section.
QR_LABEL = "Scan to watch<br>it dose. More:<br><b>vertical-cloud-lab<br>.github.io/<br>powder-doser</b>"
CARD_H, LOW_H = 10.8813, 10.5267       # the first poster's card heights (the cards are taller here: no title row)
P0_SVG = "../panels/out/p0_pictograph_c.svg"


def p0_size() -> tuple[float, float]:
    """The pictograph's print size (in), from its panel page: make_panels.py sets the height its rows need."""
    import re
    m = re.search(r'data-w="([\d.]+)" data-h="([\d.]+)"', (HERE.parent / "panels" / "p0_pictograph_c.html").read_text())
    return float(m.group(1)), float(m.group(2))


# Landscape plum column: the billboard, the via line VIA_GAP under its last line (when VIA is set), then the pictograph
# PIC_GAP below that. No status line under the billboard ("no need for 'not built yet'", PR 227, 5 Dec 2026). They sit
# together in the middle of the column. A billboard with more lines starts higher (set BILL_LINES), and so does the rest.
BILL_PT, BILL_LINES = 125, 5            # option 1 took 3 lines; option 2 takes 5 at 18.6 in wide
VIA_PT, VIA_GAP, PIC_GAP = 80, 0.10, 1.6
BILL_H = BILL_LINES * BILL_PT * 1.13 / 72
VIA_H = VIA_PT * 1.15 / 72 + VIA_GAP if VIA else 0.0
BILL_TOP = round((36 - (BILL_H + VIA_H + PIC_GAP + p0_size()[1])) / 2, 2)    # 4.59 in for five lines and no via line
VIA_TOP = BILL_TOP + BILL_H + VIA_GAP
PIC_TOP = BILL_TOP + BILL_H + VIA_H + PIC_GAP


def top_card(left, top, w, chem_x, cost_x, h=CARD_H, s=1.0):
    """One white card, chemistry in the left half and the cost comparison in the right half. A card taller than the
    first poster's gets the extra as space: a quarter above the headings, a quarter between them and the drawings,
    and half under the drawings. s < 1 draws both drawings smaller (the 4:3 landscape, which is 6 in narrower); the
    headings keep their size."""
    e = (h - (CARD_H - 7.2 * (1 - s))) / 4
    cw, ch = (13.40, 7.05) if s == 1 else (13.40 * s, 7.05 * s)
    bw, bh = (14.0, 7.2) if s == 1 else (14.0 * s, 7.2 * s)
    return "\n".join([
        f'<div class="card" style="left:{left}in;top:{top:.4f}in;width:{w:.4f}in;height:{h:.4f}in"></div>',
        heading(H_CHEM, chem_x + 0.04, top + 0.516 + e, 13.9 if s == 1 else 13.9 * s),
        f'<img class="abs" src="../panels/out/chem_v3.svg" alt="{CHEM_ALT}" '
        f'style="left:{chem_x:.3f}in;top:{top + 3.536 + 2 * e:.3f}in;width:{cw:.2f}in;height:{ch:.2f}in">',
        heading(H_COST, cost_x - 0.15, top + 0.516 + e, 14.56 if s == 1 else 14.56 * s),
        f'<img class="abs" src="{COST_IMG}" alt="{COST_ALT}" '
        f'style="left:{cost_x:.3f}in;top:{top + 3.586 + 2 * e:.3f}in;width:{bw:.1f}in;height:{bh:.1f}in">',
    ])


def poster_landscape() -> str:
    """54 x 36 in, the first poster's landscape geometry: plum column at the left, cards at the right. No title row:
    the cards start 2 in from the top, and the room the title took is shared between the cards and the gaps between
    the rows."""
    body = []
    pw, ph = p0_size()
    body.append('<div class="plum" style="left:0;top:0;width:20.37in;height:36in"></div>')
    body.append(f'<h1 class="bill" style="left:1.42in;top:{BILL_TOP}in;width:18.6in">{BILL}</h1>')
    if VIA:
        body.append(f'<p class="via" style="left:1.42in;top:{VIA_TOP:.3f}in;width:18.6in">{VIA}</p>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:1.30in;top:{PIC_TOP:.3f}in;width:{pw}in;height:{ph}in">')
    top, card_h, gap, foot = 2.0, 11.6, 1.35, 30.6   # top card; the gap above the lower headings and above the footer
    hy = top + card_h + gap                          # lower headings; their cards 2.836 in below, as on the first poster
    cy = hy + 2.836
    low_h = foot - gap - cy
    body.append(top_card(22.75, top, 28.7165, 23.10, 37.05, h=card_h))
    body.append(heading(H_CHAIN, 22.62, hy, 14.2))
    body.append(chain_card(22.75, cy, 13.2917, low_h))
    body.append(heading(H_HW, 38.51, hy, 13.9))
    body.append(hardware_card(38.51, cy, 12.96, low_h))
    body.append(footer(top=foot))
    return "\n".join(body)


# The landscape in HIYER's shape (Ethan, PR 227, 9 Dec 2026: "Meant landscape" for "scale it down to the dimensions
# specified by HIYER"). HIYER's template slide is 24,414,163 x 18,288,000 EMU, 26.70 x 20 in, 4:3; the landscape is
# 3:2. So this is the landscape's layout on a page 9/5 of the slide, 48.06 x 36 in (6 in narrower, same height), and
# fit_hiyer.py scales it by 5/9 onto the slide, as the portrait was. The 6 in come from a narrower plum column (18 in,
# billboard 110 pt, pictograph at 92 %), narrower gutters (1.6 in) and the top card's two drawings at 93 %.
W43 = 24414163 / 914400 * 36 / 20       # 48.06 in
# Ways to lead the eye through the four panels (Ethan, PR 227, 10 Dec 2026: "I received some feedback that the flow
# between the four panels can be hard to follow"). Empty on the poster; make_options.py sets them for options/flow-*:
# "arrows" draws plum arrows from heading to heading in reading order (chemistry -> cost, down and back to the prompt
# chain, -> hardware); "kickers" puts a short question over each heading (KICKERS).
FLOW: tuple = ()
KICKERS = ("Why dose on a schedule?", "Why not just buy one?", "How we designed it", "What we designed")
BILL43_PT, BILL43_LINES = 110, 5
PLUM43, GUT43 = 18.0, 1.6
PIC43 = 0.92                            # the pictograph's scale here: its words 32 -> 29 pt (the portrait had 91 %)
TOP43_S = 0.932                         # the chemistry and cost drawings' scale here


def flow_aids(L, R, ht, chem_x, cost_x, card_bottom, hy, chain_x, hw_x, name, pt=48) -> str:
    """The flow options (FLOW): arrows from heading to heading and/or a question over each heading. ht is the top
    headings' top, hy the lower headings' top; *_x the four headings' left edges (page inches)."""
    from svgkit_shim import text_width
    out = []
    line = pt * 1.33 / 72                                    # a heading line's height (in)
    bold_mid = lambda top: top + 1.5 * line + 0.03           # the middle of a heading's bold line
    if "arrows" in FLOW:
        st = f'fill="none" stroke="{PLUM}" stroke-width="0.075" stroke-linecap="round" stroke-linejoin="round"'
        svg = []
        # chemistry -> cost: in the gap after the chemistry heading's bold line
        x0 = chem_x + text_width(H_CHEM[1], pt, 700) / 72 + 0.35
        x1 = cost_x - 0.40
        y = bold_mid(ht)
        svg.append(f'<path d="M{x0:.3f},{y:.3f} L{x1 - 0.2:.3f},{y:.3f}" {st}/>' + arrowhead((x1, y), (1, 0), 0.32, 0.17))
        # cost -> prompt chain: from under the cost figure, along the gap between the rows, down onto the chain heading
        xs, ya, yb = cost_x + 6.5, card_bottom + 0.14, card_bottom + (hy - card_bottom) * 0.45
        xe, ye = chain_x + 0.30, hy - 0.10
        r = 0.3
        svg.append(f'<path d="M{xs:.3f},{ya:.3f} L{xs:.3f},{yb - r:.3f} Q{xs:.3f},{yb:.3f} {xs - r:.3f},{yb:.3f} '
                   f'L{xe + r:.3f},{yb:.3f} Q{xe:.3f},{yb:.3f} {xe:.3f},{yb + r:.3f} L{xe:.3f},{ye - 0.2:.3f}" {st}/>'
                   + arrowhead((xe, ye), (0, 1), 0.32, 0.17))
        # prompt chain -> hardware: in the gap after the chain heading's bold line
        x0 = chain_x + max(text_width(H_CHAIN[1], pt, 700), text_width(H_CHAIN[0], pt, 400) - 0.6 * 72) / 72 + 0.35
        x1 = hw_x - 0.25
        y = bold_mid(hy)
        svg.append(f'<path d="M{x0:.3f},{y:.3f} L{x1 - 0.2:.3f},{y:.3f}" {st}/>' + arrowhead((x1, y), (1, 0), 0.32, 0.17))
        out.append(overlay(name, L - 0.5, ht, R - L + 0.5, hy + 2.2 - ht, svg))
    if "kickers" in FLOW:
        for (x, y), k in zip(((chem_x, ht - 0.62), (cost_x, ht - 0.62), (chain_x, hy - 0.66), (hw_x, hy - 0.66)), KICKERS):
            out.append(f'<div class="kick" style="left:{x:.3f}in;top:{y:.3f}in">{k}</div>')
    return "\n".join(out)


def poster_landscape_43() -> str:
    """48.06 x 36 in: poster C's landscape in HIYER's 4:3 shape (see W43)."""
    body = []
    pw, ph = p0_size()
    pw, ph = pw * PIC43, ph * PIC43
    bill_h = BILL43_LINES * BILL43_PT * 1.13 / 72
    gap = PIC_GAP
    bt = (36 - (bill_h + gap + ph)) / 2
    body.append(f'<div class="plum" style="left:0;top:0;width:{PLUM43}in;height:36in"></div>')
    body.append(f'<h1 class="bill" style="left:1.05in;top:{bt:.3f}in;width:{PLUM43 - 1.45:.2f}in;font-size:{BILL43_PT}pt">{BILL}</h1>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:{(PLUM43 - pw) / 2:.3f}in;top:{bt + bill_h + gap:.3f}in;width:{pw:.3f}in;height:{ph:.3f}in">')
    L = PLUM43 + GUT43                   # the cards' left edge
    R = W43 - GUT43                      # and right edge
    cw = R - L                           # 26.86 in (28.72 on the 54 x 36 in poster)
    top, card_h, gap, foot = 1.8, 11.2, 1.25, 30.6
    hy = top + card_h + gap
    cy = hy + 2.836
    low_h = foot - gap - cy
    s = TOP43_S
    body.append(top_card(L, top, cw, L + 0.35, L + 0.35 + 13.40 * s + 0.55 + 0.15, h=card_h, s=s))
    wc, g = 13.0, 1.0                    # chain card, gap; the hardware card takes the rest
    body.append(heading(H_CHAIN, L - 0.13, hy, wc + 0.4))
    body.append(chain_card(L, cy, wc, low_h, name="overlay_chain_43", pw=6.3))
    body.append(heading(H_HW, L + wc + g, hy, cw - wc - g))
    body.append(hardware_card(L + wc + g, cy, cw - wc - g, low_h, name="overlay_hardware_43"))
    if FLOW:
        e = (card_h - (CARD_H - 7.2 * (1 - s))) / 4
        body.append(flow_aids(L, R, top + 0.516 + e, L + 0.39, L + 0.35 + 13.40 * s + 0.55, top + card_h, hy,
                              L - 0.13, L + wc + g, name="overlay_flow_43"))
    body.append(footer(L, R, foot, ps=2.0, lw=5.2, affil_w=16.5))
    return "\n".join(body)


PORTRAIT_BILL = (104, 6)    # (pt, lines) in the band beside the pictograph, 14.0 in wide; option 1 was (104, 3)


def poster_portrait() -> str:
    """36 x 48 in, the first poster's portrait arrangement: a plum band across the top (here with the pictograph
    beside the billboard, as the landscape keeps it in the plum column), one wide card with two halves, two cards
    below, and the footer. No title row: its room gives the pictograph its full size back, and the rest goes to the
    cards and the gaps between the rows."""
    L, R = 1.84, 34.16
    cw = R - L
    pic_w, pic_h = p0_size()          # full size, as in the landscape (its smallest words 32 pt)
    pad = 0.28
    band = pic_h + 2 * pad
    body = [f'<div class="plum" style="left:0;top:0;width:36in;height:{band:.3f}in"></div>']
    px = R - pic_w
    bill_pt, bill_lines = PORTRAIT_BILL
    via_pt = round(VIA_PT * bill_pt / BILL_PT)
    bill_h = bill_lines * bill_pt * 1.13 / 72
    via_h = via_pt * 1.15 / 72 + VIA_GAP if VIA else 0.0
    by = (band - bill_h - via_h) / 2             # the billboard (and its via line, if any), centred in the band
    bw = px - 0.55 - L
    body.append(f'<h1 class="bill" style="left:{L}in;top:{by:.3f}in;width:{bw:.3f}in;font-size:{bill_pt}pt">{BILL}</h1>')
    if VIA:
        body.append(f'<p class="via" style="left:{L}in;top:{by + bill_h + VIA_GAP:.3f}in;width:{bw:.3f}in;font-size:{via_pt}pt">{VIA}</p>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:{px:.3f}in;top:{pad}in;width:{pic_w:.3f}in;height:{pic_h}in">')
    w1, gap2 = 16.0, 1.2              # chain card, gap; the hardware card takes the rest
    x2 = L + w1 + gap2
    foot_h, margin = 4.43, 0.55       # headshots, names, affiliation and HIYER line; the page's foot under them
    T, card_h, row_gap = band + 0.85, CARD_H + 0.3, 0.75
    hb = T + card_h + row_gap
    cy = hb + 2.836
    low_h = 48 - margin - foot_h - 0.55 - cy
    # top card: chemistry inset like the landscape's; the cost half lines up with the hardware card below
    body.append(top_card(L, T, cw, L + 0.40, x2 + 0.15, h=card_h))
    body.append(heading(H_CHAIN, L - 0.13, hb, w1))
    body.append(chain_card(L, cy, w1, low_h, name="overlay_chain_portrait", pw=8.5))
    body.append(heading(H_HW, x2, hb, R - x2))
    body.append(hardware_card(x2, cy, R - x2, low_h, name="overlay_hardware_portrait"))
    body.append(footer(L, R, cy + low_h + 0.55))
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
.bill strong {{ font-weight: 900; }}
.bill .nw {{ white-space: nowrap; }}
.bill .tw {{ color: {YELLOW}; }}
.via {{ font-size: {VIA_PT}pt; line-height: 1.15; font-weight: 400; color: #fff; white-space: nowrap; }}
.via b {{ font-weight: 900; }}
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
.kick {{ font-size: 32pt; line-height: 1.2; font-weight: 900; color: {PLUM}; white-space: nowrap; }}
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
        "Our generatively prototyped three-auger powder dispenser could allow chemists to go home at night (multi-doser poster C, landscape, 54 x 36 in)"))
    (HERE / "poster-portrait.html").write_text(page(poster_portrait(), 36, 48,
        "Our generatively prototyped three-auger powder dispenser could allow chemists to go home at night (multi-doser poster C, portrait, 36 x 48 in)"))
    (HERE / "poster-4x3.html").write_text(page(poster_landscape_43(), round(W43, 4), 36,
        "Our generatively prototyped three-auger powder dispenser could allow chemists to go home at night (multi-doser poster C, landscape in HIYER's 4:3 shape, 48.06 x 36 in; fit_hiyer.py makes the 26.7 x 20 in copy)"))
    render_overlays()
    write_qr()
    print("wrote poster.html, poster-portrait.html, poster-4x3.html,", QR_ASSET, "and", ", ".join(n for n, _, _ in OVERLAYS))


if __name__ == "__main__":
    main()
