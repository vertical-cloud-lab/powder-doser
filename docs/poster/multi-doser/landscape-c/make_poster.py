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
# The four white cards' shadow: the first poster's own (its cards' PowerPoint shadow, original/poster.pptx: blur
# 723,900 EMU = 0.79 in, 0.125 in away at 45 degrees, so 0.0884 in right and down, black), at 25 % black instead of its
# 10 % since 11 Dec 2026 (Ethan on PR 227: "make the panels pop with the shading like the current doser-poster"). At
# 10 % the shadow was the first poster's exactly, but in the HIYER file it is drawn at 5/9 with everything else and
# barely showed, and the PowerPoint copies had a thin light grey outline instead (../html_to_pptx.py now gives them the
# same shadow as a PowerPoint shadow). At 25 % it is about 14 % grey at the card's edge (about 5 % before) and fades
# out over the same distance, about 0.8 in. Before and after: previews/card-shadow-before-after.png.
CARD_SHADOW = "0.0884in 0.0884in 0.7917in rgba(0,0,0,0.25)"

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
# Acknowledgements: the HIYER program, in the wording of the student's draft (2026-12-04 review, [58:30]), and since
# 10 Dec 2026 Taylor Sparks (Ethan on PR 227: "Add Taylor Sparks to the acknowledgements (not authors)"), with his
# department since 11 Dec 2026 ("Taylor Sparks works in materials science and engineering at the University of Utah.
# Include his department.") and, later that day, in Ethan's own words: 'Change the one for Taylor Sparks to say
# something like, " We thank Taylor Sparks (University of Utah, Materials Science and Engineering) for his support and
# collaboration."' (until then "We thank Taylor Sparks (Materials Science and Engineering, University of Utah).").
# Where they go: the footer's last two lines, centred under the affiliations, on every layout since 11 Dec 2026 (Ethan
# on PR 227, after comparing the two HIYER versions: "Leave acknowledgements at the the bottom on the right. I like that
# better."). From 10 to 11 Dec 2026 they sat at the foot of the plum column on the landscapes and at the foot of the
# plum band on the portrait (plum_ack), which ack_footer=False on each layout puts back.
ACK = ("This work was performed within the High Impact BYU Experiential Research (HIYER) program, "
       "BYU Department of Mechanical Engineering.")
THANKS = ("We thank Taylor Sparks (University of Utah, Materials Science and Engineering) "
          "for his support and collaboration.")

# headings: (plain, bold, grey), the first poster's pattern; the cost one is word for word its own
H_CHEM = ("When polymer chains grow dose by dose,", "the dosing schedule sets the polymer", "so chemists dose by hand, hour by hour")
H_COST = ("As scientists build autonomous labs,", "powder dispensing is a major bottleneck", "even with large research budgets")
# The chain's heading says "a powder dispensing solution" since 11 Dec 2026 (Ethan on PR 227: "Change the sentence above
# the third panel to say 'prototyped a dispensing solution' rather than 'prototyped the doser'", then later that day
# "change the third panel sentence to 'powder dispensing solution' instead of just 'dispensing solution'"). At 48 pt
# "We prototyped a dispensing solution with an AI agent:" is 15.8 in long, wider than the chain's column (14.0 in in the
# HIYER layout), so "with an AI agent:" starts the bold line, and "in plain words" went to keep that line in the column.
# "We prototyped a powder dispensing solution" is 13.1 in, inside the heading's 13.4 in box on the HIYER layout. Until
# then: ("We prototyped the doser with an AI agent:", "each prompt in plain words became CAD", "and each result set up
# the next prompt").
H_CHAIN = ("We prototyped a powder dispensing solution", "with an AI agent: each prompt became CAD",
           "and each result set up the next prompt")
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


# The orange arrows from each of the agent's results to the next prompt. Since 11 Dec 2026 (Ethan on PR 227: "Fix the
# arrows between prompts in panel three such that the little arrow v doesn't intersect the horizontal arrow line (do
# something to make it cleaner looking without changing spacing a lot)") each leaves its picture's left side at the
# caption, runs left under the prompt it answers, turns down at one rounded corner and ends on the next prompt's top,
# with a v the size of the black arrows'. Until then it ran down from the picture's foot, left along the 0.35 in gap
# between the rows and down again, so its last leg (0.12 in) was shorter than its v (0.18 in) and the v's arms crossed
# the line. Nothing on the card moved: each prompt bubble ends 0.6 to 1.3 in above its picture's foot (on all three
# layouts), so the line, LINK_UP above that foot, clears the bubble it runs under by 0.27 in or more.
LINK_UP = 0.36          # how far above the picture's foot the arrow leaves it (in): level with the caption's words


def chain_link(x0, x1, y0, y1, r=0.15):
    """The orange arrow from a result to the next prompt: from the picture's left edge x0 at height y0, left to x1,
    a rounded corner of radius r, and down to the next prompt bubble's top y1, ending in a v (page inches)."""
    tip = y1 - 0.03
    return (f'<path d="M{x0 - 0.04:.3f},{y0:.3f} L{x1 + r:.3f},{y0:.3f} Q{x1:.3f},{y0:.3f} {x1:.3f},{y0 + r:.3f} '
            f'L{x1:.3f},{tip:.3f}" {AR2}/>'
            f'<path d="M{x1 - 0.16:.3f},{tip - 0.2:.3f} L{x1:.3f},{tip:.3f} L{x1 + 0.16:.3f},{tip - 0.2:.3f}" {AR2}/>')


def chain_card(left, top, w, h, name="overlay_chain", pw=6.45, big=False):
    """big=True: the prompts at 36 pt and the captions at 32 pt (the 4:3 landscape since 10 Dec 2026, whose taller
    card has the room; 32 and 30 pt elsewhere)."""
    out = [f'<div class="card" style="left:{left}in;top:{top:.3f}in;width:{w}in;height:{h:.3f}in"></div>']
    big_cls = " big" if big else ""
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
            f'<div class="prompt{big_cls}" style="left:{px0:.3f}in;top:{by:.3f}in;width:{pw}in">'
            f'<div class="who"><img src="assets/heads/{head}_round.png" alt=""><span>{who}</span></div>'
            f'<p>{pre}<mark>{hl}</mark>{post}</p></div>')
        out.append(
            f'<figure class="out{big_cls}" style="left:{ox0:.3f}in;top:{by:.3f}in;width:{ow:.3f}in;height:{oh}in">'
            f'<img src="{img}" alt="{cap}"><figcaption>{cap}</figcaption></figure>')
        # the agent's output gets Claude's orange frame (in the overlay, so PowerPoint draws it the same)
        svg.append(f'<rect x="{ox0:.3f}" y="{by:.3f}" width="{ow:.3f}" height="{oh:.3f}" rx="0.14" fill="none" '
                   f'stroke="{CLAUDE}" stroke-width="0.05"/>')
        # prompt -> output
        ay = by + oh / 2
        svg.append(f'<path d="M{px0 + pw + 0.1:.2f},{ay:.2f} L{ox0 - 0.12:.2f},{ay:.2f}" {AR}/>'
                   f'<path d="M{ox0 - 0.32:.2f},{ay - 0.16:.2f} L{ox0 - 0.12:.2f},{ay:.2f} L{ox0 - 0.32:.2f},{ay + 0.16:.2f}" {AR}/>')
        if i < len(CHAIN) - 1:   # output -> next prompt
            svg.append(chain_link(ox0, px0 + pw * 0.62, by + oh - LINK_UP, by + row_h + 0.11))
    out.append(overlay(name, left, top, w, h, svg))
    return "\n".join(out)


# The render on the hardware card. Since 10 Dec 2026 (Ethan on PR 227, 23:40 UTC: "Don't make the footer smaller, just
# make the other things bigger") it is cut at the empty white strips either side of it, and its labels' column is as
# wide as the widest label, not a fixed 3.7 in. The card is limited by its width (the labels sit at the render's right),
# so both let the render print bigger. write_render_crop() makes RENDER from the cleaned render (2188 x 2300 px) by
# cutting RENDER_CUT px off its left and right; the floor and the legs stay whole. Positions on it (badges, dosing
# steps, leader lines) stay fractions of the whole render.
RENDER_SRC = HERE.parent / "panels" / "assets" / "tristar_balance_clean.jpg"
RENDER_PX = (2188, 2300)
RENDER_CUT = (77, 83)
RENDER = "assets/tristar_balance_crop.jpg"
LAB_PT = 40                                            # the labels at the render's right and the step names (.lab) on the
                                                       # landscapes: 36 pt until 10 Dec 2026, when the card's spare height
                                                       # went to them; the portrait's smaller render keeps 36 pt


def write_render_crop() -> None:
    from PIL import Image
    im = Image.open(RENDER_SRC)
    assert im.size == RENDER_PX, im.size
    im.crop((RENDER_CUT[0], 0, RENDER_PX[0] - RENDER_CUT[1], RENDER_PX[1])).save(HERE / RENDER, quality=92)


def hardware_card(left, top, w, h, name="overlay_hardware", price_pt=44, lab_pt=LAB_PT):
    from svgkit_shim import text_width
    out = [f'<div class="card" style="left:{left}in;top:{top:.3f}in;width:{w}in;height:{h:.3f}in"></div>']
    # the render (cut, see RENDER) takes the card's width beside the labels' column, as long as it fits the card's height
    # above the price; any height left over goes above it and under the price
    lab_w = max(text_width("Three augers,", lab_pt, 700), text_width("one per powder", lab_pt, 400),
                text_width("into ", lab_pt, 400) + text_width("one beaker", lab_pt, 700),
                text_width("on ", lab_pt, 400) + text_width("one balance", lab_pt, 700)) / 72 + 0.1
    (W0, H0), (c0, c1) = RENDER_PX, RENDER_CUT
    k = (W0 - c0 - c1) / W0                               # the cut render's share of the whole render's width
    pad, gap = 0.2, 0.4                                   # the card's inset; render to labels
    foot = 0.18 + price_pt * 1.2 / 72 + 0.46              # under the render: the price and the card's foot
    ih = min(h - 0.3 - foot, (w - 2 * pad - gap - lab_w) / k * H0 / W0)
    iw = ih * W0 / H0                                     # the whole render's width: positions below are fractions of it
    vx, vw = left + pad, iw * k                           # the cut render as drawn
    ix, iy = vx - iw * c0 / W0, top + 0.3 + (h - 0.3 - foot - ih) / 2
    out.append(f'<img class="abs" src="{RENDER}" alt="Design render of the three-auger doser '
               f'over one beaker on one balance" style="left:{vx:.3f}in;top:{iy:.3f}in;width:{vw:.3f}in;height:{ih:.3f}in">')
    # badges at the auger tips (fractions of the render, from panels/p3_design.html)
    svg = []
    for L, fx, fy, col in (("A", 0.4845, 0.038, "#ec4647"), ("B", 0.1503, 0.1251, "#257de0"), ("C", 0.8381, 0.0819, "#00b894")):
        cx, cy = ix + fx * iw, iy + fy * ih   # badges drawn in the overlay, so PowerPoint gets them as they look here
        svg.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="0.305" fill="#ffffff" stroke="{col}" stroke-width="0.11"/>'
                   f'<text x="{cx:.3f}" y="{cy + 0.165:.3f}" text-anchor="middle" font-family="Lato, PosterSans, Arial, sans-serif" '
                   f'font-weight="900" font-size="0.47" fill="#191919">{L}</text>')
    svg += dosing_steps(out, ix, iy, iw, ih, lab_pt)
    lx = left + w - pad - lab_w                           # the labels flush right (vx + vw + gap when the width limits the
                                                          # render; further right when its height does, clear of 1 Tilt)
    labels = [
        (0.10, '<b>Three augers,</b><br>one per powder', None),
        (0.4348, 'into <b>one beaker</b>', (0.5018, 0.4348)),
        (0.7783, 'on <b>one balance</b>', (0.6079, 0.7783)),
    ]
    for fy, html, pt in labels:
        y = iy + fy * ih
        out.append(f'<div class="lab" style="left:{lx:.3f}in;top:{y - lab_pt * 0.6 / 72:.3f}in;width:{lab_w:.3f}in;'
                   f'font-size:{lab_pt}pt">{html}</div>')
        if pt:
            x1, y1 = ix + pt[0] * iw, iy + pt[1] * ih
            svg.append(f'<path d="M{lx - 0.12:.3f},{y1:.3f} L{x1:.3f},{y1:.3f}" fill="none" stroke="#666666" stroke-width="0.03"/>'
                       f'<circle cx="{x1:.3f}" cy="{y1:.3f}" r="0.09" fill="#666666"/>')
    # the price, set the way the first poster set it ($200 + $1500 (scale))
    out.append(f'<div class="price" style="left:{left + 0.45:.3f}in;top:{iy + ih + 0.18:.3f}in;width:{w - 0.9:.3f}in;font-size:{price_pt}pt">'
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


def dosing_steps(out, ix, iy, iw, ih, lab_pt=LAB_PT):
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
        out.append(f'<div class="lab step" style="left:{x0 + 2 * r + 0.1:.3f}in;top:{yc - lab_pt * 0.6 / 72:.3f}in;'
                   f'font-size:{lab_pt}pt"><b>{word}</b></div>')
        if lead:
            p0, p1 = at(lead[0], lead[1]), at(lead[2], lead[3])
            svg.append(f'<path d="M{p0[0]:.3f},{p0[1]:.3f} L{p1[0]:.3f},{p1[1]:.3f}" fill="none" stroke="#666666" stroke-width="0.03"/>')
    return svg


def footer(left=22.75, right=51.47, top=30.6, ps=2.15, lw=5.72, affil_w=None, qs=2.75, compact=False, ack=True):
    """QR code and address at the left, headshots with names in the middle, the logos at the right. ps is the
    headshots' side, lw the VCL logo's width (BYU's scales with it), affil_w the affiliation line's box (default: the
    width of the names), qs the QR code's side, all in inches. Every layout uses the full-size footer: names 32 pt,
    affiliations 30 pt, QR code 2.75 in, headshots 2.0 in (4:3) or 2.15 in, the logos as before. compact=True (names
    and affiliations 29 pt, the affiliations right under the names, the QR code and logos level with the headshots'
    tops) was on every layout for a few minutes on 10 Dec 2026, with smaller headshots, QR code and logos, until Ethan
    wrote on PR 227 (23:40 UTC): "Don't make the footer smaller, just make the other things bigger". ack=True (every
    layout since 11 Dec 2026) sets the acknowledgements as the footer's last two lines, centred under the affiliations;
    ack=False leaves them out, for the layouts that set them in the plum column or band instead (plum_ack)."""
    out = []
    qx, qy = left, top + (0.0 if compact else 0.15)
    out.append(f'<img class="abs" src="{QR_ASSET}" alt="QR code: {QR_URL.split("//")[1]}" '
               f'style="left:{qx}in;top:{qy:.3f}in;width:{qs}in;height:{qs}in">')
    out.append(f'<div class="url" style="left:{qx + qs + 0.3:.3f}in;top:{qy + (0.0 if compact else 0.18):.3f}in;width:3.6in">{QR_LABEL}</div>')
    lk = lw / 5.72                  # VCL logo width (5.72 in on the 54 x 36 in poster); BYU's sits centred under it
    lx = right - lw
    x0, x1 = left + qs + 4.25, lx - 0.6
    tw = (x1 - x0) / len(AUTHORS)
    name_pt = 29 if compact else 32
    for i, (first, last, head, mark) in enumerate(AUTHORS):
        tx = x0 + i * tw
        out.append(f'<img class="head" src="assets/heads/{head}.jpg" alt="{first} {last}" '
                   f'style="left:{tx + (tw - ps) / 2:.3f}in;top:{top}in;width:{ps}in;height:{ps}in">')
        nm = f'<b>{first}</b><br>{last}{mark}'
        out.append(f'<div class="name" style="left:{tx:.3f}in;top:{top + ps + 0.08:.3f}in;width:{tw:.3f}in;font-size:{name_pt}pt">{nm}</div>')
    ac = (x0 + x1) / 2              # HIYER asks for the program to be acknowledged; same axis as the affiliation
    aw = affil_w or (x1 - x0)
    ay = top + ps + 0.08 + 2 * name_pt * 1.12 / 72 + 0.12 if compact else top + ps + 1.25
    out.append(f'<div class="affil" style="left:{ac - aw / 2:.3f}in;top:{ay:.3f}in;width:{aw:.3f}in;font-size:{29 if compact else 30}pt">'
               f'{AFFILS}</div>')
    if ack:                         # two lines: the HIYER line alone is 25.4 in wide at 30 pt
        for k, line in enumerate((ACK, THANKS)):
            out.append(f'<div class="affil" style="left:{ac - 14:.3f}in;top:{ay + (0.47 if compact else 0.53) * (k + 1):.3f}in;'
                       f'width:28in;font-size:{29 if compact else 30}pt">{line}</div>')
    ly = top + (0.0 if compact else 0.15)
    out.append(f'<img class="abs" src="assets/vcl_logo.png" alt="Vertical Cloud Laboratory" '
               f'style="left:{lx:.3f}in;top:{ly:.3f}in;width:{lw}in;height:{1.551 * lk:.4g}in">')
    out.append(f'<img class="abs" src="assets/byu_logo.png" alt="Brigham Young University" '
               f'style="left:{lx + (lw - 3.52 * lk) / 2:.3f}in;top:{ly + 1.85 * lk:.3f}in;width:{3.52 * lk:.4g}in;height:{1.775 * lk:.4g}in">')
    return "\n".join(out)


def footer_h(ps, compact=False, ack=False):
    """The footer's height (in) from the headshots' top to the last line's foot (the QR code and logos end above it)."""
    if compact:
        h = ps + 0.08 + 2 * 29 * 1.12 / 72 + 0.12 + 29 * 1.2 / 72
        return h + (2 * 0.47 if ack else 0.0)
    h = ps + 1.25 + 30 * 1.2 / 72              # the affiliation line, 1.25 in under the headshots (the names between)
    return h + (2 * 0.53 if ack else 0.0)


def plum_ack(x, y_bottom, w, pt=30) -> str:
    """The acknowledgements at the foot of the plum column, in white, ending at y_bottom (in): the HIYER program, as
    the student's draft had it, and Taylor Sparks (Ethan, PR 227, 10 Dec 2026: "Add Taylor Sparks to the
    acknowledgements (not authors)"). 30 pt, the size the HIYER line had in the footer (29 pt for a few minutes).
    Used from 10 to 11 Dec 2026; since then the acknowledgements are in the footer (ack_footer=False brings this back)."""
    from svgkit_shim import text_width
    keep = ("BYU Department of Mechanical Engineering.", "Materials Science and Engineering)")    # each kept on one line
    lines = []
    for para in (ACK, THANKS):                           # wrap each to the box, THANKS starting a new line
        for k in keep:
            para = para.replace(k, k.replace(" ", "\u00a0"))
        cur = ""
        for wd in para.split(" "):
            t = (cur + " " + wd).strip()
            if text_width(t, pt, 400) / 72 > w and cur:
                lines.append(cur)
                cur = wd
            else:
                cur = t
        lines.append(cur)
    lh = pt * 1.25 / 72
    top = y_bottom - len(lines) * lh
    return (f'<div class="ack" style="left:{x:.3f}in;top:{top:.3f}in;width:{w + 0.4:.3f}in;font-size:{pt}pt">'
            + "<br>".join(lines) + "</div>")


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
COST_ALT = ('One commercial powder dispenser, a Mettler Toledo Quantos at $75k, and a $500 trickler (Autotrickler v4, '
            'rotation only) with its jammed tube: it needs a $1,500 balance and jams on fine powders')
# The cost figure: since 10 Dec 2026 one market comparison with bigger pictures (Ethan, PR 227: "focus on only a few of
# the most relevant pictures in it so that they can be bigger (maybe only one market comparison)"): layout b of
# make_cost_focus.py, two pictures cut unchanged from the first poster's figure (the Quantos with its "$75k", and the
# trickler's jammed tube with "Jamming (fine powders)"), with the figure's "$500 + $1500 (scale)" on the tube. Until
# then the whole figure, word for word (Sterling, 5 Dec 2026): COST_IMG = "../figures/bottleneck_panel.png" puts it
# back. Layouts a, c and d are the other options (options/cost-*).
# Since 10 Dec 2026 layout a (Ethan, PR 227: "For the cost comparison, go with option a and add the note about rotation
# only for the autotrickler"): the Quantos, then the Autotrickler v4 photo, with the first figure's "Rotation-only" on a
# band across its foot, beside its jammed tube, and "$500 + $1500 (scale)" under the two. Layout b was on the poster
# for a day.
COST_IMG = "../panels/out/cost_focus_a.svg"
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


# The link between the two top panels (Ethan, PR 227, 10 Dec 2026: "try something to connect the two top panels that
# demonstrates how we arrived at powder dosers as a solution for the chemistry problem"): two lines in plum under the
# chemistry drawing, then a plum arrow along under the drawings and up into the cost figure's first picture, a commercial
# powder doser (the Quantos). Read in order: the doses are powders -> automating them needs a powder doser -> the cost
# panel's heading, "powder dispensing is a major bottleneck". BRIDGE = None takes it off, and has since 11 Dec 2026
# (Ethan on PR 227: "Remove the sentence below the first panel and the arrow to the second one. Better without it."):
# the top card is 1.58 in shorter without it, and the lower cards that much taller. Setting the tuple again puts the
# lines and the arrow back.
BRIDGE = None       # was ("These doses are powders, so to automate them,", "a lab needs a <b>powder doser</b>")
BRIDGE_PT = 40
BRIDGE_H = 0.3 + 2 * BRIDGE_PT * 1.2 / 72 + 0.1        # gap above, two lines, a little under them (in)
QUANTOS_W = 640 / 1355 * 7.2                           # the Quantos picture's width in the cost figure (layouts a, b, c)


def top_card_h(s=1.0) -> float:
    """The top card's height for drawings at scale s: padding, the three-line headings, the drawings, the bridge."""
    return 0.5 + 3 * 48 * 1.33 / 72 + 0.4 + 7.2 * s + (BRIDGE_H - 0.15 if BRIDGE else 0.0) + 0.45


def top_card(left, top, w, chem_x, cost_x, h=CARD_H, s=1.0, name="overlay_bridge"):
    """One white card, chemistry in the left half and the cost comparison in the right half, each under its heading,
    and (BRIDGE) the link between them under the chemistry drawing. s scales both drawings; the headings keep 48 pt.
    A card taller than its contents (top_card_h) gets the extra as space: a quarter above the headings, a quarter
    between them and the drawings, and half at the foot."""
    e = max(0.0, (h - top_card_h(s)) / 4)
    cw, ch = 13.40 * s, 7.05 * s
    bw, bh = 14.0 * s, 7.2 * s
    hy = top + 0.5 + e
    dy = hy + 3 * 48 * 1.33 / 72 + 0.4 + e             # the drawings' top
    out = [
        f'<div class="card" style="left:{left}in;top:{top:.4f}in;width:{w:.4f}in;height:{h:.4f}in"></div>',
        heading(H_CHEM, chem_x + 0.04, hy, 13.9 * s),
        f'<img class="abs" src="../panels/out/chem_v3.svg" alt="{CHEM_ALT}" '
        f'style="left:{chem_x:.3f}in;top:{dy:.3f}in;width:{cw:.2f}in;height:{ch:.2f}in">',
        heading(H_COST, cost_x - 0.15, hy, 14.56 * s),
        f'<img class="abs" src="{COST_IMG}" alt="{COST_ALT}" '
        f'style="left:{cost_x:.3f}in;top:{dy + 0.05 * s:.3f}in;width:{bw:.2f}in;height:{bh:.2f}in">',
    ]
    if BRIDGE:
        from svgkit_shim import text_width
        bx, by = chem_x + 0.04, dy + ch + 0.3
        lh = BRIDGE_PT * 1.2 / 72
        out.append(f'<div class="bridge" style="left:{bx:.3f}in;top:{by:.3f}in;font-size:{BRIDGE_PT}pt">'
                   f'{BRIDGE[0]}<br>{BRIDGE[1]}</div>')
        plain = BRIDGE[1].replace("<b>", "").replace("</b>", "")
        bold = BRIDGE[1].split("<b>")[1].split("</b>")[0]
        tw2 = (text_width(plain.replace(bold, ""), BRIDGE_PT, 400) + text_width(bold, BRIDGE_PT, 700)) / 72
        st = f'fill="none" stroke="{PLUM}" stroke-width="0.075" stroke-linecap="round" stroke-linejoin="round"'
        x0, y0 = bx + tw2 + 0.3, by + 1.5 * lh + 0.02  # after the second line, at its middle
        xq = cost_x + QUANTOS_W * s * 0.5              # under the Quantos
        yq = dy + 0.05 * s + bh + 0.12                 # just under its foot
        r = 0.3
        svg = [f'<path d="M{x0:.3f},{y0:.3f} L{xq - r:.3f},{y0:.3f} Q{xq:.3f},{y0:.3f} {xq:.3f},{y0 - r:.3f} '
               f'L{xq:.3f},{yq + 0.22:.3f}" {st}/>' + arrowhead((xq, yq), (0, -1), 0.3, 0.16)]
        ox, oy = x0 - 0.2, yq - 0.1
        out.append(overlay(name, ox, oy, xq + 0.4 - ox, y0 + 0.3 - oy, svg))
    return "\n".join(out)


def poster_landscape(ack_footer: bool = True) -> str:
    """54 x 36 in, the first poster's landscape geometry: plum column at the left, cards at the right. No title row:
    the cards start at the top. Since 10 Dec 2026 (Ethan on PR 227: "see what can be done to maximize the size of
    things on the 4 panel area"): narrower margins (0.9 in at the right, 1.03 in after the plum column), the top
    drawings at 111 % to fill the wider card, and the footer at its full size ("Don't make the footer smaller, just
    make the other things bigger"), with 0.75 in between the rows, 0.5 in above the footer and the render cut at its
    empty sides (RENDER). The bridge under the chemistry was there on 10 Dec 2026 only (BRIDGE). The acknowledgements
    are the footer's last two lines since 11 Dec 2026 (ack_footer, as on the HIYER file); from 10 to 11 Dec they sat at
    the foot of the plum column (ack_footer=False)."""
    body = []
    pw, ph = p0_size()
    plum_w = 20.37
    body.append(f'<div class="plum" style="left:0;top:0;width:{plum_w}in;height:36in"></div>')
    L, R, top, gap, ps = 21.4, 53.1, 0.9, 0.75, 2.15
    foot = 35.5 - footer_h(ps, ack=ack_footer)        # the footer's last line ends 0.5 in above the page's foot
    if ack_footer:                                    # the billboard and the pictograph, centred in the column's height
        ack, bt = "", max(0.9, (36 - (BILL_H + VIA_H + PIC_GAP + ph)) / 2)
    else:                                             # centred above the acknowledgements at the column's foot
        ack = plum_ack(1.42, 35.5, plum_w - 2.6)
        ack_top = float(ack.split("top:")[1].split("in")[0])
        bt = max(0.9, (ack_top - 0.6 - (BILL_H + VIA_H + PIC_GAP + ph)) / 2)
    body.append(f'<h1 class="bill" style="left:1.42in;top:{bt:.3f}in;width:18.6in">{BILL}</h1>')
    if VIA:
        body.append(f'<p class="via" style="left:1.42in;top:{bt + BILL_H + VIA_GAP:.3f}in;width:18.6in">{VIA}</p>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:1.30in;top:{bt + BILL_H + VIA_H + PIC_GAP:.3f}in;width:{pw}in;height:{ph}in">')
    if ack:
        body.append(ack)
    cw = R - L
    s = round((cw - 1.25) / 27.4, 3)                  # both drawings across the card: 0.35 in either side, 0.55 between
    card_h = top_card_h(s)
    chem_x = L + 0.35
    body.append(top_card(L, top, cw, chem_x, chem_x + 13.40 * s + 0.55, h=card_h, s=s))
    hy = top + card_h + gap                           # lower headings; their cards 2.836 in below, as on the first poster
    cy = hy + 2.836
    low_h = foot - 0.5 - cy
    wc, g = 14.6, 1.1                                 # chain card, gap; the hardware card takes the rest
    body.append(heading(H_CHAIN, L - 0.13, hy, wc + 0.4))
    body.append(chain_card(L, cy, wc, low_h, pw=7.0, big=True))
    body.append(heading(H_HW, L + wc + g, hy, cw - wc - g))
    body.append(hardware_card(L + wc + g, cy, cw - wc - g, low_h, price_pt=48))
    body.append(footer(L, R, foot, ps=ps, lw=5.72, qs=2.75, ack=ack_footer))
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
PLUM43, GUT43, GUT43R = 18.0, 0.9, 0.75  # the plum column; the gaps after it and at the right edge (1.6 and 1.6 until 10 Dec 2026)
PIC43 = 0.92                            # the pictograph's scale here: its words 32 -> 29 pt (the portrait had 91 %)
TOP43_S = 0.991                         # the chemistry and cost drawings' scale here (0.932 until 10 Dec 2026)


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


def poster_landscape_43(ack_footer: bool = True) -> str:
    """48.06 x 36 in: poster C's landscape in HIYER's 4:3 shape (see W43). Since 10 Dec 2026 (Ethan on PR 227: "see
    what can be done to maximize the size of things on the 4 panel area so that it is more readable (more concerned
    about the 4 panels than the authors and such below)"), then "Don't make the footer smaller, just make the other
    things bigger": the cards start 0.75 in from the top instead of 1.8 in, reach 0.75 in from the right edge instead
    of 1.6 in and start 0.9 in after the plum column instead of 1.6 in; the rows are 0.75 in apart instead of 1.25 in
    and the footer 0.5 in under them; the acknowledgements moved to the foot of the plum column; the footer keeps its
    full size (headshots 2.0 in, names 32 pt, affiliations 30 pt, QR code 2.75 in, logos 5.2 in) and ends 0.5 in
    above the page's foot instead of 1.1 in. So the cards are 28.4 in wide instead of 26.9, the top drawings print at
    99 % instead of 93 %, the lower cards are 14.2 in tall instead of 12.3, the prompts are 36 pt instead of 32,
    the agent's pictures 4.2 in tall instead of 3.6, the render, cut at its empty sides, 10.6 in tall instead of 8.8,
    and its labels 40 pt instead of 36. Since 11 Dec 2026 the bridge under the chemistry is gone (BRIDGE), so the
    top card is 1.58 in shorter and the lower cards that much taller.

    ack_footer=True, the print file since 11 Dec 2026 (Ethan on PR 227: "Try a version with the acknowledgements in
    the footer as well (you can make other things just a little smaller again if needed). Let me compare them both.",
    then "Leave acknowledgements at the the bottom on the right. I like that better."): the acknowledgements are the
    footer's last two lines, centred under the affiliations as the HIYER line was until 10 Dec 2026, and the plum
    column has the billboard and pictograph alone, centred in its height. Nothing else gets smaller: the footer keeps
    its full size and is 1.06 in taller, which comes out of the lower cards (still 0.5 in taller than on 10 Dec 2026,
    with the bridge gone). ack_footer=False puts them at the foot of the plum column, as poster-hiyer.pdf had them for
    a day; its overlays are named *_43p, so it builds beside the print file without overwriting its overlays."""
    body = []
    sfx = "_43" if ack_footer else "_43p"
    pw, ph = p0_size()
    pw, ph = pw * PIC43, ph * PIC43
    bill_h = BILL43_LINES * BILL43_PT * 1.13 / 72
    gap = PIC_GAP
    if ack_footer:                       # the billboard and the pictograph, centred in the column's height
        ack, bt = "", max(0.9, (36 - (bill_h + gap + ph)) / 2)
    else:                                # centred above the acknowledgements at the column's foot
        ack = plum_ack(1.05, 35.5, PLUM43 - 1.9)
        ack_top = float(ack.split("top:")[1].split("in")[0])
        bt = max(0.9, (ack_top - 0.6 - (bill_h + gap + ph)) / 2)
    body.append(f'<div class="plum" style="left:0;top:0;width:{PLUM43}in;height:36in"></div>')
    body.append(f'<h1 class="bill" style="left:1.05in;top:{bt:.3f}in;width:{PLUM43 - 1.45:.2f}in;font-size:{BILL43_PT}pt">{BILL}</h1>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:{(PLUM43 - pw) / 2:.3f}in;top:{bt + bill_h + gap:.3f}in;width:{pw:.3f}in;height:{ph:.3f}in">')
    if ack:
        body.append(ack)
    L = PLUM43 + GUT43                   # the cards' left edge
    R = W43 - GUT43R                     # and right edge
    cw = R - L                           # 28.41 in (26.86 until 10 Dec 2026)
    top, gap, ps = 0.75, 0.75, 2.0
    foot = 35.5 - footer_h(ps, ack=ack_footer)
    s = TOP43_S
    card_h = top_card_h(s)
    chem_x = L + 0.35
    cost_x = chem_x + 13.40 * s + 0.55
    body.append(top_card(L, top, cw, chem_x, cost_x, h=card_h, s=s, name="overlay_bridge" + sfx))
    hy = top + card_h + gap
    cy = hy + 2.836
    low_h = foot - 0.5 - cy
    # chain card, gap; the hardware card takes the rest. Since 11 Dec 2026 the chain card is 13.0 in wide (13.4 before):
    # with the bridge gone the lower cards are taller, the render is limited by its card's width and two of the agent's
    # three pictures by their height, so the 0.4 in moved to the hardware card makes the render 11.1 in tall instead of
    # 10.6, and the taller rows still make those two pictures bigger (the prompts keep their 6.3 in and their line breaks)
    wc, g = 13.0, 0.9
    body.append(heading(H_CHAIN, L - 0.13, hy, wc + 0.4))
    body.append(chain_card(L, cy, wc, low_h, name="overlay_chain" + sfx, pw=6.3, big=True))
    body.append(heading(H_HW, L + wc + g, hy, cw - wc - g))
    body.append(hardware_card(L + wc + g, cy, cw - wc - g, low_h, name="overlay_hardware" + sfx, price_pt=48))
    if FLOW:
        e = max(0.0, (card_h - top_card_h(s)) / 4)
        body.append(flow_aids(L, R, top + 0.5 + e, chem_x + 0.04, cost_x - 0.15, top + card_h, hy,
                              L - 0.13, L + wc + g, name="overlay_flow" + sfx))
    body.append(footer(L, R, foot, ps=ps, lw=5.2, affil_w=16.5, qs=2.75, ack=ack_footer))
    return "\n".join(body)


PORTRAIT_BILL = (104, 6)    # (pt, lines) in the band beside the pictograph, 14.0 in wide; option 1 was (104, 3)


def poster_portrait(ack_footer: bool = True) -> str:
    """36 x 48 in, the first poster's portrait arrangement: a plum band across the top (here with the pictograph
    beside the billboard, as the landscape keeps it in the plum column), one wide card with two halves (with the
    bridge under the chemistry on 10 Dec 2026 only), two cards below, and the footer at its full size. Since 11 Dec
    2026 the acknowledgements are the footer's last two lines, as on the landscapes (ack_footer), and the billboard is
    centred in the band; from 10 to 11 Dec they sat at the foot of the band under the billboard (ack_footer=False)."""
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
    bw = px - 0.55 - L
    if ack_footer:                               # the billboard (and its via line, if any), centred in the band
        ack, by = "", (band - bill_h - via_h) / 2
    else:                                        # the acknowledgements at the band's foot, the billboard centred above
        ack = plum_ack(L, band - 0.45, bw - 0.4)
        ack_top = float(ack.split("top:")[1].split("in")[0])
        by = (ack_top - 0.5 - bill_h - via_h) / 2
    body.append(f'<h1 class="bill" style="left:{L}in;top:{by:.3f}in;width:{bw:.3f}in;font-size:{bill_pt}pt">{BILL}</h1>')
    if VIA:
        body.append(f'<p class="via" style="left:{L}in;top:{by + bill_h + VIA_GAP:.3f}in;width:{bw:.3f}in;font-size:{via_pt}pt">{VIA}</p>')
    body.append(f'<img class="abs" src="{P0_SVG}" alt="{PICTO_ALT}" '
                f'style="left:{px:.3f}in;top:{pad}in;width:{pic_w:.3f}in;height:{pic_h}in">')
    if ack:
        body.append(ack)
    w1, gap2 = 16.0, 1.2              # chain card, gap; the hardware card takes the rest
    x2 = L + w1 + gap2
    ps = 2.15
    foot = 47.5 - footer_h(ps, ack=ack_footer)
    T, row_gap = band + 0.55, 0.55
    card_h = top_card_h(1.0)
    hb = T + card_h + row_gap
    cy = hb + 2.836
    low_h = foot - 0.5 - cy
    # top card: chemistry inset like the landscape's; the cost half lines up with the hardware card below
    body.append(top_card(L, T, cw, L + 0.40, x2 + 0.15, h=card_h, name="overlay_bridge_portrait"))
    body.append(heading(H_CHAIN, L - 0.13, hb, w1))
    body.append(chain_card(L, cy, w1, low_h, name="overlay_chain_portrait", pw=8.5))
    body.append(heading(H_HW, x2, hb, R - x2))
    body.append(hardware_card(x2, cy, R - x2, low_h, name="overlay_hardware_portrait", lab_pt=36))
    body.append(footer(L, R, foot, ps=ps, qs=2.75, lw=5.72, ack=ack_footer))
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
.card {{ background: #fff; box-shadow: {CARD_SHADOW}; }}
.hd {{ line-height: 1.33; color: {INK}; white-space: nowrap; }}
.hd b {{ font-weight: 700; }}
.q {{ color: {GREY}; }}
.prompt {{ background: #f4f4f4; border-radius: 0.28in; padding: 0.22in 0.3in 0.26in; }}
.prompt .who {{ display: flex; align-items: center; gap: 0.18in; font-size: 30pt; font-weight: 700; line-height: 1; margin-bottom: 0.14in; }}
.prompt .who img {{ width: 0.72in; height: 0.72in; border-radius: 50%; object-fit: cover; }}
.prompt p {{ margin: 0; font-size: 32pt; line-height: 1.28; }}
.prompt mark {{ background: #fff1a8; color: inherit; padding: 0 0.04in; }}
.prompt.big .who {{ font-size: 32pt; }}
.prompt.big .who img {{ width: 0.8in; height: 0.8in; }}
.prompt.big p {{ font-size: 36pt; }}
.out.big figcaption {{ font-size: 32pt; }}
.bridge {{ line-height: 1.2; color: {PLUM}; white-space: nowrap; }}
.bridge b {{ font-weight: 900; }}
.ack {{ line-height: 1.25; color: #fff; white-space: nowrap; }}
.out {{ margin: 0; border-radius: 0.14in; overflow: hidden; background: #fff; }}
.out img {{ width: 100%; height: 100%; object-fit: contain; display: block; }}
.out figcaption {{ position: absolute; left: 0; right: 0; bottom: 0; background: rgba(255,255,255,0.92); font-size: 30pt; white-space: nowrap;
                   font-weight: 700; line-height: 1.2; padding: 0.06in 0.16in 0.1in; }}
.lab {{ font-size: {LAB_PT}pt; line-height: 1.2; white-space: nowrap; }}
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
    write_render_crop()
    (HERE / "poster.html").write_text(page(poster_landscape(), 54, 36,
        "Our generatively prototyped three-auger powder dispenser could allow chemists to go home at night (multi-doser poster C, landscape, 54 x 36 in)"))
    (HERE / "poster-portrait.html").write_text(page(poster_portrait(), 36, 48,
        "Our generatively prototyped three-auger powder dispenser could allow chemists to go home at night (multi-doser poster C, portrait, 36 x 48 in)"))
    (HERE / "poster-4x3.html").write_text(page(poster_landscape_43(), round(W43, 4), 36,
        "Our generatively prototyped three-auger powder dispenser could allow chemists to go home at night (multi-doser poster C, landscape in HIYER's 4:3 shape, 48.06 x 36 in; fit_hiyer.py makes the 26.7 x 20 in copy)"))
    render_overlays()
    write_qr()
    print("wrote poster.html, poster-portrait.html, poster-4x3.html,", QR_ASSET, "and",
          ", ".join(n for n, _, _ in OVERLAYS))


if __name__ == "__main__":
    main()
