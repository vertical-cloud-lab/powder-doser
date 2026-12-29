"""Proof tiles: parts of a poster's PDF at 100 %, one per US-letter page, to print on an office printer before
ordering the poster. They show what a reader at the board will see: the smallest type (24 pt source lines, 28 pt
labels), pale text on plum, the thin grey leaders, and the QR code at its real size, to scan with a phone.

    python proof_tiles.py ../poster-landscape-panels-b.html      # -> ../proof-tiles-landscape-panels-b.pdf

Run it after build.py has written the poster's PDF next to its HTML. Print the tiles at "Actual size" (100 %), not
"Fit to page". The tiles are cut from the vector PDF, so they are as sharp as the poster will be.
"""
from __future__ import annotations

import pathlib
import sys

import pymupdf
from playwright.sync_api import sync_playwright

PT = 72.0
PAGE_W, PAGE_H = 11 * PT, 8.5 * PT        # US letter, landscape
M, CAP = 0.3 * PT, 0.4 * PT               # margin (most office printers reach 0.25 in), and the caption's band
CW, CH = PAGE_W - 2 * M, PAGE_H - 2 * M - CAP

# element boxes in the poster's own coordinates, in pt (CSS px x 0.75), measured with print media as build.py prints
BOXES_JS = """() => {
  const o = document.querySelector('.poster-page').getBoundingClientRect();
  const r = e => { const b = e.getBoundingClientRect();
                   return [b.left - o.left, b.top - o.top, b.right - o.left, b.bottom - o.top].map(v => v * 0.75); };
  return { status: r(document.querySelector('p.status')),
           p0: r(document.querySelector('figure.key-figure.panel0')),
           cards: [...document.querySelectorAll('article.card.panel')].map(r),
           qr: r(document.querySelector('.qr-block .qr')) };
}"""


def boxes(html: pathlib.Path) -> dict:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        page = browser.new_page()
        page.emulate_media(media="print")
        page.goto(html.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready.then(() => true)")
        res = page.evaluate(BOXES_JS)
        browser.close()
    return res


def tiles(b: dict) -> list[tuple[str, float, float]]:
    """(what to check, left, top) of each tile, in poster pt. The grid's cards are in reading order: 01, 02, 03, 04."""
    s, p0, (c1, c2, c3, c4), q = b["status"], b["p0"], b["cards"], b["qr"]
    inch = PT
    return [
        ("Billboard: the sentence, and the status line under it on plum", s[0] - 0.3 * inch, s[3] + 0.5 * inch - CH),
        ("P0, top left: the header with its A and B badges, the hours, 'By hand'", p0[0] + 40, p0[1]),  # 40 pt: header's start
        ("P0, bottom right: 'the night shift', and the 24 pt fine print on plum", p0[2] - CW, p0[3] - CH - 40),
        ("01 Cost: the receipts, and the 24 pt fine print", c1[0], c1[3] - CH),
        ("02 Chemistry: the lollipops, the chain, and the notes under it", c2[0], c2[3] - CH),
        ("03 Design process: the comment, the timeline, and the fine print", c3[0], c3[3] - CH),
        ("04 Hardware: the callouts and their thin grey leaders", c4[0] + 266, c4[3] - CH),   # 266 pt: left of the beaker's dot
        ("The QR code at its printed size: scan it with a phone", (q[0] + q[2]) / 2 - CW / 2 + 2.5 * inch,
         (q[1] + q[3]) / 2 - CH / 2),
    ]


def main() -> None:
    html = pathlib.Path(sys.argv[1]).resolve()
    pdf = html.with_suffix(".pdf")
    out = html.with_name("proof-tiles-" + html.stem.removeprefix("poster-") + ".pdf")
    src = pymupdf.open(pdf)
    W, H = src[0].rect.width, src[0].rect.height
    doc = pymupdf.open()
    ts = tiles(boxes(html))
    for i, (what, x0, y0) in enumerate(ts, 1):
        x0 = min(max(x0, 0), W - CW)
        y0 = min(max(y0, 0), H - CH)
        page = doc.new_page(width=PAGE_W, height=PAGE_H)
        target = pymupdf.Rect(M, M + CAP, M + CW, M + CAP + CH)
        page.show_pdf_page(target, src, 0, clip=pymupdf.Rect(x0, y0, x0 + CW, y0 + CH))
        page.draw_rect(target, color=(0.6, 0.6, 0.6), width=0.5)
        page.insert_text((M, M + 12), f"{html.stem}  ·  tile {i} of {len(ts)}: {what}", fontsize=11, color=(0.1, 0.1, 0.1))
        page.insert_text((M, M + 24), f"Print at Actual size (100 %). This tile is {CW / PT:.1f} x {CH / PT:.1f} in of the "
                                      f"{W / PT:.0f} x {H / PT:.0f} in poster, from {x0 / PT:.1f} in across and "
                                      f"{y0 / PT:.1f} in down.", fontsize=9, color=(0.4, 0.4, 0.4))
    doc.save(out, garbage=3, deflate=True)
    print(out, f"{len(ts)} tiles", f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
