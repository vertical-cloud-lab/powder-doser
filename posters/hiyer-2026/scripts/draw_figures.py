# Writes the poster's three drawings as SVG into ../svg/ (make_assets.py renders them to PNG):
#   powder_bed.svg   - a laser powder-bed printer in cross-section: powder fused into solid parts, layer by layer
#   stress_test.svg  - a printed test bar pulled in a pair of grips until it breaks
#   rocket_badge.svg - the "space program" symbol
# Units: 100 viewBox units = 1 inch on the poster, and build_poster.py places each drawing at that natural size, so a
# label PT (44.4 units) tall prints at 32 pt, the size of all the poster's small text.
import math, pathlib, random

OUT = pathlib.Path(__file__).resolve().parent.parent / 'svg'
OUT.mkdir(exist_ok=True)
NAVY, ROYAL, INK = '#002E5D', '#0062B8', '#1B2A3A'
FONT = "font-family=\"Arial, 'Liberation Sans', Helvetica, sans-serif\""
DPI = 300
PT = 32 / 72 * 100          # a 32 pt label, in viewBox units


def svg(w, h, body, defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * DPI // 100}" height="{h * DPI // 100}" '
            f'viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>\n')


def label(x, y, text, size=PT, anchor='start', weight='normal', fill=INK):
    lines = text.split('\n')
    tsp = ''.join(f'<tspan x="{x}" dy="{0 if i == 0 else round(size * 1.15, 1)}">{t}</tspan>' for i, t in enumerate(lines))
    return f'<text x="{x}" y="{y}" font-size="{size:.1f}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" {FONT}>{tsp}</text>'


def leader(x1, y1, x2, y2):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{x2}" cy="{y2}" r="5" fill="{INK}"/>')


# ------------------------------------------------------------------ powder bed
def powder_bed():
    # The machine is drawn in its own coordinates and scaled into the middle of the canvas (S, TX, TY), so the labels
    # around it can be full size (32 pt on the poster) and the whole drawing still fits the width of a card.
    W, H = 1330, 612            # canvas: 13.3 x 6.12 in on the poster
    S, TX, TY = 0.92, 66, -12.24
    X0, X1 = 330, 1090          # inside of the build cylinder
    TOP, PLATE = 300, 560       # powder surface, top of the build plate
    BASE = 640                  # bottom of the walls and the piston
    LAYER = 9
    LX = 745                    # where the laser meets the powder
    rnd = random.Random(7)

    # parts: polygons in the cross-section. B is an arch whose underside is held up by loose powder.
    partA = [(395, PLATE), (395, 392), (545, 392), (545, PLATE)]
    partB = [(615, PLATE), (615, TOP + LAYER), (860, TOP + LAYER), (860, PLATE), (812, PLATE), (812, 452)]
    arc = [(812 - 70 + 70 * math.cos(t), 452 - 0 + 70 * -math.sin(t) * 0.9) for t in [i * math.pi / 24 for i in range(25)]]
    partB += arc + [(672, PLATE)]
    partC = [(935, PLATE), (935, TOP + LAYER), (1030, TOP + LAYER), (1030, PLATE)]
    parts = [partA, partB, partC]

    def inside(px, py, poly):
        c = False
        for i in range(len(poly)):
            x1, y1 = poly[i]; x2, y2 = poly[i - 1]
            if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
                c = not c
        return c

    def in_part(x, y, pad):
        return any(inside(x + dx, y + dy, p) for p in parts for dx, dy in ((0, 0), (pad, 0), (-pad, 0), (0, pad), (0, -pad)))

    # powder: jittered hexagonal packing, kept out of the parts and out of the fused track
    circles = []
    r0 = 6.2
    row = 0
    y = TOP + r0
    while y < PLATE - r0 + 1:
        x = X0 + r0 + (r0 if row % 2 else 0)
        while x < X1 - r0:
            r = r0 * rnd.uniform(0.72, 1.12)
            jx, jy = rnd.uniform(-1.2, 1.2), rnd.uniform(-1.0, 1.0)
            cx, cy = x + jx, y + jy
            fused = TOP <= cy <= TOP + LAYER and 615 <= cx <= LX + 10
            top_layer = cy < TOP + LAYER          # the fresh layer lies over everything, parts included
            if (top_layer or not in_part(cx, cy, r * 0.8)) and not fused:
                shade = rnd.choice(['#C9D2DD', '#BFC9D5', '#D3DBE4', '#B6C1CE'])
                circles.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{shade}" stroke="#8D9AAA" stroke-width="1"/>')
            x += 2 * r0
        y += r0 * 1.732
        row += 1
    # the mound the recoater pushes along
    mound = []
    for i in range(70):
        cx = rnd.uniform(288, 322); top = TOP - 34 * max(0, 1 - (cx - 288) / 40) ** 0.7
        cy = rnd.uniform(top + 4, TOP - 4)
        mound.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rnd.uniform(4.5, 6.8):.1f}" fill="#C9D2DD" stroke="#8D9AAA" stroke-width="1"/>')

    def poly(p):
        return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)

    layer_lines = ''.join(f'<line x1="{X0}" y1="{yy}" x2="{X1}" y2="{yy}" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="1.6"/>'
                          for yy in range(TOP + LAYER, PLATE, LAYER))
    defs = f'''
      <linearGradient id="metal" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#6E7C8C"/><stop offset="0.45" stop-color="#A7B3C0"/><stop offset="1" stop-color="#76869A"/></linearGradient>
      <linearGradient id="wall" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#2E3D4F"/><stop offset="1" stop-color="#465A70"/></linearGradient>
      <linearGradient id="track" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#A7B3C0"/><stop offset="0.55" stop-color="#E9A06A"/><stop offset="0.85" stop-color="#FF7A1A"/><stop offset="1" stop-color="#FFD24D"/></linearGradient>
      <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#FF9A3D" stop-opacity="0.25"/><stop offset="1" stop-color="#FF6A1A" stop-opacity="0.95"/></linearGradient>
      <radialGradient id="pool"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.35" stop-color="#FFE680"/>
        <stop offset="0.7" stop-color="#FF8A1F" stop-opacity="0.8"/><stop offset="1" stop-color="#FF6A1A" stop-opacity="0"/></radialGradient>
      <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
      <clipPath id="partsclip">{''.join(f'<polygon points="{poly(p)}"/>' for p in parts)}</clipPath>
      <marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" fill="{ROYAL}"/></marker>'''
    b = []
    # machine floor either side of the build cylinder, cylinder walls, plate and piston
    b.append(f'<rect x="190" y="{TOP}" width="{X0 - 30 - 190}" height="34" fill="url(#wall)"/>')
    b.append(f'<rect x="{X1 + 30}" y="{TOP}" width="40" height="34" fill="url(#wall)"/>')
    b.append(f'<rect x="{X0 - 30}" y="{TOP}" width="30" height="{BASE - TOP}" fill="url(#wall)"/>')
    b.append(f'<rect x="{X1}" y="{TOP}" width="30" height="{BASE - TOP}" fill="url(#wall)"/>')
    b.append(f'<rect x="{X0}" y="{TOP}" width="{X1 - X0}" height="{PLATE - TOP}" fill="#E6EBF1"/>')
    b += circles
    b.append(f'<g>{"".join(f"<polygon points=\"{poly(p)}\" fill=\"url(#metal)\" stroke=\"#4E5D6E\" stroke-width=\"2.5\"/>" for p in parts)}</g>')
    b.append(f'<g clip-path="url(#partsclip)">{layer_lines}</g>')
    b.append(f'<rect x="{X0}" y="{PLATE}" width="{X1 - X0}" height="26" fill="#56677A" stroke="#3B4B5E" stroke-width="2"/>')
    b.append(f'<rect x="{(X0 + X1) / 2 - 32}" y="{PLATE + 26}" width="64" height="{BASE - PLATE - 26}" fill="#6B7A8C"/>')
    b += mound
    # fused track cooling behind the laser, melt pool, sparks
    b.append(f'<rect x="615" y="{TOP}" width="{LX - 615 + 8}" height="{LAYER}" fill="url(#track)"/>')
    # recoater blade
    b.append(f'<rect x="248" y="226" width="60" height="18" rx="4" fill="{NAVY}"/>')
    b.append(f'<path d="M262,244 L294,244 L290,{TOP - 1} L266,{TOP - 1} Z" fill="{NAVY}"/>')
    b.append(f'<line x1="330" y1="208" x2="470" y2="208" stroke="{ROYAL}" stroke-width="9" marker-end="url(#ah)"/>')
    # scanner and beam
    b.append(f'<path d="M{LX + 12},120 L{LX - 4},{TOP} L{LX + 6},{TOP} Z" fill="url(#beam)" filter="url(#glow)"/>')
    b.append(f'<line x1="{LX + 12}" y1="118" x2="{LX + 1}" y2="{TOP}" stroke="#FFB347" stroke-width="7" filter="url(#glow)"/>')
    b.append(f'<line x1="{LX + 12}" y1="118" x2="{LX + 1}" y2="{TOP}" stroke="#FFF2B3" stroke-width="3"/>')
    b.append(f'<ellipse cx="{LX + 2}" cy="{TOP + 4}" rx="40" ry="16" fill="url(#pool)" filter="url(#glow)"/>')
    b.append(f'<ellipse cx="{LX + 2}" cy="{TOP + 4}" rx="16" ry="6" fill="#FFF6D0"/>')
    for i in range(9):
        a = math.radians(rnd.uniform(200, 340)); L = rnd.uniform(16, 40)
        x0, y0 = LX + 2 + 10 * math.cos(a), TOP + 2 + 6 * math.sin(a)
        b.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x0 + L * math.cos(a):.1f}" y2="{y0 + L * math.sin(a):.1f}" '
                 f'stroke="#FFD24D" stroke-width="3" stroke-linecap="round"/>')
    b.append(f'<rect x="{LX - 108}" y="22" width="240" height="82" rx="10" fill="{NAVY}"/>')
    b.append(f'<path d="M{LX - 10},104 L{LX + 34},104 L{LX + 24},122 L{LX},122 Z" fill="{ROYAL}"/>')
    b.append(label(LX + 12, 79, 'LASER', PT / S, 'middle', 'bold', '#FFFFFF'))   # 32 pt once scaled
    for dx in (-60, 60):   # the plate steps down
        b.append(f'<line x1="{(X0 + X1) / 2 + dx}" y1="{PLATE + 46}" x2="{(X0 + X1) / 2 + dx}" y2="650" stroke="{ROYAL}" '
                 f'stroke-width="9" marker-end="url(#ah)"/>')

    # labels, at full size outside the scaled machine. m() takes a point on the machine to the canvas.
    def m(x, y):
        return round(TX + S * x, 1), round(TY + S * y, 1)
    t = [label(12, 62, 'Blade spreads a\nthin layer of powder'), leader(322, 128, *m(278, 226)),
         label(900, 52, 'Laser melts powder\ninto solid metal'), leader(896, 122, *m(LX + 10, TOP - 10)),
         label(1148, 340, 'Loose\npowder'), leader(1140, 326.7, *m(1062, 368.4)),
         label(1148, 455, 'Solid\nmetal\nparts'), leader(1140, 441.7, *m(985, 493.4)),
         label(12, 426, 'Build plate\nlowers one\nlayer at a time'), leader(298, 515, *m(X0 + 8, PLATE + 13))]
    body = f'<g transform="translate({TX} {TY}) scale({S})">{"".join(b)}</g>{"".join(t)}'
    (OUT / 'powder_bed.svg').write_text(svg(W, H, body, defs))


# ------------------------------------------------------------------ stress test
def stress_test():
    W, H = 560, 684
    cx = 280
    defs = f'''
      <linearGradient id="bar" gradientUnits="userSpaceOnUse" x1="{cx - 42}" y1="0" x2="{cx + 42}" y2="0">
        <stop offset="0" stop-color="#7D8A99"/><stop offset="0.45" stop-color="#D3DAE2"/><stop offset="1" stop-color="#8A97A6"/></linearGradient>
      <linearGradient id="grip" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#2E3D4F"/><stop offset="0.5" stop-color="#4E6278"/><stop offset="1" stop-color="#2E3D4F"/></linearGradient>
      <radialGradient id="hot"><stop offset="0" stop-color="#FF7A1A" stop-opacity="0.9"/><stop offset="1" stop-color="#FF7A1A" stop-opacity="0"/></radialGradient>'''
    # dog-bone outline: tabs 84 wide, gauge 40 wide, necking to 30 at the break
    tw, gw, nw = 42, 20, 14
    ytab0, ytab1, yg0, yg1, ybot0, ybot1 = 150, 236, 268, 416, 448, 534
    yn = (yg0 + yg1) / 2
    right = (f'M{cx},{ytab0} L{cx + tw},{ytab0} L{cx + tw},{ytab1} C{cx + tw},{ytab1 + 22} {cx + gw},{yg0 - 14} {cx + gw},{yg0} '
             f'L{cx + gw},{yn - 34} Q{cx + gw},{yn - 6} {cx + nw},{yn} Q{cx + gw},{yn + 6} {cx + gw},{yn + 34} '
             f'L{cx + gw},{yg1} C{cx + gw},{yg1 + 14} {cx + tw},{ybot0 - 22} {cx + tw},{ybot0} L{cx + tw},{ybot1} L{cx},{ybot1} Z')
    import re
    left = re.sub(r'(\d+(?:\.\d+)?),', lambda m: f'{2 * cx - float(m.group(1)):g},', right)
    b = []
    # pull rods with arrowheads (the arrows are the machine pulling)
    def arrow(y_tip, y_tail, up):
        s = -1 if up else 1
        head = 64
        return (f'<path d="M{cx - 22},{y_tail} L{cx - 22},{y_tip - s * head} L{cx - 52},{y_tip - s * head} L{cx},{y_tip} '
                f'L{cx + 52},{y_tip - s * head} L{cx + 22},{y_tip - s * head} L{cx + 22},{y_tail} Z" fill="{ROYAL}"/>')
    b.append(arrow(4, 112, True))
    b.append(arrow(H - 4, 572, False))
    # fill both halves without a stroke, then stroke only the outer edges, so no seam shows down the middle
    for half in (right, left):
        b.append(f'<path d="{half}" fill="url(#bar)" stroke="url(#bar)" stroke-width="1.5"/>')
    for half in (right, left):
        b.append(f'<path d="{half[:-2]}" fill="none" stroke="#4E5D6E" stroke-width="3"/>')
    # gauge marks like the real bars
    for yy in (yg0 + 22, yg1 - 22):
        b.append(f'<line x1="{cx - gw}" y1="{yy}" x2="{cx + gw}" y2="{yy}" stroke="#1B2A3A" stroke-width="4"/>')
    # grips (wedge jaws) over the tabs
    b.append(f'<path d="M{cx - 92},104 L{cx + 92},104 L{cx + 74},214 L{cx - 74},214 Z" fill="url(#grip)"/>')
    b.append(f'<path d="M{cx - 74},470 L{cx + 74},470 L{cx + 92},580 L{cx - 92},580 Z" fill="url(#grip)"/>')
    for k in range(6):
        y1 = 122 + k * 15; y2 = 562 - k * 15
        b.append(f'<line x1="{cx - 60}" y1="{y1}" x2="{cx + 60}" y2="{y1}" stroke="#7F93A8" stroke-width="2.5"/>')
        b.append(f'<line x1="{cx - 60}" y1="{y2}" x2="{cx + 60}" y2="{y2}" stroke="#7F93A8" stroke-width="2.5"/>')
    # the break
    b.append(f'<ellipse cx="{cx}" cy="{yn}" rx="70" ry="30" fill="url(#hot)"/>')
    b.append(f'<path d="M{cx - nw - 2},{yn - 3} L{cx - 6},{yn + 5} L{cx + 1},{yn - 5} L{cx + 7},{yn + 4} L{cx + nw + 2},{yn - 2}" '
             f'fill="none" stroke="#C2410C" stroke-width="5" stroke-linejoin="round"/>')
    for s in (-1, 1):
        for k, (dx, dy) in enumerate(((30, -26), (40, 0), (30, 26))):
            b.append(f'<line x1="{cx + s * (nw + 12)}" y1="{yn + dy * 0.35}" x2="{cx + s * (nw + 12 + dx * 0.9)}" y2="{yn + dy}" '
                     f'stroke="#E4572E" stroke-width="4" stroke-linecap="round"/>')
    b.append(label(cx + 100, 68, 'PULL', PT, 'start', 'bold', ROYAL))
    b.append(label(cx + 100, H - 36, 'PULL', PT, 'start', 'bold', ROYAL))
    b.append(label(cx - 92, yn - 14, 'Bar', PT, 'end'))
    b.append(label(cx - 92, yn + 37, 'stretches', PT, 'end'))
    b.append(label(cx + 92, yn - 14, 'and', PT, 'start'))
    b.append(label(cx + 92, yn + 37, 'breaks', PT, 'start', 'bold', '#C2410C'))
    (OUT / 'stress_test.svg').write_text(svg(W, H, ''.join(b), defs))


# ------------------------------------------------------------------ rocket badge
def rocket_badge():
    W = H = 500
    c = 250
    rnd = random.Random(3)
    defs = f'''
      <radialGradient id="sky" cx="0.35" cy="0.3" r="0.9"><stop offset="0" stop-color="#0A4C8F"/><stop offset="1" stop-color="{NAVY}"/></radialGradient>
      <linearGradient id="body" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.6" stop-color="#F1F5FA"/>
        <stop offset="1" stop-color="#C9D6E5"/></linearGradient>
      <linearGradient id="flame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE680"/><stop offset="0.5" stop-color="#FFA53A"/>
        <stop offset="1" stop-color="#FF6A1A" stop-opacity="0"/></linearGradient>
      <clipPath id="disc"><circle cx="{c}" cy="{c}" r="236"/></clipPath>'''
    b = [f'<circle cx="{c}" cy="{c}" r="244" fill="#FFFFFF"/>',
         f'<circle cx="{c}" cy="{c}" r="236" fill="url(#sky)"/>']
    stars = []
    for _ in range(26):
        x, y = rnd.uniform(40, 460), rnd.uniform(40, 460)
        if math.hypot(x - c, y - c) > 215 or abs((x - c) - (c - y)) < 90:
            continue
        s = rnd.uniform(2, 5)
        stars.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{s:.1f}" fill="#FFFFFF" opacity="{rnd.uniform(0.55, 1):.2f}"/>')
    b.append(f'<g clip-path="url(#disc)">{"".join(stars)}'
             f'<path d="M{c - 236},{c + 150} Q{c - 60},{c + 90} {c + 236},{c + 190} L{c + 236},{c + 260} L{c - 236},{c + 260} Z" fill="{ROYAL}" opacity="0.55"/></g>')
    # the rocket, drawn pointing up, then turned 45 degrees to the upper right
    r = []
    r.append(f'<path d="M{c - 26},{c + 98} Q{c},{c + 200} {c + 26},{c + 98} Z" fill="url(#flame)"/>')
    r.append(f'<path d="M{c - 15},{c + 98} Q{c},{c + 160} {c + 15},{c + 98} Z" fill="#FFF2B3"/>')
    r.append(f'<path d="M{c - 32},{c + 70} L{c - 72},{c + 112} L{c - 72},{c + 70} L{c - 40},{c + 20} Z" fill="{ROYAL}"/>')
    r.append(f'<path d="M{c + 32},{c + 70} L{c + 72},{c + 112} L{c + 72},{c + 70} L{c + 40},{c + 20} Z" fill="{ROYAL}"/>')
    r.append(f'<path d="M{c},{c - 150} C{c + 46},{c - 112} {c + 50},{c - 40} {c + 42},{c + 92} L{c - 42},{c + 92} '
             f'C{c - 50},{c - 40} {c - 46},{c - 112} {c},{c - 150} Z" fill="url(#body)" stroke="{NAVY}" stroke-width="6"/>')
    r.append(f'<path d="M{c},{c - 150} C{c + 26},{c - 129} {c + 36},{c - 104} {c + 40},{c - 82} L{c - 40},{c - 82} '
             f'C{c - 36},{c - 104} {c - 26},{c - 129} {c},{c - 150} Z" fill="{ROYAL}" stroke="{NAVY}" stroke-width="6"/>')
    r.append(f'<circle cx="{c}" cy="{c - 26}" r="24" fill="{NAVY}" stroke="#FFFFFF" stroke-width="0"/>')
    r.append(f'<circle cx="{c}" cy="{c - 26}" r="17" fill="#7FB2E5"/>')
    r.append(f'<path d="M{c - 9},{c - 36} A13,13 0 0 1 {c + 6},{c - 39}" stroke="#FFFFFF" stroke-width="5" fill="none" stroke-linecap="round"/>')
    r.append(f'<rect x="{c - 6}" y="{c + 30}" width="12" height="78" rx="5" fill="{NAVY}"/>')
    r.append(f'<path d="M{c - 30},{c + 92} L{c + 30},{c + 92} L{c + 22},{c + 106} L{c - 22},{c + 106} Z" fill="#7D8A99"/>')
    b.append(f'<g transform="rotate(42 {c} {c}) translate(0 6)">{"".join(r)}</g>')
    # motion streaks
    for k, (dx, dy, L) in enumerate(((-150, 92, 70), (-118, 128, 54), (-176, 50, 40))):
        x0, y0 = c + dx, c + dy
        b.append(f'<line x1="{x0}" y1="{y0}" x2="{x0 - L * 0.74}" y2="{y0 + L * 0.67}" stroke="#FFFFFF" stroke-width="7" '
                 f'stroke-linecap="round" opacity="0.65"/>')
    b.append(f'<circle cx="{c}" cy="{c}" r="236" fill="none" stroke="{ROYAL}" stroke-width="8"/>')
    (OUT / 'rocket_badge.svg').write_text(svg(W, H, ''.join(b), defs))


if __name__ == '__main__':
    powder_bed(); stress_test(); rocket_badge()
    print('wrote', ', '.join(p.name for p in sorted(OUT.glob('*.svg'))))
