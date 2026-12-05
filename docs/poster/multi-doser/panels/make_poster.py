"""Put the five static panels into the landscape poster, and lay out the 2x2 grid on its own.

    python make_panels.py && python build_panels.py        # panels -> out/*.svg, *.png, *.pdf
    python make_poster.py                                    # -> ../poster-landscape-panels.html, grid_2x2.html
    cd .. && python build.py poster-landscape-panels.html    # the template's checks, PDF and PNG
    python html_to_pptx.py poster-landscape-panels.html      # PowerPoint copy (uses each SVG's PNG twin)

The poster is made from ../poster-landscape.html (the earlier session's draft), so its title, authors,
billboard sentence and footer stay in step with it. Only the key figure and the four cards are swapped
for the panels, and the GitHub Pages address is printed under its QR code.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTER_DIR = HERE.parent
PAGES = "vertical-cloud-lab.github.io/powder-doser"
# printed under the QR code; breaks only after the slash, never at a hyphen
URL_HTML = ('<span class="url"><span class="nowrap">vertical-cloud-lab.github.io/</span><wbr>'
            '<span class="nowrap">powder-doser</span></span>')

# the animations' caption, with one agent and the team's credit (Edison rubber duck 4)
WATCH = "why dose on a schedule, and how the team designed the doser with an AI agent"
WATCH_OLD = "why dose on a schedule, and how AI agents designed the doser"
STATUS = '<p class="status">Design only · not yet built or tested</p>'

# grid order follows the story: why (bottleneck), what for (chemistry), how (agents), what (design)
CARDS = [
    ("p1_bottleneck", "01, Cost. Powder dispensing is a bottleneck in self-driving labs: robots cost an estimated $75k to "
                      "$300k; our design, $2,360 with a balance. Price receipts for a CHRONECT XPR workstation ($300,000), an MTI "
                      "robotic dosing line ($100,000), a Mettler Toledo Quantos ($75,000), and our three-powder design (an "
                      "estimate: $860 of parts and a $1,500 balance). Bar length is price only; capabilities differ."),
    ("p2_chemistry", "02, Chemistry. In a living polymerization, the order of the doses can become the order along the chain. "
                     "Philip Lampkin: dose once, then wait an hour, then dose the other. An example run, hour by hour: 3 g "
                     "of A, 3 g of B, 2 g of C, 1 g each of A and B, 2 g of A, each linked to its block of a bead chain: "
                     "A block, B block, C block, mixed A+B, A block. An example, not data: it assumes each dose is used up "
                     "before the next."),
    ("p4_how_we_built_it", "03, Design process. With an AI agent, a chemist's need became a three-auger design in 24 days, "
                           "one GitHub comment at a time. Ethan's first comment on issue #204, to combine 2-3 of the existing dispensing setups on "
                           "a single base without someone having to switch the augers, and the agent's first design "
                           "concept 45 minutes after that first comment. Below, the 29 comments to @claude over 24 days as dots, one of "
                           "them the chemist's."),
    ("p3_design", "04, Hardware. In this design, three augers share one beaker and one balance, so nobody swaps augers by "
                  "hand. The CAD "
                  "render with powders A, B and C on the three augers, and callouts: three augers, one per powder, each "
                  "tilts, turns and taps out its own dose, into one beaker, on one balance to weigh each dose. "
                  "Design render, not yet built."),
]
P0_ALT = ("Example schedule, not test data: a dose of A or B every hour. Two 24-hour strips from 8 AM to 8 AM. By hand, "
          "dosing stops after work: a chemist weighs a dose every hour until 6 PM, then goes home, and nothing is added "
          "until 8 AM. With the doser, dosing would continue overnight: the chemist loads the powders, and the doser "
          "would keep dosing through the night shift while the chemist sleeps. We designed the doser to work the night shift; it is "
          "not yet built or tested.")

# Edison's billboard: a design claim, and its status where the claim is read (README, "The billboard"). Rubber duck 2
# suggested "to take the night shift"; rubber duck 3 the plainer "to run overnight", which needs no idiom.
BILLBOARD_B = ('<h2 class="main-finding">We designed a <strong class="nowrap">three-powder doser</strong> to '
               '<span class="twist"><strong>run overnight</strong></span></h2>\n'
               '    <p class="status">Design only · not yet built or tested</p>')
P0_ALT_B = ("Example schedule, not test data: a dose of A or B every hour. Two 24-hour strips from 8 AM to 8 AM. By hand, "
            "dosing stops after work: a chemist weighs a dose every hour until 6 PM, then goes home, and nothing is added "
            "until 8 AM. With the doser, dosing would continue overnight: the chemist loads the powders, and the doser "
            "would keep dosing through the night shift while the chemist sleeps. The doser is designed for overnight "
            "use; it is not yet built or tested.")

EXTRA_CSS = """
<style>
/* the five static panels (panels/): each is a whole card, or the whole key figure */
/* the design's status under the billboard: near-white, 14.2:1 on plum (was #c9b8c7, 9.2:1), so the limitation is
   caught from the aisle on a board smaller than the poster (Edison rubber duck 6) */
:root { --status: #eee6ed; }
.layout-billboard .billboard .key-figure.panel0 { background: none; padding: 0; border-radius: 0; }
.key-figure.panel0 .media { display: flex; }
.key-figure.panel0 img { width: 100%; height: 100%; object-fit: contain; display: block; }
.card.panel { padding: 0; overflow: hidden; }
.card.panel > img { width: 100%; height: 100%; object-fit: contain; display: block; }
.qr-block .url { display: block; font-weight: 700; color: var(--ink); margin-top: 0.08in; }
.layout-billboard .billboard .status { font-size: calc(60pt * var(--k)); font-weight: 700; color: var(--status); line-height: 1.15;
                                       margin: calc(-0.5in * var(--k)) 0 0; }
</style>
"""


# Each poster's own build commands, in its header comment; main() fills in the file's name.
BUILD_LINES = ("  Print: python build.py {name}\n"
               "  PowerPoint copy: python html_to_pptx.py {name}\n")


def poster(variant: str = "a") -> str:
    """variant "a" keeps the earlier session's billboard; "b" uses BILLBOARD_B and the pictograph without its punchline."""
    src = (POSTER_DIR / "poster-landscape.html").read_text()
    label = "with the five static panels" if variant == "a" else "with the five static panels and the alternative billboard"
    out = src.replace("<title>Multi-doser poster, landscape draft (54 x 36 in)</title>",
                      f"<title>Multi-doser poster, landscape, {label} (54 x 36 in)</title>")
    out = out.replace('<style>@page { size: 54in 36in; margin: 0; }</style>',
                      '<style>@page { size: 54in 36in; margin: 0; }</style>' + EXTRA_CSS)
    out = out.replace("<!--\n  Landscape draft of the multi-doser poster,",
                      "<!--\n  Made by panels/make_poster.py from poster-landscape.html: the key figure and the four cards are the\n"
                      "  static panels in panels/out/ (sources in panels/make_panels.py). Edit those, not this file.\n\n"
                      "  Landscape draft of the multi-doser poster,", 1)
    # the source's build lines name the source and its animations; this file is static and builds under its own name
    old = ("  Digital: open in a browser, and the two animation panels play. Print: python build.py poster-landscape.html\n"
           "  PowerPoint copy: python html_to_pptx.py poster-landscape.html\n")
    assert old in out
    out = out.replace(old, BUILD_LINES)
    h2 = re.search(r'<h2 class="main-finding">.*?</h2>', out, re.S)
    if variant == "b":
        out = out[:h2.start()] + BILLBOARD_B + out[h2.end():]
    else:
        # the team's sentence, unchanged, with the design's status under it at billboard size (Edison rubber duck 4)
        out = out[:h2.end()] + "\n    " + STATUS + out[h2.end():]
    assert WATCH_OLD in out
    out = out.replace(WATCH_OLD, WATCH)
    # the key figure
    p0, alt = ("p0_pictograph", P0_ALT) if variant == "a" else ("p0_pictograph_b", P0_ALT_B)
    fig = re.search(r'<figure class="key-figure".*?</figure>', out, re.S)
    out = out[:fig.start()] + (
        '<figure class="key-figure panel0">\n'
        f'      <div class="media"><img src="panels/out/{p0}.svg" alt="{alt}"></div>\n'
        '    </figure>') + out[fig.end():]
    # the four cards
    grid = re.search(r'(<div class="grid">)(.*?)(\n    </div>\n\n    <footer)', out, re.S)
    cards = "".join(f'\n      <article class="card region panel"><img src="panels/out/{stem}.svg" alt="{alt}"></article>\n'
                    for stem, alt in CARDS)
    out = out[:grid.start(2)] + cards + out[grid.end(2):]
    # the title, broken where the meaning breaks instead of leaving "labs" alone on the second line
    t_old = "Generative prototyping of a three-feed powder doser for self-driving chemistry labs</p>"
    assert t_old in out
    out = out.replace(t_old, "Generative prototyping of a three-feed powder doser<br>for self-driving chemistry labs</p>")
    # the project page, printed as well as scannable
    out = out.replace('<p><b>Scan</b> for the project page, the CAD and the code</p>',
                      f'<p><b>Scan</b> for the project page, the CAD and the code {URL_HTML}</p>')
    assert URL_HTML in out and f"panels/out/{p0}.svg" in out and out.count('class="card region panel"') == 4
    return out


PORTRAIT_CSS = """
<style>
/* portrait (36 x 48 in) with the panels: the plum band holds the finding and the pictograph side by side, the
   pictograph at full size; the four cards keep their landscape size, so no type drops under 28 pt */
.layout-panels-portrait .poster-page { display: flex; flex-direction: column; width: 36in; height: 48in; }
.layout-panels-portrait .billboard { background: var(--plum); color: #fff; display: grid; grid-template-columns: 1fr 17.76in;
                                     gap: 0.8in; align-items: center; padding: 0.6in 0.9in 0.6in 1.0in; flex: none; }
.layout-panels-portrait .billboard .finding { display: flex; flex-direction: column; gap: 0.9in; }
.layout-panels-portrait .billboard .main-finding { font-size: 100pt; line-height: 1.13; margin: 0; }
.layout-panels-portrait .billboard .status { font-size: 56pt; font-weight: 700; color: var(--status); line-height: 1.15; margin: -0.55in 0 0; }
.layout-panels-portrait .billboard .key-figure.panel0 { margin: 0; width: 17.76in; height: 15.59in; }
.layout-panels-portrait .billboard .key-figure.panel0 img { width: 100%; height: 100%; display: block; }
.layout-panels-portrait .billboard .qr-block p { color: #fff; max-width: 8in; }
.layout-panels-portrait .billboard .qr-block p b { color: var(--gold); }
.layout-panels-portrait .billboard .qr-todo { border-color: #c9b8c7; color: #c9b8c7; width: 3in; height: 3in; }
.layout-panels-portrait .billboard .qr-block .qr { --qr-size: 3in; }
.layout-panels-portrait .right { flex: 1 1 auto; display: flex; flex-direction: column; padding: 0.5in 1.0in 0.5in;
                                 gap: 0.4in; min-height: 0; justify-content: space-between; }
.layout-panels-portrait .toprow { display: flex; align-items: center; gap: 0.6in; }
.layout-panels-portrait .toprow .head { flex: 1; }
.layout-panels-portrait .toprow .formal-title { font-size: 54pt; }
.layout-panels-portrait .toprow .authors { font-size: 36pt; }
.layout-panels-portrait .toprow .qr-block .qr { --qr-size: 2.8in; }
.layout-panels-portrait .toprow .qr-block p { max-width: 6in; }
.layout-panels-portrait .toprow .logo-byu { height: 1.2in; }   /* 1.5 in outdrew the billboard for first look (Edison rubber duck 4) */
.layout-panels-portrait .grid { display: grid; grid-template-columns: 14.97in 14.97in; grid-template-rows: 12.59in 12.59in;
                                gap: 0.7in 1.06in; justify-content: center; }
</style>
"""


def poster_portrait(variant: str = "a") -> str:
    """The same five panels on a 36 x 48 in portrait page."""
    land = (POSTER_DIR / "poster-landscape.html").read_text()
    head = re.search(r'<header class="head">.*?</header>', land, re.S).group(0)
    head = head.replace(" · chemistry advice from", "<br>Chemistry advice from")      # two lines by design
    head = head.replace("three-feed powder doser for self-driving", "three-feed powder doser<br>for self-driving")
    finding = (BILLBOARD_B if variant == "b"
               else re.search(r'<h2 class="main-finding">.*?</h2>', land, re.S).group(0) + "\n    " + STATUS)
    p0, alt = ("p0_pictograph", P0_ALT) if variant == "a" else ("p0_pictograph_b", P0_ALT_B)
    cards = "".join(f'\n      <article class="card region panel"><img src="panels/out/{stem}.svg" alt="{alt_}"></article>'
                    for stem, alt_ in CARDS)
    label = "" if variant == "a" else ", alternative billboard"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Multi-doser poster, portrait, with the five static panels{label} (36 x 48 in)</title>
<link rel="stylesheet" href="betterposter.css">
<link rel="stylesheet" href="multidoser.css">
<style>@page {{ size: 36in 48in; margin: 0; }}</style>{EXTRA_CSS}{PORTRAIT_CSS}
</head>
<!--
  Made by panels/make_poster.py: the portrait layout of the five static panels in panels/out/ (sources in
  panels/make_panels.py), with the title, authors and billboard of poster-landscape.html. Edit those, not this file.
{BUILD_LINES}-->
<body class="layout-panels-portrait size-36x48">
<main class="poster-page">

  <section class="billboard region">
    <div class="finding">
    {finding}
      <div class="qr-block">
        <div class="qr-todo">YouTube playlist QR goes here</div>
        <p><b>Watch</b> the animations: {WATCH}</p>
      </div>
    </div>
    <figure class="key-figure panel0">
      <div class="media"><img src="panels/out/{p0}.svg" alt="{alt}"></div>
    </figure>
  </section>

  <section class="right">
    <div class="toprow">
    {head}
      <div class="qr-block">
        <div class="qr" data-qr="https://vertical-cloud-lab.github.io/powder-doser/"></div>
        <p><b>Scan</b> for the project page, the CAD and the code {URL_HTML}</p>
      </div>
      <img class="logo-byu" src="figures/byu_logo.png" alt="BYU">
    </div>

    <div class="grid">{cards}
    </div>
  </section>

</main>
<script src="preview.js"></script>
</body>
</html>
"""


def grid_2x2() -> str:
    """The four cards on their own, at their size and spacing on the poster (30.64 x 25.88 in)."""
    w, h, gap = 14.97, 12.59, 0.70
    W, H = 2 * w + gap, 2 * h + gap
    imgs = "".join(
        f'<img src="out/{stem}.svg" alt="{alt}" style="position:absolute; left:{(i % 2) * (w + gap):.2f}in; '
        f'top:{(i // 2) * (h + gap):.2f}in; width:{w}in; height:{h}in; box-shadow:0.09in 0.09in 0.8in rgba(0,0,0,0.10)">'
        for i, (stem, alt) in enumerate(CARDS))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>The four cards of the multi-doser poster, as a 2 x 2 grid</title>
<style>
@page {{ size: {W:.2f}in {H:.2f}in; margin: 0; }}
html, body {{ margin: 0; padding: 0; background: #f4f4f4; }}
::-webkit-scrollbar {{ display: none; }}
</style>
</head>
<body data-w="{W:.2f}" data-h="{H:.2f}">
<div style="position:relative; width:{W:.2f}in; height:{H:.2f}in">{imgs}</div>
</body>
</html>
"""


TODO_BLOCK = re.compile(r'\s*<div class="qr-block">\s*<div class="qr-todo">YouTube playlist QR goes here</div>\s*<p>.*?</p>\s*</div>',
                        re.S)


def video_block(page: str, playlist: str | None) -> str:
    """The animations' QR code: the dashed placeholder (None), the playlist's own code (a URL), or no block at all ("")."""
    if playlist is None:
        return page
    if playlist == "":
        out, n = TODO_BLOCK.subn("", page)
    else:
        out, n = re.subn(r'<div class="qr-todo">YouTube playlist QR goes here</div>',
                         f'<div class="qr" data-qr="{html.escape(playlist)}"></div>', page)
    assert n == 1, n
    return out


QR_DIV = re.compile(r'(<div\b[^>]*\bdata-qr="([^"]+)"[^>]*>)(.*?)(</div>)', re.S)       # as in ../build.py


def fill_qr(page: str) -> str:
    """Draw each QR code into the HTML, as ../build.py does when it prints, so the posters show their codes in a
    browser too (build.py redraws them the same way)."""
    import segno

    def sub(m):
        svg = segno.make(html.unescape(m.group(2)), error="m").svg_inline(scale=10, border=0, omitsize=True,
                                                                         dark="#000000", light="#ffffff")
        return m.group(1) + svg + m.group(4)
    return QR_DIV.sub(sub, page)


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description="Write the four panel posters and grid_2x2.html.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--playlist", metavar="URL", help="print the YouTube playlist's QR code in place of the placeholder")
    g.add_argument("--no-playlist", action="store_true", help="leave out the animations' block (placeholder and caption)")
    ap.add_argument("--suffix", default="", help="add this to each poster's file name (e.g. -no-video) and leave the "
                                                 "main posters and grid_2x2.html as they are")
    ap.add_argument("--only", choices=["a", "b"], help="write only the A posters, or only the B posters")
    a = ap.parse_args()
    playlist = "" if a.no_playlist else a.playlist
    pages = {"poster-landscape-panels.html": poster("a"), "poster-landscape-panels-b.html": poster("b"),
             "poster-portrait-panels.html": poster_portrait("a"), "poster-portrait-panels-b.html": poster_portrait("b")}
    written = []
    for name, page in pages.items():
        if a.only and ("b" if name.endswith("-b.html") else "a") != a.only:
            continue
        if playlist == "":
            page = re.sub(r" \((\d+ x \d+ in)\)</title>", r", no animations block (\1)</title>", page, count=1)
        name = name.replace(".html", f"{a.suffix}.html")
        assert page.count(BUILD_LINES) == 1
        page = page.replace(BUILD_LINES, BUILD_LINES.format(name=name))
        (POSTER_DIR / name).write_text(fill_qr(video_block(page, playlist)))
        written.append(name)
    if not a.suffix:
        (HERE / "grid_2x2.html").write_text(grid_2x2())
        written.append("grid_2x2.html")
    print("wrote", ", ".join(written),
          {None: "(YouTube placeholder kept)", "": "(no animations block)"}.get(playlist, f"(playlist QR: {playlist})"))

if __name__ == "__main__":
    main()
