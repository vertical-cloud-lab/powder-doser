"""Write poster.html: the multi-doser poster on the first powder-doser poster's landscape layout.

    python make_poster.py                # -> poster.html
    python build.py                      # -> poster.pdf, poster.png, checks (type size, overflow)
    python ../html_to_pptx.py poster.html && cp build/poster.pptx .   # PowerPoint copy

Geometry is the first poster's (original/poster.html, 54 x 36 in, from powder-doser-betterposter.pptx):
plum column 0-20.37 in; title top right; one white card across the top row with a heading in each half;
two headings and cards below; footer with the QR code, the authors' headshots with names, and the
logos. Headings use its three-line style: plain, bold, grey, 48 pt.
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
H_CHEM = ("In a living polymerization,", "the dosing schedule sets the polymer", "so chemists dose by hand, hour by hour")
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


def chain_card(left, top, w, h):
    out = [f'<div class="card" style="left:{left}in;top:{top}in;width:{w}in;height:{h}in"></div>']
    row_h = 3.22
    y = top + 0.33
    px0 = left + 0.33            # prompt bubble
    pw = 6.45
    ox0 = left + 7.55            # output image
    ow = w - (ox0 - left) - 0.33
    oh = 2.98
    svg = []
    for i, (who, head, pre, hl, post, img, cap) in enumerate(CHAIN):
        by = y + i * (row_h + 0.11)
        out.append(
            f'<div class="prompt" style="left:{px0}in;top:{by}in;width:{pw}in">'
            f'<div class="who"><img src="assets/heads/{head}_round.png" alt=""><span>{who}</span></div>'
            f'<p>{pre}<mark>{hl}</mark>{post}</p></div>')
        out.append(
            f'<figure class="out" style="left:{ox0}in;top:{by}in;width:{ow}in;height:{oh}in">'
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
    out.append(overlay("overlay_chain", left, top, w, h, svg))
    return "\n".join(out)


def hardware_card(left, top, w, h):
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
    out.append(overlay("overlay_hardware", left, top, w, h, svg))
    return "\n".join(out)


def footer():
    out = []
    qx, qy, qs = 22.75, 30.75, 2.75
    out.append(f'<img class="abs" src="assets/qr_project_page.svg" alt="QR code: vertical-cloud-lab.github.io/powder-doser" '
               f'style="left:{qx}in;top:{qy}in;width:{qs}in;height:{qs}in">')
    out.append(f'<div class="url" style="left:{qx + qs + 0.3}in;top:{qy + 0.18}in;width:3.6in">Project page<br>'
               f'<b>vertical-cloud-lab<br>.github.io/<br>powder-doser</b></div>')
    x0, x1 = 29.75, 45.15
    tw = (x1 - x0) / len(AUTHORS)
    ps = 2.15
    for i, (first, last, head, mark) in enumerate(AUTHORS):
        tx = x0 + i * tw
        out.append(f'<img class="head" src="assets/heads/{head}.jpg" alt="{first} {last}" '
                   f'style="left:{tx + (tw - ps) / 2:.3f}in;top:30.6in;width:{ps}in;height:{ps}in">')
        nm = f'<b>{first}</b><br>{last}{mark}'
        out.append(f'<div class="name" style="left:{tx:.3f}in;top:{30.6 + ps + 0.08:.3f}in;width:{tw:.3f}in">{nm}</div>')
    out.append(f'<div class="affil" style="left:{x0}in;top:34.0in;width:{x1 - x0}in">'
               'Mechanical Engineering, Brigham Young University · *Chemistry, University of Utah</div>')
    out.append('<img class="abs" src="assets/vcl_logo.png" alt="Vertical Cloud Laboratory" style="left:45.75in;top:30.75in;width:5.72in;height:1.551in">')
    out.append('<img class="abs" src="assets/byu_logo.png" alt="Brigham Young University" style="left:46.85in;top:32.6in;width:3.52in;height:1.775in">')
    return "\n".join(out)


def poster() -> str:
    body = []
    # plum column: billboard, status, pictograph
    body.append(f'<div class="plum"></div>')
    body.append('<h1 class="bill" style="left:1.42in;top:6.45in;width:18.6in">We designed a <strong>three-powder doser</strong> '
                'to <strong class="tw">run overnight</strong></h1>')
    body.append('<p class="status" style="left:1.42in;top:12.55in;width:18.4in">Design only · not yet built or tested</p>')
    body.append('<img class="abs" src="../panels/out/p0_pictograph_c.svg" alt="A dose of A or B every hour. Two 24-hour strips '
                'from 8 AM to 8 AM. By hand, dosing stops after work. With the doser, dosing would continue overnight while the '
                'chemist sleeps." style="left:1.30in;top:15.05in;width:17.76in;height:14.03in">')
    # title
    body.append('<h2 class="title" style="left:22.75in;top:0.62in;width:29in">Generative prototyping of a three-feed<br>'
                'powder doser for self-driving chemistry labs</h2>')
    # top card: chemistry | cost
    body.append('<div class="card" style="left:22.75in;top:4.664in;width:28.7165in;height:10.8813in"></div>')
    body.append(heading(H_CHEM, 23.14, 5.18, 13.9))
    body.append('<img class="abs" src="../panels/out/chem_v3.svg" alt="Three dosing schedules with the same powders A, B and C: '
                'all at once gives a mixed chain; one after another gives three long blocks; taking turns hourly gives six '
                'short blocks" style="left:23.10in;top:8.20in;width:13.40in;height:7.05in">')
    body.append(heading(H_COST, 36.90, 5.18, 14.56))
    body.append('<img class="abs" src="../figures/bottleneck_panel.png" alt="Commercial powder dispensers at $75k, $100k and $300k, '
                'and a $500 trickler with a $1,500 balance, which jams on fine powders" style="left:37.05in;top:8.25in;width:14.0in;height:7.2in">')
    # bottom row
    body.append(heading(H_CHAIN, 22.62, 16.30, 14.2))
    body.append(chain_card(22.75, 19.136, 13.2917, 10.5267))
    body.append(heading(H_HW, 38.51, 16.30, 13.9))
    body.append(hardware_card(38.51, 19.136, 12.96, 10.5267))
    body.append(footer())
    return "\n".join(body)


CSS = f"""
@page {{ size: 54in 36in; margin: 0; }}
@font-face {{ font-family: "PosterSans"; font-weight: 300; src: url("../fonts/PosterSans-Light.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 400; src: url("../fonts/PosterSans-Regular.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 400; font-style: italic; src: url("../fonts/PosterSans-Italic.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 700; src: url("../fonts/PosterSans-Bold.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 900; src: url("../fonts/PosterSans-Black.woff2") format("woff2"); }}
html, body {{ margin: 0; padding: 0; background: #8c8c8c; }}
.poster-page {{ position: relative; width: 54in; height: 36in; overflow: hidden; background: #fff; color: {INK};
               font-family: "PosterSans", "Lato", sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
@media screen {{ .poster-page {{ transform-origin: 0 0; transform: scale(var(--preview-scale, 1)); }} }}
.poster-page > * {{ position: absolute; margin: 0; box-sizing: border-box; }}
.abs {{ position: absolute; object-fit: contain; }}
.plum {{ left: 0; top: 0; width: 20.37in; height: 36in; background: {PLUM}; }}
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
.over {{ position: absolute; pointer-events: none; overflow: visible; }}
.over .ar {{ fill: none; stroke: {INK}; stroke-width: 0.045; stroke-linecap: round; stroke-linejoin: round; }}
.over .ar2 {{ fill: none; stroke: {CLAUDE}; stroke-width: 0.045; stroke-linecap: round; stroke-linejoin: round; }}
.over .lead {{ fill: none; stroke: #666; stroke-width: 0.03; }}
.over .dot {{ fill: #666; }}
.badge {{ width: 0.72in; height: 0.72in; border-radius: 50%; background: #fff; border: 0.11in solid; box-sizing: border-box;
          font-size: 34pt; font-weight: 900; line-height: 0.5in; text-align: center; color: #191919; }}
.lab {{ font-size: 36pt; line-height: 1.2; white-space: nowrap; }}
.price {{ font-size: 44pt; line-height: 1.2; }}
.url {{ font-size: 30pt; line-height: 1.2; }}
.head {{ object-fit: cover; }}
.name {{ font-size: 32pt; line-height: 1.12; text-align: center; }}
.affil {{ font-size: 30pt; line-height: 1.2; text-align: center; white-space: nowrap; }}
"""


def main() -> None:
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>We designed a three-powder doser to run overnight (multi-doser poster, landscape C, 54 x 36 in)</title>
<!-- Made by make_poster.py on the first powder-doser poster's landscape layout. Edit that, not this file.
     Sources for every word, number and picture: SOURCES.md. -->
<style>{CSS}</style>
</head>
<body>
<main class="poster-page">
{poster()}
</main>
<script>
// fit the poster to the window on screen; printing uses the real size
function fit() {{ const s = Math.min(innerWidth / (54 * 96), innerHeight / (36 * 96)); document.documentElement.style.setProperty('--preview-scale', s); }}
if (!matchMedia('print').matches) {{ addEventListener('resize', fit); fit(); }}
</script>
</body>
</html>
"""
    (HERE / "poster.html").write_text(html)
    render_overlays()
    print("wrote", HERE / "poster.html", "and", ", ".join(n for n, _, _ in OVERLAYS))


if __name__ == "__main__":
    main()
