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

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTER_DIR = HERE.parent
PAGES = "vertical-cloud-lab.github.io/powder-doser"

# grid order follows the story: why (bottleneck), what for (chemistry), how (agents), what (design)
CARDS = [
    ("p1_bottleneck", "01, Cost. Powder dispensing is a bottleneck in self-driving labs: robots cost $75k to $300k; our "
                      "design: $2,360, balance included. Price receipts for a CHRONECT XPR workstation ($300,000), an MTI "
                      "robotic dosing line ($100,000), a Mettler Toledo Quantos ($75,000), and our three-powder design (an "
                      "estimate: $860 of parts and a $1,500 balance)."),
    ("p2_chemistry", "02, Chemistry. In a living polymerization, the order of the doses becomes the order along the chain. "
                     "Philip Lampkin: dose once, then wait an hour, then dose the other. An example run, hour by hour: 3 g "
                     "of A, 3 g of B, 2 g of C, 1 g each of A and B, 2 g of A, each linked to its block of a bead chain: "
                     "A block, B block, C block, mixed block, A block."),
    ("p4_how_we_built_it", "03, Design process. A chemist's need became a three-auger design in 24 days, one GitHub comment "
                           "at a time. Ethan's first ask on issue 204, to combine 2-3 of the existing dispensing setups on "
                           "a single base without someone having to switch the augers, and the agent's first design "
                           "concept 45 minutes later. Below, the 29 asks over 24 days as dots, one of them the chemist's."),
    ("p3_design", "04, Hardware. Three augers share one beaker and one balance, so nobody swaps augers by hand. The CAD "
                  "render with powders A, B and C on the three augers, and callouts: three augers, one per powder, each "
                  "tilts, turns and taps out its own dose, into one beaker, on one balance that weighs every dose. "
                  "Design render, not yet built."),
]
P0_ALT = ("Example schedule, not test data: a dose of A or B every hour. Two 24-hour strips from 8 AM to 8 AM. By hand: "
          "a chemist weighs a dose every hour until 6 PM, 10 doses, then goes home, and nothing is added until 8 AM. With "
          "the doser: the chemist loads it and goes home, and the doser keeps dosing through the night shift while the "
          "chemist sleeps, 24 doses. We designed the doser to work the night shift; it is not yet built or tested.")

EXTRA_CSS = """
<style>
/* the five static panels (panels/): each is a whole card, or the whole key figure */
.layout-billboard .billboard .key-figure.panel0 { background: none; padding: 0; border-radius: 0; }
.key-figure.panel0 .media { display: flex; }
.key-figure.panel0 img { width: 100%; height: 100%; object-fit: contain; display: block; }
.card.panel { padding: 0; overflow: hidden; }
.card.panel > img { width: 100%; height: 100%; object-fit: contain; display: block; }
.qr-block .url { display: block; font-weight: 700; color: var(--ink); margin-top: 0.08in; }
</style>
"""


def poster() -> str:
    src = (POSTER_DIR / "poster-landscape.html").read_text()
    out = src.replace("<title>Multi-doser poster, landscape draft (54 x 36 in)</title>",
                      "<title>Multi-doser poster, landscape, with the five static panels (54 x 36 in)</title>")
    out = out.replace('<style>@page { size: 54in 36in; margin: 0; }</style>',
                      '<style>@page { size: 54in 36in; margin: 0; }</style>' + EXTRA_CSS)
    out = out.replace("<!--\n  Landscape draft of the multi-doser poster,",
                      "<!--\n  Made by panels/make_poster.py from poster-landscape.html: the key figure and the four cards are the\n"
                      "  static panels in panels/out/ (sources in panels/make_panels.py). Edit those, not this file.\n\n"
                      "  Landscape draft of the multi-doser poster,", 1)
    # the key figure
    fig = re.search(r'<figure class="key-figure".*?</figure>', out, re.S)
    out = out[:fig.start()] + (
        '<figure class="key-figure panel0">\n'
        '      <div class="media"><img src="panels/out/p0_pictograph.svg" alt="' + P0_ALT + '"></div>\n'
        '    </figure>') + out[fig.end():]
    # the four cards
    grid = re.search(r'(<div class="grid">)(.*?)(\n    </div>\n\n    <footer)', out, re.S)
    cards = "".join(f'\n      <article class="card region panel"><img src="panels/out/{stem}.svg" alt="{alt}"></article>\n'
                    for stem, alt in CARDS)
    out = out[:grid.start(2)] + cards + out[grid.end(2):]
    # the project page, printed as well as scannable
    out = out.replace('<p><b>Scan</b> for the project page, the CAD and the code</p>',
                      f'<p><b>Scan</b> for the project page, the CAD and the code <span class="url">{PAGES.replace("/", "/<wbr>")}</span></p>')
    assert PAGES.replace("/", "/<wbr>") in out and "panels/out/p0_pictograph.svg" in out and out.count('class="card region panel"') == 4
    return out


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


def main() -> None:
    (POSTER_DIR / "poster-landscape-panels.html").write_text(poster())
    (HERE / "grid_2x2.html").write_text(grid_2x2())
    print("wrote ../poster-landscape-panels.html and grid_2x2.html")


if __name__ == "__main__":
    main()
