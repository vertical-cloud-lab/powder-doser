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

from svgkit import PT_PER_IN, esc, page, rich, runs, text_width, wrap, zigzag_right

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
        {"key": "ours", "name": "Our three-powder design (estimate)", "usd": 2_360, "parts": 860, "balance": 1_500,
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


def icon_tristar(x, y, s=1.0, colors=(A, B, C), ink="#3d3d3d", glass=GLASS, hoppers=False):
    """The tri-star doser, flat: three auger tubes (one per powder) over a beaker on a balance. hoppers=True puts an
    open funnel on each tube's upper end, with its powder in it (poster C's pictograph, where the chemist fills one)."""
    a, b, c = colors
    hop = ""
    if hoppers:
        for (ex, ey), col in (((30, 18), a), ((80, 8), b), ((130, 18), c)):
            hop += (f'<path d="M{ex - 12},{ey - 14} L{ex + 12},{ey - 14} L{ex + 5},{ey + 1} L{ex - 5},{ey + 1} Z" fill="{ink}"/>'
                    f'<path d="M{ex - 8.5},{ey - 9} L{ex + 8.5},{ey - 9} L{ex + 4},{ey - 1} L{ex - 4},{ey - 1} Z" fill="{col}"/>')
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" aria-label="three-auger doser">'
            f'<rect x="40" y="104" width="80" height="14" rx="4" fill="{GREY_FILL}"/>'
            f'<path d="M64,74 L96,74 L93,104 L67,104 Z" fill="{glass}" stroke="{ink}" stroke-width="2.5"/>'
            f'<path d="M22,118 L44,54 M138,118 L116,54" stroke="{ink}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M40,54 L120,54" stroke="{ink}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M80,52 L80,8" stroke="{b}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M74,52 L30,18" stroke="{a}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M86,52 L130,18" stroke="{c}" stroke-width="13" stroke-linecap="round"/>'
            f'<circle cx="80" cy="56" r="7" fill="{ink}"/>'
            + hop + "</g>")


ICONS = {"chronect": icon_chronect, "mti": icon_mti, "quantos": icon_quantos, "ours": icon_tristar}


# ---------------------------------------------------------------- P1: the bottleneck
def p1_bottleneck() -> str:
    # the heading leads with our estimate against the robots' prices (Edison rubber duck 2)
    body = [kicker(1, "Cost"),
            rich(PAD, PAD + 88, "Powder dispensing is a bottleneck in\nself-driving labs: robots cost an estimated\n"
                 "**$75k–$300k; our design, $2,360** with a balance", cls="h", line_h=56)]
    # the comparison's limit, where the prices are read (Edison rubber duck 3)
    body.append(f'<text x="{PAD:.1f}" y="{PAD + 254:.1f}" class="lab g t28">Bar length = price only; capabilities differ</text>')
    rows = DATA["prices"]
    top, row_h = 314.0, 116.0
    x_bar, max_len = 236.0, 740.0
    usd_max = max(r["usd"] for r in rows)
    for i, r in enumerate(rows):
        y0 = top + i * row_h
        ours = r["key"] == "ours"
        body.append(ICONS[r["key"]](PAD + 2, y0 + 14, 0.9))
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
    note = wrap("Robots: vendor estimates, as on the lab's first poster. Ours: parts priced Dec 1, 2026. Powder as a "
                "bottleneck: Tom et al., Chem. Rev. 2024, doi:10.1021/acs.chemrev.4c00055", 24, W - 2 * PAD)
    body.append(rich(PAD, H - PAD + 4 - 29 * note.count("\n"), note, cls="src", line_h=29))
    return page("As scientists build self-driving labs, powder dispensing is a bottleneck", CARD_W_IN, CARD_H_IN, "\n".join(body))

# ---------------------------------------------------------------- P3: the design
def badge(cx, cy, text, fill, r=25.0, ink="#ffffff", size=32, ring="#ffffff"):
    """A round tag with a letter or number in it, ringed in white so it reads on top of a render."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 4:.1f}" fill="{ring}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"/>'
            f'<text x="{cx:.1f}" y="{cy + size * 0.35:.1f}" text-anchor="middle" font-size="{size}" font-weight="900" '
            f'style="fill:{ink}">{esc(text)}</text>')


def leader(x1, y1, x2, y2, ink=INK2, w=2.5) -> str:
    """A callout line from a label (x1, y1) to a part of the render (x2, y2), haloed in white so it reads on
    top of the render, with a dot on the part. Grey and thin, so it doesn't cut the render in two (Edison rubber
    duck 3)."""
    return (f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="#ffffff" stroke-width="{w + 5:.1f}" stroke-linecap="round" opacity="0.85"/>'
            f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{ink}" stroke-width="{w:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="7.5" fill="{INK}" stroke="#ffffff" stroke-width="3"/>')


def p3_design() -> str:
    meta = json.loads((HERE / "assets" / "tristar_balance_clean.json").read_text())
    iw, ih = meta["size"]
    x0, y0 = 8.0, 266.0
    img_h = H - PAD + 8 - y0                                # down to the bottom margin
    s = img_h / ih
    img_w = iw * s
    P = lambda px, py: (x0 + px * s, y0 + py * s)          # render pixels -> pt
    body = [kicker(4, "Hardware"),
            # "In this design," first: a first-time reader took the present tense for a tested device, because
            # "Design render · not yet built" comes after the heading (Edison rubber duck 9, a cold read)
            rich(PAD, PAD + 88, "In this design, three augers\nshare **one beaker and one balance**,\nso nobody swaps augers by hand",
                 cls="h", line_h=56)]
    body.append('<defs><linearGradient id="fadeR" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>'
                '<linearGradient id="fadeL" x1="1" x2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient></defs>')
    body.append(f'<image href="assets/tristar_balance_clean.jpg" x="{x0:.1f}" y="{y0:.1f}" width="{img_w:.1f}" height="{img_h:.1f}" preserveAspectRatio="xMidYMid meet"/>')
    # soften where the bench is cut off at the render's sides
    body.append(f'<rect x="{x0 + img_w - 70:.1f}" y="{y0:.1f}" width="72" height="{img_h:.1f}" fill="url(#fadeR)"/>')
    body.append(f'<rect x="{x0 - 2:.1f}" y="{y0:.1f}" width="40" height="{img_h:.1f}" fill="url(#fadeL)"/>')
    # A, B, C on the three auger caps (A: back module, B: front left, C: front right, as in the dosing animation);
    # dark letters on white discs ringed in the powder's colour (white on the green was 2.5:1, Edison rubber duck 2)
    caps = {"A": (885, 80), "B": (420, 440), "C": (1689, 333)}
    off = {"A": (46, 2), "B": (-24, -40), "C": (38, -38)}
    for k in "ABC":
        cx, cy = P(*caps[k])
        dx, dy = off[k]
        body.append(letter_badge(cx + dx, cy + dy, k, r=24, size=32, ring_w=8))
    # the right-hand column reads top to bottom the way the powder goes: three augers -> one beaker -> one balance
    xr = x0 + img_w + 34
    body.append(rich(xr, 330, "**Three augers,**\none per powder", cls="lab", line_h=40))
    body.append(rich(xr, 418, "{each tilts, turns and taps}\n{out its own dose}", cls="lab t28", line_h=36))
    bx, by = P(1098, 1000)                                 # the 250 mL beaker's wall, by its graduations (not the column)
    yb = by + 11
    body.append(rich(xr, yb, "into **one beaker**", cls="lab"))
    body.append(leader(xr - 14, yb - 11, bx, by))
    lx, ly = P(1330, 1790)                                 # the balance (A&D HR-250AZ), its top right corner
    yl = ly + 11
    body.append(rich(xr, yl, "on **one balance**\nto weigh each dose", cls="lab", line_h=40))
    body.append(leader(xr - 14, yl - 11, lx, ly))
    # what this is: a design, not a device (Edison rubber duck 2: main copy, not a source note)
    body.append(f'<text x="{W - PAD:.1f}" y="{H - PAD - 26:.1f}" class="labb" text-anchor="end">Design render · not yet built</text>')
    body.append(f'<text x="{W - PAD:.1f}" y="{H - PAD + 6:.1f}" class="src" text-anchor="end">CAD, issue #204, Dec 2026</text>')
    return page("In this design, three augers share one beaker and one balance", CARD_W_IN, CARD_H_IN, "\n".join(body))


# ---------------------------------------------------------------- P4: how we built it
ASKS_UTC = {  # issue #204: @claude asks per UTC day (28 from Ethan, 1 from Philip, on 10 Nov)
    "2026-11-07": 1, "2026-11-10": 2, "2026-11-12": 1, "2026-11-13": 2, "2026-11-17": 2, "2026-11-20": 2,
    "2026-11-21": 2, "2026-11-23": 2, "2026-11-24": 2, "2026-11-30": 1, "2026-12-01": 12,
}
DATA["issue204"] = {"asks": 29, "asks_ethan": 28, "asks_philip": 1, "runs": 27, "runs_errored": 1, "agent_minutes": 753,
                    "checked": "recounted from the GitHub API on 4 Dec 2026: 29 human comments mentioning @claude, 27 "
                               "'Claude finished' replies summing to 753 min, first run 44 min 46 s",
                    "first_ask_utc": "2026-11-07T22:19:47Z", "last_run_utc": "2026-12-01T06:28:17Z",
                    "asks_per_utc_day": ASKS_UTC,
                    "source": "github.com/vertical-cloud-lab/powder-doser/issues/204 (comment times and 'Claude finished ... in' durations)"}


def p4_how_we_built_it() -> str:
    import datetime as dt
    CLAUDE = "#d9653b"
    body = [kicker(3, "Design process  ·  issue #204, Nov 7 – Dec 1, 2026"),
            rich(PAD, PAD + 88, "With an AI agent, a chemist's need became\n**a three-auger design in 24 days,**\none GitHub comment at a time",
                 cls="h", line_h=56)]
    # the hero (Edison rubber duck 2): the first ask, as a GitHub comment, and the agent's first concept 45 min later
    cx0, cy0, cw, ch = PAD, 282.0, 470.0, 322.0
    body.append(f'<rect x="{cx0:.1f}" y="{cy0:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="14" fill="#ffffff" stroke="#e4e2dc" stroke-width="3"/>'
                f'<rect x="{cx0 + 1.5:.1f}" y="{cy0 + 1.5:.1f}" width="{cw - 3:.1f}" height="56" rx="13" fill="#fafaf7"/>'
                f'<path d="M{cx0 + 1.5:.1f},{cy0 + 58:.1f} H{cx0 + cw - 1.5:.1f}" stroke="#ecebe6" stroke-width="2"/>'
                f'<circle cx="{cx0 + 32:.1f}" cy="{cy0 + 29:.1f}" r="19" fill="#aab3c6"/>')
    body.append(runs(cx0 + 62, cy0 + 39, [("ethanw-24", "b g"), ("  student · Nov 7", "g")], size=28))
    ty = cy0 + 106
    lines = [[("@claude", "mention"), (" … ", "g"), ("combine ", ""), ("2-3", "hl")],
             [("of the existing dispensing", "hl")],
             [("setups on a single base", "hl"), (" …", "g")],
             [("without someone having", "hl")],
             [("to switch the augers", "hl")]]
    for i, ln in enumerate(lines):
        body.append(runs(cx0 + 24, ty + i * 46, ln, size=32))
    # 45 minutes later
    ax0, ax1, ay = cx0 + cw + 14, cx0 + cw + 92, cy0 + ch / 2
    body.append(f'<path d="M{ax0:.1f},{ay:.1f} H{ax1 - 16:.1f}" stroke="{CLAUDE}" stroke-width="6" fill="none"/>'
                f'<path d="M{ax1:.1f},{ay:.1f} l-20,-14 v28 z" fill="{CLAUDE}"/>')
    ix0, iy0, ih_ = ax1 + 6, 262.0, 360.0
    iw_ = ih_ * 950 / 970
    ixc = (ix0 + W - PAD) / 2
    body.append(f'<image href="assets/i204_b2_concept_crop.jpg" x="{ixc - iw_ / 2:.1f}" y="{iy0:.1f}" width="{iw_:.1f}" height="{ih_:.1f}" preserveAspectRatio="xMidYMid meet"/>')
    # the two clocks kept apart (Edison rubber duck 3): 45 min to this concept, 24 days to the design
    cap = [("First concept", "b"), (", 45 min after the first comment", "")]
    cw_ = sum(text_width(t_, 28, 700 if st == "b" else 400) for t_, st in cap)
    cx_ = min(ixc - (cw_ + 30) / 2, W - PAD - (cw_ + 30))       # centred under the render, unless that runs off the card
    body.append(f'<circle cx="{cx_ + 10:.1f}" cy="{iy0 + ih_ + 26:.1f}" r="10" fill="{CLAUDE}"/>')
    body.append(runs(cx_ + 30, iy0 + ih_ + 36, cap, size=28))
    # subordinate: every ask as a dot on its day (Philip's in black), at most four to a column
    t0, t1 = dt.date(2026, 11, 7), dt.date(2026, 12, 1)
    lx0, lx1, ly = PAD + 10, W - PAD - 26, 801.0
    span = (t1 - t0).days
    X = lambda d: lx0 + (lx1 - lx0) * (d - t0).days / span
    body.append(rich(PAD, ly - 98, "**29 comments to @claude** over 24 days", cls="lab"))
    body.append(f'<path d="M{lx0:.1f},{ly:.1f} H{lx1:.1f}" stroke="{RULE}" stroke-width="4" stroke-linecap="round"/>')
    for day, n in ASKS_UTC.items():
        d = dt.date.fromisoformat(day)
        cols = (n + 3) // 4
        for k in range(n):
            col_i, row_i = divmod(k, 4)
            xx = X(d) + (col_i - (cols - 1) / 2) * 15
            fill = INK if (day == "2026-11-10" and k == 1) else "#8a8a8a"
            body.append(f'<circle cx="{xx:.1f}" cy="{ly - 16 - row_i * 15:.1f}" r="6.5" fill="{fill}"/>')
    xp = X(dt.date(2026, 11, 10))
    body.append(f'<text x="{xp - 30:.1f}" y="{ly - 50:.1f}" class="lab t28">chemist’s comment</text>')
    body.append(f'<text x="{lx0 - 8:.1f}" y="{ly + 33:.1f}" class="lab g t28">Nov 7</text>')
    body.append(f'<text x="{lx1 + 24:.1f}" y="{ly + 33:.1f}" class="lab g t28" text-anchor="end">Dec 1</text>')
    # 27 runs finished (a 28th stopped on an error), 753 min in all: issue 204's "Claude finished ... in" lines
    # a note, not a source, so 28 pt (Edison rubber duck 5); the black dot is named by its own label
    body.append(f'<text x="{PAD:.1f}" y="{H - PAD + 9:.1f}" class="lab g t28">One dot per comment. 27 finished agent runs '
                'took 12 h 33 min in all.</text>')
    return page("With an AI agent, a chemist's need became a three-auger design in 24 days", CARD_W_IN, CARD_H_IN, "\n".join(body))

# ---------------------------------------------------------------- P2: the chemistry
# An illustration of Philip Lampkin's description (#117, 20 Oct 2026): "dose once, then wait an hour, then dose
# the other" makes blocks; dosing A and B at once makes a "mixed" block; 0.25-5 g a dose; bigger doses, longer
# blocks; 5-25 g of polymer in the end. Not measured data.
SCHEDULE = [(0, {"A": 3}), (1, {"B": 3}), (2, {"C": 2}), (3, {"A": 1, "B": 1}), (4, {"A": 2})]
DATA["p2_schedule"] = {"doses": [{"hour": h, "grams": d} for h, d in SCHEDULE],
                       "note": "illustration built from Philip Lampkin's comment in issue #117 (2026-10-20), not measured",
                       "source": "github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-6298772227"}
PCOL = {"A": A, "B": B, "C": C}
MIXED_ORDER = "ABBA"          # the four beads of the mixed block
BLOCK_NAME = {"A": "A block", "B": "B block", "C": "C block"}
MIXED_NAME = "mixed A+B"      # Philip's "mixed" block, with what is in it (Edison rubber duck 3)


def letter_badge(cx, cy, k, r=19.0, size=28, ring_w=6.0, col=None):
    """A powder's letter on a white disc ringed in its colour: the letter stays dark, so it reads on any colour
    (white on the green fill was 2.5:1; Edison rubber duck 2)."""
    col = col or PCOL.get(k, k)
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#ffffff" stroke="{col}" stroke-width="{ring_w}"/>'
            f'<text x="{cx:.1f}" y="{cy + size * 0.35:.1f}" text-anchor="middle" font-size="{size}" font-weight="900" '
            f'style="fill:{INK}">{esc(k)}</text>')


def kicker(n: int, text: str, y: float = PAD + 22) -> str:
    """The card's number and topic, so the grid's reading order is visible (Edison rubber duck 2)."""
    return runs(PAD, y, [(f"0{n}", "b g"), (f"  ·  {text}", "g")], size=28)


def p2_chemistry() -> str:
    body = [kicker(2, "Chemistry"),
            rich(PAD, PAD + 88, "In a living polymerization,\n**the order of the doses can become**\n**the order along the chain**",
                 cls="h", line_h=56)]
    # Philip's words
    qy = 312.0
    body.append(f'<rect x="{PAD:.1f}" y="{qy - 32:.1f}" width="8" height="78" rx="2" fill="#89197e"/>')
    body.append(f'<text x="{PAD + 26:.1f}" y="{qy:.1f}" class="lab t36" font-style="italic">'
                '“dose once, then wait an hour, then dose the other”</text>')
    body.append(f'<text x="{PAD + 26:.1f}" y="{qy + 38:.1f}" class="lab g t28">'
                'Philip Lampkin, polymer chemist, University of Utah (issue #117)</text>')
    # the doses: one lollipop per powder, height = grams, at the hour it goes in
    ya, gpt = 566.0, 40.0                                   # axis y, pt per gram
    x0, x5 = PAD + 46, W - PAD - 46
    sx = (x5 - x0) / 5
    X = lambda t: x0 + t * sx
    body.append(f'<path d="M{x0 - 20:.1f},{ya:.1f} H{x5 + 10:.1f}" stroke="{RULE}" stroke-width="3"/>')
    for t in range(6):
        body.append(f'<path d="M{X(t):.1f},{ya:.1f} v10" stroke="{RULE}" stroke-width="3"/>')
        body.append(f'<text x="{X(t):.1f}" y="{ya + 42:.1f}" class="lab g t28" text-anchor="middle">{t} h</text>')
    feet = []
    for h, d in SCHEDULE:
        ks = list(d)
        offs = [0.0] if len(ks) == 1 else [-22.0, 22.0]
        for k, dx in zip(ks, offs):
            g = d[k]
            xx = X(h) + dx
            body.append(f'<rect x="{xx - 7:.1f}" y="{ya - g * gpt:.1f}" width="14" height="{g * gpt:.1f}" fill="{PCOL[k]}"/>')
            body.append(letter_badge(xx, ya - g * gpt - 22, k))
        gtxt = f"{d[ks[0]]} g" if len(ks) == 1 else f"{d[ks[0]]} g each"
        top = ya - max(d.values()) * gpt - 22
        body.append(f'<text x="{X(h) + max(offs) + 30:.1f}" y="{top + 10:.1f}" class="lab g t28">{gtxt}</text>')
        feet.append(X(h))
    body.append(f'<text x="{(X(0) + X(1)) / 2:.1f}" y="{ya - 16:.1f}" class="lab g t28" text-anchor="middle">wait an hour</text>')
    # the chain: two beads a gram, left to right in the order the doses went in
    beads, blocks = [], []
    for h, d in SCHEDULE:
        n0 = len(beads)
        beads += list(MIXED_ORDER) if len(d) > 1 else [next(iter(d))] * int(round(2 * sum(d.values())))
        blocks.append((n0, len(beads), MIXED_NAME if len(d) > 1 else BLOCK_NAME[next(iter(d))]))
    yc = 706.0
    pitch = (x5 - x0) / (len(beads) - 1)
    pts = [(x0 + i * pitch, yc + (7 if i % 2 else -7)) for i in range(len(beads))]
    # guides: each dose to its block, solid and in the dose's colour (two for the mixed dose), so the eye can follow
    # them across the gap (the dotted grey ones were easy to lose: Edison rubber duck 3)
    import math
    for (h, d), xf, (b0, b1, _) in zip(SCHEDULE, feet, blocks):
        xm = x0 + (b0 + b1 - 1) / 2 * pitch
        ks = list(d)
        for k, off0, off1 in zip(ks, [0.0] if len(ks) == 1 else [-22.0, 22.0], [0.0] if len(ks) == 1 else [-7.0, 7.0]):
            xa_, ya_, xb_, yb_ = xf + off0, ya + 56, xm + off1, yc - 36       # from its own lollipop to the block
            ang = math.atan2(yb_ - ya_, xb_ - xa_)
            ux, uy = math.cos(ang), math.sin(ang)
            tipx, tipy = xb_ + ux * 8, yb_ + uy * 8
            body.append(f'<path d="M{xa_:.1f},{ya_:.1f} L{xb_:.1f},{yb_:.1f}" stroke="{PCOL[k]}" stroke-width="3.5" '
                        'stroke-linecap="round"/>')
            body.append(f'<path d="M{tipx:.1f},{tipy:.1f} L{tipx - ux * 16 - uy * 7:.1f},{tipy - uy * 16 + ux * 7:.1f} '
                        f'L{tipx - ux * 16 + uy * 7:.1f},{tipy - uy * 16 - ux * 7:.1f} Z" fill="{PCOL[k]}"/>')
    body.append('<path d="M' + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + '" fill="none" stroke="#4d4d4d" stroke-width="4"/>')
    for (bx, by), k in zip(pts, beads):
        body.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="15" fill="{PCOL[k]}" stroke="#ffffff" stroke-width="2.5"/>')
    for b0, b1, name in blocks:
        xm = x0 + (b0 + b1 - 1) / 2 * pitch
        body.append(f'<text x="{xm:.1f}" y="{yc + 58:.1f}" class="lab" text-anchor="middle">{esc(name)}</text>')
    # the illustration's assumption, next to the chain rather than in the fine print (Edison rubber duck 3)
    body.append(f'<text x="{PAD:.1f}" y="{yc + 106:.1f}" class="lab g t28">Example, not data: assumes each dose is used up '
                'before the next; not to scale</text>')
    # Foster et al. 2023: when a one-equivalent dose enters a living ROMP fixes where it sits on the chain
    body.append(rich(PAD, H - PAD + 4, "Sources: Blosch et al., Macromolecules 2022; Foster et al., Macromolecules 2023",
                     cls="src"))
    return page("In a living polymerization, the order of the doses can become the order along the chain",
                CARD_W_IN, CARD_H_IN, "\n".join(body))


# ---------------------------------------------------------------- P0: by hand vs. the doser, a pictograph
P0_W_IN, P0_H_IN = 17.76, 15.59                 # the key-figure slot of the plum column, poster-landscape.html at 3fdd17d
PLUM, PLUM_DAY, PLUM_NIGHT, LAV, WARM = "#31092d", "#4e2047", "#1d0519", "#c9b8c7", "#fbe2a3"
DATA["p0"] = {"start": "8 AM", "dose_every_h": 1, "by_hand_doses": 10, "doser_doses": 24, "doser_doses_at_night": 14,
              "drawn_not_counted": "the dots show these counts; the labels say 'stops after work' / 'would continue overnight' instead",
              "lab_hours": "8 AM to 6 PM (last dose by hand at 5 PM)",
              "note": "the same scenario as animations/dosing_schedule.html: one dose an hour, A then B; an illustration, not data"}


P0_C_HEAD = [("For example, a dose of ", 400, "#ffffff"), ("A", 0, A_D), (" or ", 400, "#ffffff"), ("B", 0, B_D),
             (" every hour", 400, "#ffffff")]


def p0_pictograph(w_in: float = P0_W_IN, h_in: float | None = P0_H_IN, punchline: bool = True, head=None,
                  source_line: bool = True, roomy: bool = False, doser_tally: str = "would continue overnight",
                  bright: bool = False, scenes: str = "ab") -> str:
    """punchline=False is for a billboard that already says "We designed ... to take the night shift" (Edison rubber
    duck 2's suggestion): the sentence is not repeated, and the strips take the room.

    roomy=True is poster C's (landscape-c/): its header (head), no source line, and more room between the header, the
    clock, the row labels and the strips ("Vertical spacing a bit cramped", PR 227, 5 Dec 2026). Each label sits
    close to what it names and further from the next group; the page is as tall as the drawing needs (h_in=None).

    doser_tally is the words at the right of the doser's row. Poster C says "can continue overnight" (Ethan, PR 227,
    9 Dec 2026: "say 'can continue overnight' rather than 'would continue overnight'"); A and B keep "would".

    bright=True sets the words that were lavender grey (#c9b8c7: the times, "gone home", "loads the powders", the z's)
    in white, for poster C (Ethan, PR 227, 10 Dec 2026: "make any text on the graphic that is gray and not high
    contrast a higher contrast color like yellow or white"; it prints small). Yellow stays for the doser's words.

    scenes="c" is poster C's redrawn day scenes (Ethan, PR 227, 10 Dec 2026: "Keep the original graphic for the left
    panel but do some work on the two images of the chemist working (dosing by hand and loading the augers)"). By hand:
    the chemist tips a spatula of A into the flask, grains falling into its mouth, with jars of A and B on the bench and
    a wall clock with a looping arrow (again every hour). With the doser: the chemist pours a jar of A into the hopper
    on A's auger, the stream of grains landing in it, with the jars of B and C waiting on the bench; the doser has a
    hopper on each auger here and at night. The figures are cartoon.chemist_dosing and cartoon.chemist_pouring.
    Everything else (strips, dots, words, night side) is as before."""
    import cartoon as ct
    soft = "w" if bright else "w2"                # the secondary words: white on poster C, lavender grey on A and B
    W0 = w_in * PT_PER_IN
    xa, xb = 84.0, W0 - 84.0
    sx = (xb - xa) / 24
    X = lambda h: xa + h * sx
    LAB_END = 10                                  # 6 PM: the chemist goes home
    dose_cols = (A_D, B_D)
    # vertical layout, pt: clock (sun, moon), time labels, first strip's top, row label above its strip, strip
    # height, gap between the strips, "the night shift" below the second strip's top, margin under the last strip
    if roomy:
        clock_y, axis_y, ys1, lab_dy, hs, row_gap, night_dy, foot = 131.0, 206, 316.0, 31, 310.0, 130, 50, 44.0
        badge = dict(r=22.0, size=32)             # 32 pt letters: still 29 pt where the portrait sets this at 91 %
    else:
        clock_y, axis_y, ys1, lab_dy, row_gap, night_dy, foot = 104, 170, 256.0, 22, 100, 38, None
        hs = 270.0 if punchline else 300.0
        badge = {}
    body = []
    # what this is: an example, not a measurement (Edison rubber duck 2: say so where the counts are read)
    hx, hy = X(0) - 34, 56.0
    head = head or [("Example schedule, not test data:", 700, "#ffffff"), (" a dose of ", 400, LAV), ("A", 0, A_D),
                    (" or ", 400, LAV), ("B", 0, B_D), (" every hour", 400, LAV)]
    for txt, wt, col in head:
        if wt == 0:                                   # a powder's letter badge
            r = badge.get("r", 19.0)
            body.append(letter_badge(hx + r + 2, hy - 11, txt, col=col, **badge))
            hx += 2 * r + 4
            continue
        body.append(f'<text x="{hx:.1f}" y="{hy:.1f}" font-size="32" font-weight="{wt}" style="fill:{col};white-space:pre">{esc(txt)}</text>')
        hx += text_width(txt, 32, wt)
    # the clock, shared by both rows
    body.append(ct.sun(X(LAB_END / 2), clock_y, 18))
    body.append(ct.moon(X((LAB_END + 24) / 2), clock_y, 22, WARM, PLUM))
    for h, lab in ((0, "8 AM"), (4, "12 PM"), (8, "4 PM"), (12, "8 PM"), (16, "12 AM"), (20, "4 AM"), (24, "8 AM")):
        body.append(f'<text x="{X(h):.1f}" y="{axis_y}" class="lab {soft}" text-anchor="middle">{lab}</text>')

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
                + f'<text x="{cx - 22:.1f}" y="{floor - 92:.1f}" class="lab {soft} t28">z</text>'
                + f'<text x="{cx - 4:.1f}" y="{floor - 112:.1f}" class="lab {soft}">z</text>'
                + f'<text x="{cx + 16:.1f}" y="{floor - 134:.1f}" class="lab {soft}">z</text>')

    # ---- row 1: by hand
    body.append(row_label(ys1 - lab_dy, "By hand", "stops after work"))
    body.append(strip(ys1, hs, "s1"))
    bench1 = ys1 + hs - 80
    cs = 1.05                                     # scenes="c": the chemists' scale
    if scenes == "c":
        cx1 = 150.0                               # the flask's mouth under the spatula's tip (cartoon.chemist_dosing)
        body.append(ct.flask(cx1 + 172 * cs, bench1, 1.0, liquid="#8f7a8c", bands=(A_D, B_D, A_D)))
        body.append(ct.chemist_dosing(cx1, bench1, cs, powder=A_D))
        body.append(ct.jar(422, bench1, 1.0, powder=A_D))
        body.append(ct.jar(458, bench1, 1.0, powder=B_D))
        body.append(ct.wall_clock(497, ys1 + 78, 29))
    else:
        body.append(ct.chemist_at_bench(X(2.2), bench1, 1.0, reach=118, spatula_powder=A_D))
        body.append(ct.balance(X(2.2) + 178, bench1))
        body.append(ct.flask(X(7.6), bench1, 1.0, liquid="#8f7a8c", bands=(A_D, B_D, A_D)))
    # (roomy: the words keep their place beside the drawings, which stand on the bench)
    body.append(rich(X(13.6), (bench1 - 118) if roomy else (ys1 + 102), "gone home:\nno doses until 8 AM", cls=f"lab {soft}",
                     anchor="middle", line_h=40))
    body.append(home_asleep(X(20.4), bench1))
    rail1 = ys1 + hs - 36
    body.append(f'<path d="M{X(0):.1f},{rail1:.1f} H{X(LAB_END - 1):.1f}" stroke="#6d4a69" stroke-width="4"/>')
    body.append(f'<path d="M{X(LAB_END) - 8:.1f},{rail1:.1f} H{X(24) + 10:.1f}" stroke="#6d4a69" stroke-width="4" stroke-dasharray="4 12" stroke-linecap="round"/>')
    for h in range(LAB_END):
        body.append(f'<circle cx="{X(h):.1f}" cy="{rail1:.1f}" r="12" fill="{dose_cols[h % 2]}"/>')

    # ---- row 2: with the doser
    ys2 = ys1 + hs + row_gap
    body.append(row_label(ys2 - lab_dy, "With the doser", doser_tally, WARM))
    body.append(strip(ys2, hs, "s2"))
    bench2 = ys2 + hs - 80
    if scenes == "c":
        S, cx2 = 1.25, 112.0                      # the doser's scale; the chemist, so the stream lands in A's hopper
        ix2 = cx2 + 118 * cs - 30 * S
        body.append(icon_tristar(ix2, bench2 - 118 * S, S, colors=(A_D, B_D, C_D), ink="#e8dfe7", glass="#6d4a69",
                                 hoppers=True))
        body.append(ct.chemist_pouring(cx2, bench2, cs, jar=A_D))
        body.append(ct.jar(434, bench2, 1.0, powder=B_D))
        body.append(ct.jar(472, bench2, 1.0, powder=C_D))
        body.append(rich(X(8.1), bench2 - 128, "loads the\npowders", cls=f"lab {soft}", anchor="middle", line_h=40))
        night_icon = (X(13.6) - 80 * S, bench2 - 118 * S, S)
    else:
        body.append(ct.chemist_loading(X(1.2), bench2, 1.0, jar=B_D))
        body.append(icon_tristar(X(4.6) - 104, bench2 - 153, 1.3, colors=(A_D, B_D, C_D), ink="#e8dfe7", glass="#6d4a69"))
        body.append(rich(X(7.9), (bench2 - 128) if roomy else (ys2 + 92), "loads the\npowders", cls=f"lab {soft}", anchor="middle",
                         line_h=40))
        night_icon = (X(13.6) - 104, bench2 - 153, 1.3)
    # the night shift: the doser keeps going on its own
    body.append(icon_tristar(*night_icon, colors=(A_D, B_D, C_D), ink="#e8dfe7", glass="#6d4a69", hoppers=scenes == "c"))
    for k, (dx, dy) in enumerate(((0, 0), (-5, 12), (4, 22))):      # a dose falling into the beaker
        body.append(f'<circle cx="{X(13.6) + dx:.1f}" cy="{bench2 - 70 + dy:.1f}" r="3.6" fill="{B_D}"/>')
    body.append(f'<text x="{X(13.6):.1f}" y="{ys2 + night_dy:.1f}" class="labb" text-anchor="middle" style="fill:{WARM}">the night shift</text>')
    body.append(home_asleep(X(20.4), bench2))
    rail2 = ys2 + hs - 36
    body.append(f'<path d="M{X(0):.1f},{rail2:.1f} H{X(23):.1f}" stroke="#6d4a69" stroke-width="4"/>')
    for h in range(24):
        body.append(f'<circle cx="{X(h):.1f}" cy="{rail2:.1f}" r="12" fill="{dose_cols[h % 2]}"/>')

    # ---- the sentence, and the fine print
    if punchline:
        yt = ys2 + hs + 72
        body.append(f'<text x="{X(0) - 34:.1f}" y="{yt:.1f}" class="h" style="fill:{WARM};font-weight:900">'
                    'We designed the doser to work the night shift.</text>')
        yf = yt + 52
    else:
        yf = ys2 + hs + 64
    if source_line:
        body.append(rich(X(0) - 34, yf, wrap(
            # a source line only: the design's status is at billboard size right next to P0 (Edison rubber duck 5)
            "The example uses the one-hour wait Philip Lampkin described: “dose once, then wait an hour, then dose the "
            "other” (issue #117).",
            24, X(24) - X(0) + 68), cls="src w2", line_h=30))
    if h_in is None:                              # as tall as the drawing: the last strip and a margin under it
        h_in = round((ys2 + hs + foot) / PT_PER_IN, 3)
    title = ("By hand, the doses stop when the chemist goes home. We designed the doser to work the night shift." if punchline
             else "By hand, the doses stop when the chemist goes home; the doser is designed to keep dosing through the night")
    return page(title, w_in, h_in, "\n".join(body), bg=PLUM)


PANELS = {
    "p0_pictograph.html": p0_pictograph,
    "p0_pictograph_b.html": lambda: p0_pictograph(punchline=False),      # for the alternative billboard (make_poster.py)
    # poster C (landscape-c/make_poster.py): B's strips with its own header, no source line, more room between rows
    "p0_pictograph_c.html": lambda: p0_pictograph(h_in=None, punchline=False, head=P0_C_HEAD, source_line=False, roomy=True,
                                                  doser_tally="can continue overnight", bright=True, scenes="c"),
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
