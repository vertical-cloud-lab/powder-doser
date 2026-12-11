"""Take-away receipts for the poster session: the 01 Cost panel as a till receipt, six to a US-letter page, to print
on card and cut out. A delight that carries the panel's finding (the price gap), with the QR code to the project page.

    python receipt_cards.py        # receipt_cards.html -> out/receipt_cards.pdf and out/receipt_cards.png

A handout, not the poster, so the poster's 28 pt rule doesn't apply: it is set at 10-13 pt, like a real receipt.
Prices come from DATA in make_panels.py, the same numbers as the panel.
"""
from __future__ import annotations

import io
from pathlib import Path

import segno
from playwright.sync_api import sync_playwright

import make_panels as mp
from svgkit import esc

HERE = Path(__file__).resolve().parent
URL = "https://vertical-cloud-lab.github.io/powder-doser/"
CARD_W, CARD_H = 2.75, 5.2              # in; 3 x 2 on a letter page with 0.25 in margins and gutters


def qr_svg() -> str:
    """The QR code as an SVG that scales to its box (segno writes a fixed width and height, and no viewBox)."""
    import re
    buf = io.BytesIO()
    segno.make(URL, error="m").save(buf, kind="svg", scale=1, border=2, xmldecl=False, svgns=True, dark="#191919")
    svg = buf.getvalue().decode()
    w, h = re.search(r'width="(\d+)"', svg).group(1), re.search(r'height="(\d+)"', svg).group(1)
    return re.sub(r'width="\d+" height="\d+"', f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges"', svg, count=1)


def card(qr: str) -> str:
    rows = {r["key"]: r for r in mp.DATA["prices"]}
    ours = rows["ours"]
    short = {"chronect": "CHRONECT XPR", "mti": "MTI dosing line", "quantos": "Mettler Toledo Quantos"}  # receipt-length names
    robots = "".join(f'<div class="item"><span>{esc(short[k])}</span><b>${rows[k]["usd"]:,}</b></div>'
                     for k in ("chronect", "mti", "quantos"))
    stripes = "".join(f'<i style="background:{c}"></i>' for c in (mp.A, mp.B, mp.C))
    return f"""<div class="card">
  <div class="tear top"></div>
  <div class="shop">POWDER DOSING</div>
  <div class="sub">Vertical Cloud Lab · BYU</div>
  <div class="rule"></div>
  {robots}
  <div class="rule"></div>
  <div class="ours"><span class="stripes">{stripes}</span>Our three-powder design</div>
  <div class="item sm"><span>parts</span><b>${ours["parts"]:,}</b></div>
  <div class="item sm"><span>balance</span><b>${ours["balance"]:,}</b></div>
  <div class="item total"><span>TOTAL (estimate)</span><b>${ours["usd"]:,}</b></div>
  <div class="rule"></div>
  <p class="note">Robots: vendor estimates; capabilities differ. Ours: designed, not yet built or tested.</p>
  <div class="qr">{qr}</div>
  <div class="url">vertical-cloud-lab.github.io/<br>powder-doser</div>
  <div class="thanks">Thank you for stopping by</div>
  <div class="tear bottom"></div>
</div>"""


def page() -> str:
    qr = qr_svg()
    cards = "\n".join(card(qr) for _ in range(6))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Take-away receipts: powder dosing, itemized</title>
<link rel="stylesheet" href="panels.css">
<style>
@page {{ size: 8.5in 11in; margin: 0; }}
html, body {{ margin: 0; background: #fff; }}
body {{ font-family: PosterSans, sans-serif; color: #191919; }}
.sheet {{ width: 8.5in; height: 11in; display: grid; grid-template-columns: repeat(3, {CARD_W}in);
          grid-template-rows: repeat(2, {CARD_H}in); gap: 0.25in 0.0in; justify-content: space-evenly; align-content: center; }}
.card {{ position: relative; box-sizing: border-box; padding: 0.22in 0.2in 0.2in; display: flex; flex-direction: column;
         gap: 0.035in; border-left: 1px dashed #c2c2c2; border-right: 1px dashed #c2c2c2;
         font-variant-numeric: tabular-nums; }}
.tear {{ position: absolute; left: 0; right: 0; height: 8px; background-repeat: repeat-x;
         background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='12' height='8'><path d='M0,1 L6,7 L12,1' fill='none' stroke='%23a0a0a0' stroke-width='1.2'/></svg>"); }}
.tear.top {{ top: 0; }}
.tear.bottom {{ bottom: 0; transform: scaleY(-1); }}
.shop {{ text-align: center; font-weight: 900; font-size: 13pt; letter-spacing: 0.08em; margin-top: 0.04in; }}
.sub {{ text-align: center; font-size: 9pt; color: #666; }}
.rule {{ border-top: 1.5px dashed #999; margin: 0.06in 0; }}
.item {{ display: flex; justify-content: space-between; align-items: baseline; gap: 0.08in; font-size: 10pt; }}
.item span {{ flex: 1; overflow: hidden; white-space: nowrap; }}
.item span::after {{ content: " ........................................"; color: #999; }}
.item b {{ font-weight: 700; }}
.item.sm {{ font-size: 9.5pt; padding-left: 0.18in; color: #333; }}
.item.total {{ font-size: 12pt; font-weight: 900; margin-top: 0.03in; }}
.item.total b {{ font-weight: 900; }}
.ours {{ font-size: 10pt; font-weight: 700; display: flex; align-items: center; gap: 0.06in; }}
.stripes {{ display: inline-flex; flex-direction: column; gap: 1px; }}
.stripes i {{ display: block; width: 0.07in; height: 0.05in; }}
.note {{ font-size: 8.5pt; color: #666; margin: 0; line-height: 1.25; }}
.qr {{ align-self: center; width: 1.05in; height: 1.05in; margin-top: 0.06in; }}
.qr svg {{ width: 100%; height: 100%; display: block; }}
.url {{ text-align: center; font-size: 8.5pt; font-weight: 700; line-height: 1.2; }}
.thanks {{ text-align: center; font-size: 9pt; font-style: italic; color: #666; margin-top: auto; }}
</style>
</head>
<!-- Made by receipt_cards.py from DATA in make_panels.py. Print at Actual size on US letter card, cut along the dashes. -->
<body>
<main class="sheet">
{cards}
</main>
</body>
</html>
"""


def main() -> None:
    html = HERE / "receipt_cards.html"
    html.write_text(page())
    out = HERE / "out"
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = browser.new_page(viewport={"width": 816, "height": 1056}, device_scale_factor=2)
        pg.goto(html.as_uri(), wait_until="load")
        pg.evaluate("document.fonts.ready.then(() => true)")
        pg.pdf(path=str(out / "receipt_cards.pdf"), width="8.5in", height="11in", print_background=True,
               margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        pg.screenshot(path=str(out / "receipt_cards.png"), full_page=True)
        browser.close()
    print(out / "receipt_cards.pdf", out / "receipt_cards.png")


if __name__ == "__main__":
    main()
