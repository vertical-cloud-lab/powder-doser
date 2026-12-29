"""Every printed string of the panels (from their SVG) and of the four posters' HTML, in one Markdown file for
proofreading (Edison's fourth rubber duck read edison/rubber-duck-4-print/poster_text.md).

    python poster_text.py . poster_text.md        # from panels/, after make_panels.py and make_poster.py
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PANELS = Path(sys.argv[1]).resolve()     # the panels/ folder
OUT = Path(sys.argv[2])
NS = "{http://www.w3.org/2000/svg}"

def svg_lines(html: str) -> list[str]:
    svg = re.search(r"<svg.*?</svg>", html, re.S).group(0)
    root = ET.fromstring(svg)
    lines, last_y, last_run = [], None, False
    for t in root.iter(NS + "text"):
        y = t.get("y")
        parts, cur = [], ""
        tspans = list(t.iter(NS + "tspan"))
        if not tspans:
            cur = "".join(t.itertext())
        else:
            if t.text and t.text.strip():
                cur += t.text
            for i, ts in enumerate(tspans):
                if ts.get("x") is not None and i > 0:
                    parts.append(cur)
                    cur = ""
                cur += "".join(ts.itertext())
        parts.append(cur)
        parts = [p for p in parts if p.strip()]
        if not parts:
            continue
        is_run = "white-space:pre" in (t.get("style") or "")
        if len(parts) == 1 and y is not None and y == last_y and lines and is_run and last_run:
            lines[-1] += parts[0]                    # runs of one line, placed side by side
        elif len(parts) == 1 and y is not None and y == last_y and lines:
            lines[-1] += "  |  " + parts[0]          # separate labels at the same height
        else:
            lines.extend(parts)
        last_y, last_run = y, is_run
    return lines

out = ["# Every printed string, for proofreading", "", "Taken from the panels' SVG and the posters' HTML. One bullet per line of type; ' | ' separates labels that sit at the same height (axis ticks, a row's left and right labels). The letters A, B, C on their own are the powder badges.", ""]
for stem, name in [("p0_pictograph", "P0 pictograph (A posters)"), ("p0_pictograph_b", "P0 pictograph (B posters)"),
                   ("p1_bottleneck", "01 Cost"), ("p2_chemistry", "02 Chemistry"),
                   ("p4_how_we_built_it", "03 Design process"), ("p3_design", "04 Hardware")]:
    out += [f"## {name} ({stem})", ""]
    out += [f"- {l}" for l in svg_lines((PANELS / f"{stem}.html").read_text())]
    out.append("")

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page()
    for stem in ["poster-landscape-panels", "poster-landscape-panels-b", "poster-portrait-panels", "poster-portrait-panels-b"]:
        pg.goto((PANELS.parent / f"{stem}.html").resolve().as_uri())
        txt = pg.evaluate("document.body.innerText")
        out += [f"## Poster text outside the panels: {stem}", ""]
        out += [f"- {l.strip()}" for l in txt.splitlines() if l.strip()]
        out.append("")
    b.close()
OUT.write_text("\n".join(out) + "\n")
print(OUT, len(out), "lines")
