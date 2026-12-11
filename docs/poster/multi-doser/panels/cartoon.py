"""Flat, 2D cartoon pieces for the pictograph (panel 0), drawn by us in SVG. Units are pt.

Every function returns an SVG fragment. (x, y) is the point the object stands on: the middle of its
foot, on the bench or floor, unless the docstring says otherwise.
"""
from __future__ import annotations

SKIN = "#d39a6e"
HAIR = "#3a2433"
COAT = "#ffffff"
COAT_LINE = "#d9cdd8"
GOGGLE = "#a9d8f2"
OUTLINE = "#1d0519"


def glove(cx: float, cy: float, s: float = 1.0, fill: str = "#ffffff") -> str:
    """A lab glove (a mitten with a cuff), centred on (cx, cy), about 30 x 40 pt at s = 1."""
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s})">'
            f'<path d="M-10,14 L-10,-8 Q-10,-20 0,-20 Q10,-20 10,-8 L10,2 L14,-4 Q19,-9 22,-4 Q24,0 20,5 '
            f'L12,16 L12,14 Z" fill="{fill}"/>'
            f'<rect x="-12" y="13" width="26" height="9" rx="2.5" fill="{fill}" opacity="0.78"/>'
            '</g>')


def sun(cx: float, cy: float, r: float = 20.0, fill: str = "#fbe2a3") -> str:
    rays = []
    import math
    for k in range(8):
        a = k * math.pi / 4
        x1, y1 = cx + math.cos(a) * (r + 7), cy + math.sin(a) * (r + 7)
        x2, y2 = cx + math.cos(a) * (r + 16), cy + math.sin(a) * (r + 16)
        rays.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{fill}" stroke-width="5" stroke-linecap="round"/>')
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"/>' + "".join(rays)


def moon(cx: float, cy: float, r: float = 22.0, fill: str = "#fbe2a3", bg: str = "#31092d") -> str:
    """A crescent: a disc with a disc of the background colour bitten out of it."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"/>'
            f'<circle cx="{cx + r * 0.45:.1f}" cy="{cy - r * 0.3:.1f}" r="{r * 0.86:.1f}" fill="{bg}"/>')


def bench(x0: float, x1: float, y: float, fill: str = "#6d4a69") -> str:
    return f'<rect x="{x0:.1f}" y="{y:.1f}" width="{x1 - x0:.1f}" height="10" rx="3" fill="{fill}"/>'


def flask(x: float, y: float, s: float = 1.0, liquid: str = "#c9b8c7", glass: str = "#ffffff",
          bands: tuple[str, ...] = ()) -> str:
    """An Erlenmeyer flask on a stir plate, standing on (x, y). About 70 x 100 pt at s = 1.
    `bands` are thin layers of colour in the liquid (the powders it has had)."""
    g = [f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">',
         '<rect x="-38" y="-14" width="76" height="14" rx="3" fill="#8f7a8c"/>',
         '<circle cx="-24" cy="-7" r="3.5" fill="#1d0519"/>']
    body = "M-10,-96 L-10,-66 L-32,-22 Q-34,-16 -28,-16 L28,-16 Q34,-16 32,-22 L10,-66 L10,-96 Z"
    g.append(f'<path d="M-24,-40 L24,-40 L32,-22 Q34,-16 28,-16 L-28,-16 Q-34,-16 -32,-22 Z" fill="{liquid}"/>')
    yy = -22.0
    for col in bands:
        g.append(f'<path d="M-30,{yy:.1f} L30,{yy:.1f}" stroke="{col}" stroke-width="5"/>')
        yy -= 6.0
    g.append(f'<path d="{body}" fill="none" stroke="{glass}" stroke-width="4" stroke-linejoin="round"/>')
    g.append(f'<path d="M-14,-96 L14,-96" stroke="{glass}" stroke-width="5" stroke-linecap="round"/>')
    g.append("</g>")
    return "".join(g)


def balance(x: float, y: float, s: float = 1.0, body: str = "#c9b8c7", pan: str = "#ffffff") -> str:
    """A lab balance standing on (x, y), about 90 x 40 pt."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            f'<rect x="-45" y="-30" width="90" height="30" rx="5" fill="{body}"/>'
            f'<rect x="-36" y="-22" width="30" height="13" rx="2" fill="{OUTLINE}"/>'
            f'<rect x="-6" y="-36" width="12" height="6" fill="{body}"/>'
            f'<rect x="-34" y="-41" width="68" height="6" rx="3" fill="{pan}"/>'
            '</g>')


def chemist_at_bench(x: float, y: float, s: float = 1.0, reach: float = 120.0, spatula_powder: str = "#eb6263") -> str:
    """A chemist behind the bench (upper body above y), facing right, holding a spatula out by `reach` pt.
    (x, y) is the middle of the coat where it meets the bench."""
    r = reach / s
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            # coat (upper body) and collar
            f'<path d="M-46,0 L-40,-74 Q-36,-96 -10,-100 L10,-100 Q36,-96 40,-74 L46,0 Z" fill="{COAT}"/>'
            f'<path d="M-10,-100 L0,-80 L10,-100" fill="none" stroke="{COAT_LINE}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M0,-80 L0,0" stroke="{COAT_LINE}" stroke-width="3"/>'
            # head, hair, goggles
            f'<rect x="-8" y="-112" width="16" height="16" fill="{SKIN}"/>'
            f'<circle cx="0" cy="-138" r="28" fill="{SKIN}"/>'
            f'<path d="M-29,-140 Q-30,-172 0,-170 Q28,-170 29,-146 Q14,-158 -6,-156 Q-20,-154 -29,-140 Z" fill="{HAIR}"/>'
            f'<rect x="-6" y="-146" width="40" height="17" rx="8" fill="{GOGGLE}" stroke="{OUTLINE}" stroke-width="3"/>'
            f'<path d="M-6,-138 L-26,-140" stroke="{OUTLINE}" stroke-width="3"/>'
            f'<path d="M14,-114 Q20,-110 26,-114" fill="none" stroke="{OUTLINE}" stroke-width="3" stroke-linecap="round"/>'
            # arm out to the right, gloved hand, spatula
            f'<path d="M26,-84 Q{r * 0.45:.1f},-70 {r - 20:.1f},-62" fill="none" stroke="{COAT}" stroke-width="22" stroke-linecap="round"/>'
            f'<circle cx="{r - 14:.1f}" cy="-62" r="12" fill="#ffffff" stroke="{COAT_LINE}" stroke-width="3"/>'
            f'<path d="M{r - 6:.1f},-60 L{r + 40:.1f},-50" stroke="#8f7a8c" stroke-width="5" stroke-linecap="round"/>'
            f'<ellipse cx="{r + 42:.1f}" cy="-51" rx="9" ry="5" fill="{spatula_powder}"/>'
            '</g>')


def chemist_loading(x: float, y: float, s: float = 1.0, jar: str = "#338ced") -> str:
    """A chemist behind the bench, both hands up, tipping a jar of powder (to load a hopper) to the right."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            f'<path d="M-46,0 L-40,-74 Q-36,-96 -10,-100 L10,-100 Q36,-96 40,-74 L46,0 Z" fill="{COAT}"/>'
            f'<path d="M-10,-100 L0,-80 L10,-100" fill="none" stroke="{COAT_LINE}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M0,-80 L0,0" stroke="{COAT_LINE}" stroke-width="3"/>'
            f'<rect x="-8" y="-112" width="16" height="16" fill="{SKIN}"/>'
            f'<circle cx="0" cy="-138" r="28" fill="{SKIN}"/>'
            f'<path d="M-29,-140 Q-30,-172 0,-170 Q28,-170 29,-146 Q14,-158 -6,-156 Q-20,-154 -29,-140 Z" fill="{HAIR}"/>'
            f'<rect x="-6" y="-146" width="40" height="17" rx="8" fill="{GOGGLE}" stroke="{OUTLINE}" stroke-width="3"/>'
            f'<path d="M-6,-138 L-26,-140" stroke="{OUTLINE}" stroke-width="3"/>'
            f'<path d="M14,-114 Q20,-110 26,-114" fill="none" stroke="{OUTLINE}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M28,-84 Q60,-112 84,-128" fill="none" stroke="{COAT}" stroke-width="22" stroke-linecap="round"/>'
            f'<g transform="translate(96,-140) rotate(55)">'
            f'<rect x="-14" y="-24" width="28" height="40" rx="5" fill="#ffffff" opacity="0.92"/>'
            f'<rect x="-14" y="-2" width="28" height="18" rx="4" fill="{jar}"/>'
            f'<rect x="-16" y="-30" width="32" height="8" rx="2" fill="{jar}"/>'
            '</g>'
            f'<circle cx="86" cy="-128" r="12" fill="#ffffff" stroke="{COAT_LINE}" stroke-width="3"/>'
            '</g>')


def sleeper_in_bed(x: float, y: float, s: float = 1.0, blanket: str = "#8f6a8b", pillow: str = "#ffffff") -> str:
    """Someone asleep in bed under a blanket, with a nightcap. (x, y) is the middle of the bed's feet on the floor;
    about 250 x 120 pt at s = 1."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            # frame: headboard on the left, legs
            f'<rect x="-128" y="-108" width="18" height="108" rx="6" fill="#6d4a69"/>'
            f'<rect x="-116" y="-44" width="244" height="26" rx="6" fill="#6d4a69"/>'
            f'<rect x="118" y="-60" width="12" height="60" rx="4" fill="#6d4a69"/>'
            f'<rect x="-112" y="-56" width="236" height="16" rx="6" fill="#e8dfe7"/>'
            # pillow, head, nightcap
            f'<ellipse cx="-74" cy="-66" rx="36" ry="15" fill="{pillow}"/>'
            f'<circle cx="-66" cy="-84" r="22" fill="{SKIN}"/>'
            f'<path d="M-88,-88 Q-80,-118 -50,-104 Q-28,-96 -6,-118 Q-14,-90 -46,-92 Q-70,-92 -88,-88 Z" fill="#c9b8c7"/>'
            f'<circle cx="-4" cy="-120" r="8" fill="#ffffff"/>'
            f'<path d="M-62,-80 Q-56,-76 -50,-80" fill="none" stroke="{OUTLINE}" stroke-width="3" stroke-linecap="round"/>'
            # blanket over the body
            f'<path d="M-50,-58 Q-44,-92 0,-88 Q60,-86 92,-72 Q120,-66 122,-56 L122,-46 L-50,-46 Z" fill="{blanket}"/>'
            f'<path d="M-50,-60 Q-30,-66 -16,-62" fill="none" stroke="#ffffff" stroke-width="4" stroke-linecap="round" opacity="0.6"/>'
            '</g>')


def house(x: float, y: float, w: float, h: float, stroke: str = "#c9b8c7", fill: str = "none") -> str:
    """The outline of a house standing on (x, y): walls w x h, a roof on top."""
    roof = h * 0.42
    return (f'<path d="M{x - w / 2:.1f},{y:.1f} V{y - h:.1f} L{x:.1f},{y - h - roof:.1f} L{x + w / 2:.1f},{y - h:.1f} V{y:.1f} Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="5" stroke-linejoin="round"/>')


# ---------------------------------------------------------------- poster C's chemists (Ethan, PR 227, 10 Dec 2026:
# "do some work on the two images of the chemist working (dosing by hand and loading the augers)")
# One figure for both scenes, drawn in profile facing right: hair, ear, safety glasses with an eye behind them, nose
# and a smile placed on the face (the first drawing's mouth sat on the chin); a lab coat with lapels and a pocket;
# sleeves with an outline so an arm reads against the coat; light-blue nitrile gloves. Each scene shows the powder
# moving: off the spatula into the flask, and out of the jar into the auger's hopper.
GLOVE = "#bfe3f7"
SKIN_SHADE = "#bd8457"


def _coat() -> str:
    return (f'<path d="M-46,0 L-40,-74 Q-36,-96 -10,-100 L10,-100 Q36,-96 40,-74 L46,0 Z" fill="{COAT}"/>'
            f'<path d="M-13,-100 L0,-74 L13,-100" fill="none" stroke="{COAT_LINE}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M0,-74 L0,0" stroke="{COAT_LINE}" stroke-width="3"/>'
            f'<rect x="-35" y="-60" width="21" height="17" rx="3" fill="none" stroke="{COAT_LINE}" stroke-width="3"/>'
            f'<path d="M-29,-60 L-29,-71" stroke="#338ced" stroke-width="4" stroke-linecap="round"/>')


def _head() -> str:
    return (f'<rect x="-9" y="-114" width="18" height="18" fill="{SKIN_SHADE}"/>'
            f'<circle cx="0" cy="-138" r="28" fill="{SKIN}"/>'
            f'<path d="M24,-148 Q35,-139 29,-130 L23,-131 Z" fill="{SKIN}"/>'
            f'<path d="M-29,-131 Q-34,-171 2,-171 Q31,-170 31,-149 Q19,-158 4,-155 Q-8,-152 -12,-142 Q-17,-131 -29,-125 Z" fill="{HAIR}"/>'
            f'<ellipse cx="-11" cy="-136" rx="6" ry="8.5" fill="{SKIN_SHADE}"/>'
            f'<path d="M7,-142 L-6,-139" stroke="{OUTLINE}" stroke-width="3" stroke-linecap="round"/>'
            f'<rect x="6" y="-151" width="22" height="17" rx="6" fill="{GOGGLE}" stroke="{OUTLINE}" stroke-width="3"/>'
            f'<circle cx="19" cy="-142.5" r="3.2" fill="{OUTLINE}"/>'
            f'<path d="M12,-123 Q19,-116 26,-124" fill="none" stroke="{OUTLINE}" stroke-width="3" stroke-linecap="round"/>')


def _arm(pts, w: float = 21.0) -> tuple[str, str]:
    """The sleeve's outline and its fill, drawn either side of the coat so the outline shows only off the coat."""
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{COAT_LINE}" stroke-width="{w + 5}" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<path d="{d}" fill="none" stroke="{COAT}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def _glove(cx: float, cy: float, r: float = 11.5) -> str:
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{GLOVE}" stroke="{OUTLINE}" stroke-width="2.5"/>'


def chemist_dosing(x: float, y: float, s: float = 1.0, powder: str = "#eb6263") -> str:
    """A chemist behind the bench tipping a spatula of powder into a flask at their right. (x, y) is the middle of
    the coat where it meets the bench; the spatula's tip is at (x + 170 s, y - 104 s), and three grains fall from it
    to y - 74 s, so a flask whose mouth is at x + 172 s (cartoon.flask: mouth 96 pt above the bench) catches them."""
    line, fill = _arm([(30, -86), (76, -84), (110, -114)])
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            + line + _coat() + _head() + fill
            + f'<path d="M116,-116 L162,-106" stroke="#e8dfe7" stroke-width="5.5" stroke-linecap="round"/>'
            + f'<path d="M158,-108 Q170,-112 176,-103 Q166,-98 158,-102 Z" fill="{powder}"/>'
            + _glove(112, -116)
            + "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{powder}"/>'
                      for cx, cy, r in ((173, -93, 3.6), (170, -84, 3.2), (174, -75, 3.6)))
            + '</g>')


def chemist_pouring(x: float, y: float, s: float = 1.0, jar: str = "#eb6263") -> str:
    """A chemist behind the bench pouring an open jar of powder into a hopper at their right: the arm up, the jar
    tipped mouth-down, a stream of grains under it. (x, y) is the middle of the coat on the bench; the grains fall from
    about (x + 118 s, y - 160 s) to (x + 118 s, y - 134 s), where the hopper's mouth should be."""
    line, fill = _arm([(30, -88), (62, -122), (86, -160)])
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            + line + _coat() + _head() + fill
            # the jar, tipped 120 degrees clockwise so its open mouth points down and to the right
            + f'<g transform="translate(101,-176) rotate(120)">'
              f'<rect x="-14" y="-17" width="28" height="38" rx="5" fill="#ffffff" fill-opacity="0.95"/>'
              f'<path d="M-14,-17 L14,-17 L14,2 L-14,2 Z" fill="{jar}"/>'
              f'<rect x="-16" y="-21" width="32" height="6" rx="2" fill="#ffffff"/>'
              '</g>'
            + _glove(88, -162)
            + "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{jar}"/>'
                      for cx, cy, r in ((119, -158, 3.8), (116, -149, 3.4), (120, -141, 3.8), (117, -133, 3.2)))
            + '</g>')


def jar(x: float, y: float, s: float = 1.0, powder: str = "#eb6263", glass: str = "#ffffff") -> str:
    """A closed jar of powder standing on (x, y), about 28 x 40 pt."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            f'<rect x="-14" y="-34" width="28" height="34" rx="5" fill="{glass}" fill-opacity="0.95"/>'
            f'<rect x="-14" y="-17" width="28" height="17" rx="4" fill="{powder}"/>'
            f'<rect x="-16" y="-42" width="32" height="9" rx="2.5" fill="{powder}"/>'
            '</g>')


def wall_clock(cx: float, cy: float, r: float = 30.0, face: str = "#ffffff", ink: str = "#1d0519",
               loop: str = "#ffffff") -> str:
    """A wall clock at ten o'clock with a looping arrow round it: again every hour."""
    import math
    ticks = []
    for k in range(12):
        a = k * math.pi / 6
        r0 = r * (0.72 if k % 3 == 0 else 0.8)
        ticks.append(f'<path d="M{cx + r0 * math.sin(a):.1f},{cy - r0 * math.cos(a):.1f} '
                     f'L{cx + r * 0.9 * math.sin(a):.1f},{cy - r * 0.9 * math.cos(a):.1f}" stroke="{ink}" '
                     f'stroke-width="{2.6 if k % 3 == 0 else 1.6}" stroke-linecap="round"/>')
    ra = r + 11                                           # the loop: most of a circle, clockwise, then an arrowhead
    a0, a1 = math.radians(-100), math.radians(200)
    pts = [(cx + ra * math.cos(a0 + (a1 - a0) * k / 40), cy + ra * math.sin(a0 + (a1 - a0) * k / 40)) for k in range(41)]
    tx, ty = pts[-1]
    d = (-math.sin(a1), math.cos(a1))                     # clockwise tangent at the end
    n = (-d[1], d[0])
    head = (f'<path d="M{tx + 9 * d[0]:.1f},{ty + 9 * d[1]:.1f} L{tx - 4 * d[0] + 7 * n[0]:.1f},{ty - 4 * d[1] + 7 * n[1]:.1f} '
            f'L{tx - 4 * d[0] - 7 * n[0]:.1f},{ty - 4 * d[1] - 7 * n[1]:.1f} Z" fill="{loop}"/>')
    return (f'<path d="M' + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + f'" fill="none" stroke="{loop}" '
            f'stroke-width="4" stroke-linecap="round"/>' + head
            + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{face}"/>' + "".join(ticks)
            + f'<path d="M{cx:.1f},{cy:.1f} L{cx - r * 0.42:.1f},{cy - r * 0.24:.1f}" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>'
            + f'<path d="M{cx:.1f},{cy:.1f} L{cx:.1f},{cy - r * 0.66:.1f}" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
            + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.5" fill="{ink}"/>')
