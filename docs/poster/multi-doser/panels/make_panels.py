"""Write the five poster panels as HTML/SVG (then run build_panels.py to render them).

    python make_panels.py            # writes p0_*.html ... p4_*.html, grid_2x2.html

Panels (sizes are the slots on the 54 x 36 in landscape poster):
  p0  bottom of the plum finding column, 18.5 x 15.5 in: by hand vs with the doser, a pictograph
  p1  2x2 top left,  13.889 x 12.389 in: the powder-dispensing bottleneck (prices)
  p2  2x2 top right: the chemistry (mass vs time writes the polymer's sequence)
  p3  2x2 bottom left: the design (three augers, one balance, one beaker)
  p4  2x2 bottom right: how we built it (prompts and agent runs in #204)

Every number drawn here is in DATA below, with where it came from.
"""
from __future__ import annotations

import json
from pathlib import Path

from svgkit import PT_PER_IN, esc, page, rich, runs, text_width, zigzag_right

HERE = Path(__file__).resolve().parent

CARD_W_IN, CARD_H_IN = 14.97, 12.59            # each card of the 2x2 grid in poster-landscape.html at 3fdd17d (1078 x 906 pt)
W, H = CARD_W_IN * PT_PER_IN, CARD_H_IN * PT_PER_IN
PAD = 44.0                                     # 0.61 in

DATA = {
    "prices": [
        # name, usd, note, source
        {"key": "chronect", "name": "CHRONECT XPR workstation", "usd": 300_000,
         "source": "the lab's 2026 powder-doser poster (slide 1 of powder-doser-betterposter.pptx)"},
        {"key": "mti", "name": "MTI robotic dosing line", "usd": 100_000,
         "source": "the lab's 2026 powder-doser poster"},
        {"key": "quantos", "name": "Mettler Toledo Quantos", "usd": 75_000,
         "source": "the lab's 2026 poster; paper/background/01 estimates $30k-50k standalone"},
        {"key": "ours", "name": "Our three-powder doser", "usd": 2_360, "parts": 860, "balance": 1_500,
         "source": "docs/poster/three-auger/figures/cost.json (parts priced 1 Dec 2026, A&D balance)"},
    ],
}

INK, INK2, RULE = "#191919", "#666666", "#c2c2c2"
A, B, C = "#ec4647", "#257de0", "#00b894"          # powders (see panels.css)
A_D, B_D, C_D = "#eb6263", "#338ced", "#00a888"    # the same on the plum column
GREY_FILL, GREY_DARK, GLASS = "#b9b9b9", "#8a8a8a", "#e8eef3"


# ---------------------------------------------------------------- icons (drawn by us, flat, grey)
def icon_chronect(x, y, s=1.0):
    g = [f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" aria-label="robotic powder workstation">',
         f'<rect x="0" y="70" width="160" height="44" rx="5" fill="{GREY_FILL}"/>',
         f'<rect x="8" y="114" width="12" height="6" fill="{GREY_DARK}"/><rect x="140" y="114" width="12" height="6" fill="{GREY_DARK}"/>',
         f'<rect x="8" y="16" width="50" height="54" rx="3" fill="{GLASS}" stroke="{GREY_DARK}" stroke-width="2.5"/>',
         f'<rect x="26" y="22" width="14" height="22" rx="2" fill="{GREY_DARK}"/>',
         f'<rect x="20" y="56" width="26" height="6" rx="1" fill="{GREY_DARK}"/>',
         f'<rect x="64" y="50" width="42" height="20" rx="2" fill="#d6d6d6"/>']
    for i in range(5):
        g.append(f'<rect x="{67 + i * 8}" y="40" width="5" height="12" rx="1.5" fill="{GREY_DARK}"/>')
    g += [f'<circle cx="134" cy="66" r="10" fill="{GREY_DARK}"/>',
          f'<path d="M134,62 L120,26 L94,36" fill="none" stroke="{GREY_DARK}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
          f'<path d="M94,36 l-6,8 M94,36 l-9,-2" stroke="{GREY_DARK}" stroke-width="4" stroke-linecap="round"/>',
          "</g>"]
    return "".join(g)


def icon_mti(x, y, s=1.0):
    g = [f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" aria-label="robotic dosing line">',
         f'<rect x="0" y="100" width="160" height="12" rx="3" fill="{GREY_FILL}"/>',
         f'<rect x="44" y="14" width="7" height="88" fill="{GREY_DARK}"/><rect x="150" y="14" width="7" height="88" fill="{GREY_DARK}"/>',
         f'<rect x="44" y="12" width="113" height="8" rx="2" fill="{GREY_DARK}"/>']
    for i in range(6):
        cx = 60 + i * 17
        g.append(f'<path d="M{cx - 7},22 L{cx + 7},22 L{cx + 7},40 L{cx + 2},52 L{cx - 2},52 L{cx - 7},40 Z" fill="{GLASS}" stroke="{GREY_DARK}" stroke-width="2"/>')
    g += [f'<circle cx="18" cy="96" r="9" fill="{GREY_DARK}"/>',
          f'<path d="M18,92 L10,56 L34,44" fill="none" stroke="{GREY_DARK}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>',
          "</g>"]
    return "".join(g)


def icon_quantos(x, y, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" aria-label="benchtop powder balance">'
            f'<rect x="38" y="92" width="84" height="26" rx="5" fill="{GREY_FILL}"/>'
            f'<rect x="58" y="100" width="44" height="10" rx="2" fill="{GREY_DARK}"/>'
            f'<rect x="46" y="34" width="68" height="58" rx="3" fill="{GLASS}" stroke="{GREY_DARK}" stroke-width="2.5"/>'
            f'<rect x="70" y="2" width="20" height="40" rx="3" fill="{GREY_DARK}"/>'
            f'<path d="M74,42 L86,42 L82,52 L78,52 Z" fill="{GREY_DARK}"/>'
            f'<rect x="62" y="78" width="36" height="5" rx="1" fill="{GREY_DARK}"/>'
            "</g>")


def icon_tristar(x, y, s=1.0, colors=(A, B, C), ink="#3d3d3d", glass=GLASS):
    """The tri-star doser, flat: three auger tubes (one per powder) over a beaker on a balance."""
    a, b, c = colors
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" aria-label="three-auger doser">'
            f'<rect x="40" y="104" width="80" height="14" rx="4" fill="{GREY_FILL}"/>'
            f'<path d="M64,74 L96,74 L93,104 L67,104 Z" fill="{glass}" stroke="{ink}" stroke-width="2.5"/>'
            f'<path d="M22,118 L44,54 M138,118 L116,54" stroke="{ink}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M40,54 L120,54" stroke="{ink}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M80,52 L80,8" stroke="{b}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M74,52 L30,18" stroke="{a}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M86,52 L130,18" stroke="{c}" stroke-width="13" stroke-linecap="round"/>'
            f'<circle cx="80" cy="56" r="7" fill="{ink}"/>'
            "</g>")


ICONS = {"chronect": icon_chronect, "mti": icon_mti, "quantos": icon_quantos, "ours": icon_tristar}


# ---------------------------------------------------------------- P1: the bottleneck
def p1_bottleneck() -> str:
    body = []
    body.append(rich(PAD, PAD + 38,
                     "As scientists build self-driving labs,\n**powder dispensing is a bottleneck:**\nthe robots that do it cost **$75k–$300k**",
                     cls="h", line_h=56))
    rows = DATA["prices"]
    top, row_h = 252.0, 140.0
    x_bar, max_len = 236.0, 740.0
    usd_max = max(r["usd"] for r in rows)
    for i, r in enumerate(rows):
        y0 = top + i * row_h
        ours = r["key"] == "ours"
        body.append(ICONS[r["key"]](PAD - 6, y0 + 8, 1.0))
        name_cls = "labb" if ours else "lab"
        body.append(f'<text x="{x_bar:.1f}" y="{y0 + 34:.1f}" class="{name_cls}">{esc(r["name"])}</text>')
        L = max_len * r["usd"] / usd_max
        by, bh = y0 + 52, 58.0
        if ours:
            # a stub of a receipt, striped with the three powders it doses
            third = bh / 3
            for k, col in enumerate((A, B, C)):
                body.append(f'<rect x="{x_bar:.1f}" y="{by + k * third:.1f}" width="{max(L, 5):.1f}" height="{third - 1.5:.1f}" fill="{col}"/>')
            body.append(f'<text x="{x_bar + max(L, 5) + 18:.1f}" y="{by + 42:.1f}" class="num">${r['usd']:,}</text>')
            body.append(f'<text x="{x_bar + max(L, 5) + 160:.1f}" y="{by + 41:.1f}" class="lab g">${r['parts']} parts + ${r['balance']:,} balance</text>')
        else:
            body.append(f'<path d="{zigzag_right(x_bar, by, L, bh, 9.7)}" fill="#f7f4ec" stroke="{RULE}" stroke-width="2"/>')
            label = f"${r['usd']:,}"
            if L > 400:
                body.append(f'<text x="{x_bar + L - 22:.1f}" y="{by + 42:.1f}" class="num" text-anchor="end">{label}</text>')
            else:
                body.append(f'<text x="{x_bar + L + 22:.1f}" y="{by + 42:.1f}" class="num">{label}</text>')
    body.append(rich(PAD, H - PAD - 24,
                     "Bar length = price. Approximate list prices; vendor quotes vary.\nOurs: parts priced 1 Dec 2026 and itemized on GitHub.",
                     cls="src", line_h=30))
    return page("As scientists build self-driving labs, powder dispensing is a bottleneck", CARD_W_IN, CARD_H_IN, "\n".join(body))

# ---------------------------------------------------------------- P3: the design
def badge(cx, cy, text, fill, r=25.0, ink="#ffffff", size=32, ring="#ffffff"):
    """A round tag with a letter or number in it, ringed in white so it reads on top of a render."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 4:.1f}" fill="{ring}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"/>'
            f'<text x="{cx:.1f}" y="{cy + size * 0.35:.1f}" text-anchor="middle" font-size="{size}" font-weight="900" '
            f'style="fill:{ink}">{esc(text)}</text>')


def p3_design() -> str:
    meta = json.loads((HERE / "assets" / "tristar_balance_clean.json").read_text())
    iw, ih = meta["size"]
    img_h = 622.0
    s = img_h / ih
    img_w = iw * s
    x0, y0 = 14.0, 220.0
    P = lambda px, py: (x0 + px * s, y0 + py * s)          # render pixels -> pt
    body = [rich(PAD, PAD + 38, "Three augers share **one beaker**\n**and one balance**, so nobody\nswaps augers by hand", cls="h", line_h=56)]
    body.append('<defs><linearGradient id="fadeR" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>'
                '<linearGradient id="fadeL" x1="1" x2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient></defs>')
    body.append(f'<image href="assets/tristar_balance_clean.jpg" x="{x0:.1f}" y="{y0:.1f}" width="{img_w:.1f}" height="{img_h:.1f}" preserveAspectRatio="xMidYMid meet"/>')
    # soften where the bench is cut off at the render's sides
    body.append(f'<rect x="{x0 + img_w - 70:.1f}" y="{y0:.1f}" width="72" height="{img_h:.1f}" fill="url(#fadeR)"/>')
    body.append(f'<rect x="{x0 - 2:.1f}" y="{y0:.1f}" width="40" height="{img_h:.1f}" fill="url(#fadeL)"/>')
    # A, B, C on the three auger caps (A: back module, B: front left, C: front right, as in the dosing animation)
    caps = {"A": (885, 80), "B": (420, 440), "C": (1689, 333)}
    off = {"A": (50, 4), "B": (-26, -42), "C": (40, -40)}
    for k, col in zip("ABC", (A, B, C)):
        cx, cy = P(*caps[k])
        dx, dy = off[k]
        body.append(badge(cx + dx, cy + dy, k, col))
    # the three steps, on the parts that do them (one module's set; the other two are the same)
    steps = {"1": (448, 1517), "2": (765, 601), "3": (1186, 702)}
    soff = {"1": (-40, 0), "2": (-40, -6), "3": (32, -4)}
    for k, (px, py) in steps.items():
        cx, cy = P(px, py)
        dx, dy = soff[k]
        body.append(badge(cx + dx, cy + dy, k, INK, r=23, size=30))
    # the key, in one column to the right of the render
    xk, yk = 676.0, 300.0
    for i, (k, col) in enumerate(zip("ABC", (A, B, C))):
        body.append(badge(xk + 24 + i * 62, yk, k, col, r=22, size=28))
    body.append(rich(xk, yk + 70, "**Three augers,**\none per powder", cls="lab", line_h=40))
    body.append(rich(xk, yk + 184, "**One beaker** and\n**one balance** weigh\nevery dose", cls="lab", line_h=40))
    body.append(rich(xk, yk + 338, "Three steps a dose:", cls="lab"))
    for i, (num, verb, part) in enumerate((("1", "Tilt", "actuator"), ("2", "Rotate", "stepper"), ("3", "Tap", "solenoid"))):
        yy = yk + 400 + i * 48
        body.append(badge(xk + 20, yy - 11, num, INK, r=19, size=28))
        body.append(rich(xk + 52, yy, f"**{verb}**  {{{part}}}", cls="lab"))
    body.append(rich(PAD, H - PAD + 2, "CAD render, Dec 2026 (issue #204). The prototype is being built.", cls="src"))
    return page("Three augers share one beaker and one balance", CARD_W_IN, CARD_H_IN, "\n".join(body))


# ---------------------------------------------------------------- P4: how we built it
ASKS_UTC = {  # issue #204: @claude asks per UTC day (28 from Ethan, 1 from Philip, on 10 Nov)
    "2026-11-07": 1, "2026-11-10": 2, "2026-11-12": 1, "2026-11-13": 2, "2026-11-17": 2, "2026-11-20": 2,
    "2026-11-21": 2, "2026-11-23": 2, "2026-11-24": 2, "2026-11-30": 1, "2026-12-01": 12,
}
DATA["issue204"] = {"asks": 29, "asks_ethan": 28, "asks_philip": 1, "runs": 27, "agent_minutes": 753,
                    "first_ask_utc": "2026-11-07T22:19:47Z", "last_run_utc": "2026-12-01T06:28:17Z",
                    "asks_per_utc_day": ASKS_UTC,
                    "source": "github.com/vertical-cloud-lab/powder-doser/issues/204 (comment times and 'Claude finished ... in' durations)"}


def p4_how_we_built_it() -> str:
    import datetime as dt
    GREEN, CLAUDE = "#23a06b", "#d9653b"
    body = []
    # kicker + status pill, as in animations/prompt_to_outcome.html and the MRS deck's slides 139 on
    body.append(runs(PAD, PAD + 22, [("powder-doser", "b g"), (" · issue 204 · Nov 7 – Dec 1, 2026", "g")], size=28))
    px0 = W - PAD - 150
    body.append(f'<rect x="{px0:.1f}" y="{PAD - 8:.1f}" width="150" height="42" rx="21" fill="none" stroke="{GREEN}" stroke-width="3"/>'
                f'<circle cx="{px0 + 24:.1f}" cy="{PAD + 13:.1f}" r="8" fill="{GREEN}"/>'
                f'<text x="{px0 + 42:.1f}" y="{PAD + 23:.1f}" font-size="28" font-weight="900" letter-spacing="2">BUILD</text>')
    body.append(rich(PAD, PAD + 104, "A chemist's need became\n**a three-auger design in 24 days,**\none GitHub comment at a time", cls="h", line_h=56))
    # the first ask, as a comment card
    cx0, cy0, cw, ch = PAD, 304.0, 512.0, 236.0
    body.append(f'<rect x="{cx0:.1f}" y="{cy0:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="14" fill="#ffffff" stroke="#e4e2dc" stroke-width="3"/>'
                f'<rect x="{cx0 + 1.5:.1f}" y="{cy0 + 1.5:.1f}" width="{cw - 3:.1f}" height="56" rx="13" fill="#fafaf7"/>'
                f'<path d="M{cx0 + 1.5:.1f},{cy0 + 58:.1f} H{cx0 + cw - 1.5:.1f}" stroke="#ecebe6" stroke-width="2"/>'
                f'<circle cx="{cx0 + 32:.1f}" cy="{cy0 + 29:.1f}" r="19" fill="#aab3c6"/>')
    body.append(runs(cx0 + 62, cy0 + 39, [("ethanw-24", "b g"), ("  student · Nov 7", "g")], size=28))
    ty = cy0 + 106
    body.append(runs(cx0 + 24, ty, [("@claude", "mention"), (" combine ", ""), ("2-3 of the", "hl")], size=32))
    body.append(runs(cx0 + 24, ty + 48, [("existing dispensing setups", "hl")], size=32))
    body.append(runs(cx0 + 24, ty + 96, [("on a single base", "hl"), (" …", "g")], size=32))
    # arrow to the result
    ax = cx0 + cw + 8
    body.append(f'<path d="M{ax:.1f},{cy0 + ch / 2:.1f} h34" stroke="{CLAUDE}" stroke-width="6" fill="none"/>'
                f'<path d="M{ax + 50:.1f},{cy0 + ch / 2:.1f} l-18,-13 v26 z" fill="{CLAUDE}"/>')
    # the result: Claude's tri-star concept (idea B2), 45 min after the ask
    rx0 = ax + 62
    rw = W - PAD - rx0
    body.append(f'<rect x="{rx0:.1f}" y="{cy0:.1f}" width="{rw:.1f}" height="{ch:.1f}" rx="14" fill="#ffffff" stroke="#e4e2dc" stroke-width="3"/>')
    body.append(f'<image href="assets/i204_b2_concept_crop.jpg" x="{rx0 + 10:.1f}" y="{cy0 + 8:.1f}" width="{rw - 20:.1f}" height="{ch - 66:.1f}" preserveAspectRatio="xMidYMid meet"/>')
    body.append(f'<circle cx="{rx0 + 26:.1f}" cy="{cy0 + ch - 31:.1f}" r="11" fill="{CLAUDE}"/>')
    body.append(runs(rx0 + 44, cy0 + ch - 21, [("45 min:", "b"), (" a tri-star", "")], size=28))
    # the numbers
    nums = [("29", "asks"), ("27", "agent runs"), ("12.5 h", "of agent time")]
    nx = [PAD, PAD + 300, PAD + 610]
    ny = cy0 + ch + 100
    for (n, lab), x in zip(nums, nx):
        body.append(f'<text x="{x:.1f}" y="{ny:.1f}" class="big">{esc(n)}</text>')
        body.append(f'<text x="{x:.1f}" y="{ny + 50:.1f}" class="lab g">{esc(lab)}</text>')
    # timeline: every ask as a dot on its day (Philip's in black), at most four to a column
    t0, t1 = dt.date(2026, 11, 7), dt.date(2026, 12, 1)
    lx0, lx1, ly = PAD + 10, W - PAD - 10, H - PAD - 52
    span = (t1 - t0).days
    X = lambda d: lx0 + (lx1 - lx0) * (d - t0).days / span
    body.append(f'<path d="M{lx0:.1f},{ly:.1f} H{lx1:.1f}" stroke="{RULE}" stroke-width="4" stroke-linecap="round"/>')
    for day, n in ASKS_UTC.items():
        d = dt.date.fromisoformat(day)
        cols = (n + 3) // 4
        for k in range(n):
            col_i, row_i = divmod(k, 4)
            xx = X(d) - (cols - 1 - col_i) * 15 if d == t1 else X(d) + (col_i - (cols - 1) / 2) * 15
            fill = INK if (day == "2026-11-10" and k == 1) else "#8a8a8a"
            body.append(f'<circle cx="{xx:.1f}" cy="{ly - 16 - row_i * 15:.1f}" r="6.5" fill="{fill}"/>')
    for day, lab, anchor in (("2026-11-07", "first ask", "start"), ("2026-11-20", "Onshape parts", "middle"),
                             ("2026-12-01", "poster figures", "end")):
        d = dt.date.fromisoformat(day)
        body.append(f'<text x="{X(d) - (8 if anchor == "start" else 0):.1f}" y="{ly + 40:.1f}" class="lab g t28" text-anchor="{anchor}">{esc(lab)}</text>')
    # Philip's question, the one black dot
    xp = X(dt.date(2026, 11, 10))
    body.append(f'<text x="{xp:.1f}" y="{ly - 56:.1f}" class="lab t28" text-anchor="middle">the chemist</text>')
    return page("A chemist's need became a three-auger design in 24 days", CARD_W_IN, CARD_H_IN, "\n".join(body))

# ---------------------------------------------------------------- P2: the chemistry
# An illustration of Philip Lampkin's description (#117, 20 Oct 2026): "dose once, then wait an hour, then dose
# the other" makes blocks; dosing A and B at once makes a "mixed" block; 0.25-5 g a dose; bigger doses, longer
# blocks; 5-25 g of polymer in the end. Not measured data.
SCHEDULE = [(0, {"A": 3}), (1, {"B": 3}), (2, {"A": 1}), (3, {"A": 2, "B": 2}), (4, {"C": 5}), (5, {"B": 1})]
DATA["p2_schedule"] = {"doses": [{"hour": h, "grams": d} for h, d in SCHEDULE],
                       "note": "illustration built from Philip Lampkin's comment in issue #117 (2026-10-20), not measured",
                       "source": "github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-6298772227"}
PCOL = {"A": A, "B": B, "C": C}
MIXED_ORDER = "ABBA"          # the four beads of the mixed block


def p2_chemistry() -> str:
    body = [rich(PAD, PAD + 38, "In a living polymerization,\n**the order of the doses becomes**\n**the order along the chain**",
                 cls="h", line_h=56)]
    # the run: total grams added vs hours, one step per dose
    total = sum(sum(d.values()) for _, d in SCHEDULE)
    hours = SCHEDULE[-1][0] + 1
    xc = W - PAD - 34                     # the chain
    x0, x6 = PAD + 112, xc - 56
    y0, ytop = 768.0, 286.0
    sx, sy = (x6 - x0) / hours, (y0 - ytop) / total
    X = lambda t: x0 + t * sx
    Y = lambda m: y0 - m * sy
    body.append('<defs><pattern id="mix" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                f'<rect width="7" height="14" fill="{A}" fill-opacity="0.24"/><rect x="7" width="7" height="14" fill="{B}" fill-opacity="0.24"/>'
                '</pattern></defs>')
    # ribbons: each dose's grams, carried from its step to the chain
    m = 0.0
    steps = []
    for h, d in SCHEDULE:
        g = sum(d.values())
        fill = 'url(#mix)' if len(d) > 1 else PCOL[next(iter(d))]
        op = '' if len(d) > 1 else ' fill-opacity="0.2"'
        body.append(f'<rect x="{X(h):.1f}" y="{Y(m + g):.1f}" width="{xc - 20 - X(h):.1f}" height="{g * sy:.1f}" fill="{fill}"{op} '
                    'stroke="#ffffff" stroke-width="2"/>')
        steps.append((h, m, m + g, d))
        m += g
    # axes
    body.append(f'<path d="M{x0:.1f},{ytop - 6:.1f} V{y0:.1f} H{x6 + 6:.1f}" fill="none" stroke="{RULE}" stroke-width="2.5"/>')
    for t in range(hours + 1):
        body.append(f'<path d="M{X(t):.1f},{y0:.1f} v10" stroke="{RULE}" stroke-width="2.5"/>')
        body.append(f'<text x="{X(t):.1f}" y="{y0 + 42:.1f}" class="lab g t28" text-anchor="middle">{t}{" h" if t == hours else ""}</text>')
    for g in (0, 5, 10, 15):
        body.append(f'<path d="M{x0 - 10:.1f},{Y(g):.1f} h10" stroke="{RULE}" stroke-width="2.5"/>')
        body.append(f'<text x="{x0 - 18:.1f}" y="{Y(g) + 10:.1f}" class="lab g t28" text-anchor="end">{g}</text>')
    body.append(f'<text x="{PAD:.1f}" y="{ytop - 26:.1f}" class="lab g t28">grams added</text>')
    # the staircase: flat while the dose polymerizes ("wait an hour"), up at each dose
    for i, (h, m0, m1, d) in enumerate(steps):
        t_next = steps[i + 1][0] if i + 1 < len(steps) else hours
        body.append(f'<path d="M{X(h):.1f},{Y(m1):.1f} H{X(t_next):.1f}" stroke="{INK2}" stroke-width="3.5" stroke-linecap="round"/>')
    for h, m0, m1, d in steps:
        cols = [PCOL[k] for k in d]
        body.append(f'<path d="M{X(h):.1f},{Y(m0):.1f} V{Y(m1):.1f}" stroke="{cols[0]}" stroke-width="8" stroke-linecap="round"/>')
        if len(cols) > 1:
            body.append(f'<path d="M{X(h):.1f},{Y(m0) - 4:.1f} V{Y(m1) + 4:.1f}" stroke="{cols[1]}" stroke-width="8" stroke-dasharray="10 10"/>')
    body.append(f'<text x="{X(0.5):.1f}" y="{Y(3) - 50:.1f}" class="lab g t28" text-anchor="middle">wait</text>')
    body.append(f'<text x="{X(0.5):.1f}" y="{Y(3) - 16:.1f}" class="lab g t28" text-anchor="middle">an hour</text>')
    # the chain: one bead per gram, zig-zag like a skeletal formula, first dose at the bottom
    beads = []
    for h, m0, m1, d in steps:
        if len(d) > 1:
            beads += list(MIXED_ORDER)
        else:
            beads += [next(iter(d))] * int(round(m1 - m0))
    pts = [(xc + (8 if k % 2 else -8), Y(k + 0.5)) for k in range(len(beads))]
    body.append('<path d="M' + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" fill="none" stroke="#4d4d4d" stroke-width="3.5"/>')
    for (bx, by), k in zip(pts, beads):
        body.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="12" fill="{PCOL[k]}" stroke="#ffffff" stroke-width="2"/>')
    body.append(f'<text x="{xc + 10:.1f}" y="{ytop - 26:.1f}" class="labb" text-anchor="end">the chain</text>')
    # labels, in the ribbons beside the blocks they name (Philip's words)
    halo = 'style="paint-order:stroke" stroke="#ffffff" stroke-width="5" stroke-linejoin="round"'
    def lab(m_mid, text, n_lines=1, extra=""):
        y = Y(m_mid) + 11 - (n_lines - 1) * 19
        return rich(xc - 40, y, text, cls="lab", anchor="end", extra=extra, line_h=38)
    body.append(lab(1.5, "**one dose,** one block"))
    body.append(lab(9.0, "**A and B at once:**\na mixed block", 2, halo))
    body.append(lab(13.5, "**a bigger dose:**\na longer block", 2))
    qx, qy = x0 + 34, ytop + 30
    body.append(f'<rect x="{qx:.1f}" y="{qy - 36:.1f}" width="8" height="156" rx="2" fill="#89197e"/>')
    body.append(rich(qx + 26, qy, "“dose once, then wait an hour,\nthen dose the other”", cls="lab t36",
                     extra='font-style="italic"', line_h=44))
    body.append(rich(qx + 26, qy + 86, "Philip Lampkin, polymer chemist,\nUniversity of Utah (issue #117)", cls="lab g t28", line_h=34))
    return page("In a living polymerization, the order of the doses becomes the order along the chain",
                CARD_W_IN, CARD_H_IN, "\n".join(body))


# ---------------------------------------------------------------- P0: by hand vs. the doser, a pictograph
P0_W_IN, P0_H_IN = 17.76, 15.59                 # the key-figure slot of the plum column, poster-landscape.html at 3fdd17d
PLUM, PLUM_DAY, PLUM_NIGHT, LAV, WARM = "#31092d", "#4e2047", "#1d0519", "#c9b8c7", "#fbe2a3"
DATA["p0"] = {"start": "8 AM", "dose_every_h": 1, "by_hand_doses": 10, "doser_doses": 24, "doser_doses_at_night": 14,
              "lab_hours": "8 AM to 6 PM (last dose by hand at 5 PM)",
              "note": "the same scenario as animations/dosing_schedule.html: one dose an hour, A then B; an illustration, not data"}


def p0_pictograph(w_in: float = P0_W_IN, h_in: float = P0_H_IN) -> str:
    import cartoon as ct
    W0, H0 = w_in * PT_PER_IN, h_in * PT_PER_IN
    xa, xb = 84.0, W0 - 84.0
    sx = (xb - xa) / 24
    X = lambda h: xa + h * sx
    LAB_END = 10                                  # 6 PM: the chemist goes home
    dose_cols = (A_D, B_D)
    body = []
    # the clock, shared by both rows
    body.append(ct.sun(X(LAB_END / 2), 50, 18))
    body.append(ct.moon(X((LAB_END + 24) / 2), 50, 22, WARM, PLUM))
    for h, lab in ((0, "8 AM"), (4, "12 PM"), (8, "4 PM"), (12, "8 PM"), (16, "12 AM"), (20, "4 AM"), (24, "8 AM")):
        body.append(f'<text x="{X(h):.1f}" y="118" class="lab w2" text-anchor="middle">{lab}</text>')

    def strip(ys: float, hs: float, cid: str) -> str:
        x0, x1 = X(0) - 34, X(24) + 34
        bench_y = ys + hs - 80
        return (f'<clipPath id="{cid}"><rect x="{x0:.1f}" y="{ys:.1f}" width="{x1 - x0:.1f}" height="{hs:.1f}" rx="24"/></clipPath>'
                f'<g clip-path="url(#{cid})">'
                f'<rect x="{x0:.1f}" y="{ys:.1f}" width="{X(LAB_END) - x0:.1f}" height="{hs:.1f}" fill="{PLUM_DAY}"/>'
                f'<rect x="{X(LAB_END):.1f}" y="{ys:.1f}" width="{x1 - X(LAB_END):.1f}" height="{hs:.1f}" fill="{PLUM_NIGHT}"/>'
                f'{ct.bench(x0, x1, bench_y)}'
                f'</g>')

    def row_label(y: float, name: str, tally: str, tally_fill: str = "#ffffff") -> str:
        return (f'<text x="{X(0) - 34:.1f}" y="{y:.1f}" class="t54 w" font-weight="900">{esc(name)}</text>'
                f'<text x="{X(24) + 34:.1f}" y="{y:.1f}" class="t54" font-weight="900" text-anchor="end" style="fill:{tally_fill}">{esc(tally)}</text>')

    def home_asleep(cx: float, floor: float) -> str:
        return (ct.house(cx, floor, 176, 128) + ct.sleeper_in_bed(cx + 2, floor - 8, 0.6)
                + f'<text x="{cx - 22:.1f}" y="{floor - 92:.1f}" class="lab w2 t28">z</text>'
                + f'<text x="{cx - 4:.1f}" y="{floor - 112:.1f}" class="lab w2">z</text>'
                + f'<text x="{cx + 16:.1f}" y="{floor - 134:.1f}" class="lab w2">z</text>')

    hs = 270.0
    # ---- row 1: by hand
    ys1 = 206.0
    body.append(row_label(ys1 - 22, "By hand", "10 doses"))
    body.append(strip(ys1, hs, "s1"))
    bench1 = ys1 + hs - 80
    body.append(ct.chemist_at_bench(X(2.2), bench1, 1.0, reach=118, spatula_powder=A_D))
    body.append(ct.balance(X(2.2) + 178, bench1))
    body.append(ct.flask(X(7.6), bench1, 1.0, liquid="#8f7a8c", bands=(A_D, B_D, A_D)))
    body.append(rich(X(13.6), ys1 + 102, "gone home:\nno doses until 8 AM", cls="lab w2", anchor="middle", line_h=40))
    body.append(home_asleep(X(20.4), bench1))
    rail1 = ys1 + hs - 36
    for h in range(LAB_END):
        body.append(ct.glove(X(h), rail1, 0.95, dose_cols[h % 2]))
    body.append(f'<path d="M{X(LAB_END) - 8:.1f},{rail1:.1f} H{X(24) + 10:.1f}" stroke="#6d4a69" stroke-width="4" stroke-dasharray="4 12" stroke-linecap="round"/>')

    # ---- row 2: with the doser
    ys2 = ys1 + hs + 100
    body.append(row_label(ys2 - 22, "With the doser", "24 doses", WARM))
    body.append(strip(ys2, hs, "s2"))
    bench2 = ys2 + hs - 80
    body.append(ct.chemist_loading(X(1.2), bench2, 1.0, jar=B_D))
    body.append(icon_tristar(X(4.6) - 104, bench2 - 153, 1.3, colors=(A_D, B_D, C_D), ink="#e8dfe7", glass="#6d4a69"))
    body.append(rich(X(7.9), ys2 + 92, "load it,\ngo home", cls="lab w2", anchor="middle", line_h=40))
    # the night shift: the doser keeps going, lit by its own lamp
    body.append(f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{WARM}" stop-opacity="0.32"/>'
                f'<stop offset="1" stop-color="{WARM}" stop-opacity="0"/></radialGradient></defs>')
    body.append(f'<ellipse cx="{X(13.6):.1f}" cy="{bench2 - 70:.1f}" rx="150" ry="110" fill="url(#glow)"/>')
    body.append(icon_tristar(X(13.6) - 104, bench2 - 153, 1.3, colors=(A_D, B_D, C_D), ink="#e8dfe7", glass="#6d4a69"))
    for k, (dx, dy) in enumerate(((0, 0), (-5, 12), (4, 22))):      # a dose falling into the beaker
        body.append(f'<circle cx="{X(13.6) + dx:.1f}" cy="{bench2 - 70 + dy:.1f}" r="3.6" fill="{B_D}"/>')
    body.append(f'<text x="{X(13.6):.1f}" y="{ys2 + 38:.1f}" class="labb" text-anchor="middle" style="fill:{WARM}">the night shift</text>')
    body.append(home_asleep(X(20.4), bench2))
    rail2 = ys2 + hs - 36
    body.append(f'<path d="M{X(0):.1f},{rail2:.1f} H{X(23):.1f}" stroke="#6d4a69" stroke-width="4"/>')
    for h in range(24):
        body.append(f'<circle cx="{X(h):.1f}" cy="{rail2:.1f}" r="12" fill="{dose_cols[h % 2]}"/>')

    # ---- the sentence, and the fine print
    yt = ys2 + hs + 76
    body.append(f'<text x="{X(0) - 34:.1f}" y="{yt:.1f}" class="h w">By hand, the doses stop when the chemist goes home.</text>')
    body.append(f'<text x="{X(0) - 34:.1f}" y="{yt + 58:.1f}" class="h" style="fill:{WARM};font-weight:900">The doser works the night shift.</text>')
    body.append(rich(X(0) - 34, yt + 108,
                     "An illustration, not data: one dose an hour, A then B, as in Philip Lampkin's “dose once, then wait an hour,\n"
                     "then dose the other” (issue #117). Glove: a dose weighed out by hand. Dot: a dose by the doser.\n"
                     "The doser is designed to run a program like this; the prototype is being built.",
                     cls="src w2", line_h=30))
    return page("By hand, the doses stop when the chemist goes home. The doser works the night shift.", w_in, h_in,
                "\n".join(body), bg=PLUM)


PANELS = {
    "p0_pictograph.html": p0_pictograph,
    "p1_bottleneck.html": p1_bottleneck,
    "p2_chemistry.html": p2_chemistry,
    "p3_design.html": p3_design,
    "p4_how_we_built_it.html": p4_how_we_built_it,
}


def main() -> None:
    for name, fn in PANELS.items():
        (HERE / name).write_text(fn())
        print("wrote", name)
    (HERE / "panels_data.json").write_text(json.dumps(DATA, indent=1) + "\n")


if __name__ == "__main__":
    main()
