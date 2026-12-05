"""Fit a poster to a smaller board: its PDF at one scale on a page the size of the board, as a print shop's "fit to
page" would, but with the plum billboard running to the board's edges instead of white bands around the poster.

    python fit_board.py ../poster-landscape-panels-b.html 40x30     # -> ../poster-landscape-panels-b-40x30.pdf
    python fit_board.py ../poster-portrait-panels-b.html 30x40      # -> ../poster-portrait-panels-b-30x40.pdf

HIYER's template is laid out for 40 x 30 in (its notes: "Columns are 13.33" wide"), and these posters are 54 x 36 in
and 36 x 48 in. Every size shrinks by the same factor, so the script prints what the 28 pt labels, the 24 pt source
lines and the QR code become. Run it after build.py has written the poster's PDF next to its HTML. The PDF stays
vector, with the same embedded fonts.
"""
from __future__ import annotations

import pathlib
import sys

import pymupdf
from playwright.sync_api import sync_playwright

PT = 72.0
PLUM = (0x31 / 255, 0x09 / 255, 0x2D / 255)          # --plum in ../multidoser.css

QR_JS = """() => { const b = document.querySelector('.qr-block .qr').getBoundingClientRect();
                return (b.right - b.left) * 0.75; }"""


def qr_width(html: pathlib.Path) -> float:
    """The QR code's printed width in the poster's own pt, measured with print media as build.py prints."""
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        page = browser.new_page()
        page.emulate_media(media="print")
        page.goto(html.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready.then(() => true)")
        res = page.evaluate(QR_JS)
        browser.close()
    return res


def plum_rect(page: pymupdf.Page) -> pymupdf.Rect:
    """The billboard: the largest plum fill on the poster's page."""
    rs = [d["rect"] for d in page.get_drawings()
          if d.get("fill") and all(abs(a - b) < 0.01 for a, b in zip(d["fill"], PLUM))]
    return max(rs, key=lambda r: r.get_area())


def without_backdrop(src: pymupdf.Document) -> pymupdf.Document:
    """A copy of the poster with the browser's grey backdrop (``body { background: #8c8c8c }`` in ../betterposter.css,
    which the white page covers) painted white. Scaled off the page's edge, the two fills' shared edge would show as a
    faint grey hairline on screen."""
    doc = pymupdf.open("pdf", src.tobytes())
    xref = doc[0].get_contents()[0]
    s = doc.xref_stream(xref)
    grey = b".549 .549 .549 RG .549 .549 .549 rg"
    i = s.find(grey)
    assert 0 <= i < 200, "the backdrop should be the page's first fill"
    doc.update_stream(xref, s[:i] + b"1 1 1 RG 1 1 1 rg" + s[i + len(grey):])
    return doc


def main() -> None:
    html = pathlib.Path(sys.argv[1]).resolve()
    bw, bh = (float(v) * PT for v in sys.argv[2].lower().split("x"))
    src = pymupdf.open(html.with_suffix(".pdf"))
    W, H = src[0].rect.width, src[0].rect.height
    k = min(bw / W, bh / H)
    x0, y0 = (bw - W * k) / 2, (bh - H * k) / 2          # centred; the spare room goes to both sides equally
    bb = plum_rect(src[0])

    doc = pymupdf.open()
    page = doc.new_page(width=bw, height=bh)
    # Under the poster, its billboard again, run to the board's edges along whichever side the poster doesn't fill:
    # a full-height column (landscape) up and down, a full-width band (portrait) left and right.
    under = pymupdf.Rect(x0 + bb.x0 * k, y0 + bb.y0 * k, x0 + bb.x1 * k, y0 + bb.y1 * k)
    if bb.y0 < 1 and bb.y1 > H - 1:
        under.y0, under.y1 = 0, bh
    if bb.x0 < 1 and bb.x1 > W - 1:
        under.x0, under.x1 = 0, bw
    page.draw_rect(under, color=None, fill=PLUM, width=0)
    page.show_pdf_page(pymupdf.Rect(x0, y0, x0 + W * k, y0 + H * k), without_backdrop(src), 0)
    doc.set_metadata({**src.metadata, "title": f"{src.metadata.get('title') or html.stem}, fitted to {sys.argv[2]} in"})

    out = html.with_name(f"{html.stem}-{sys.argv[2]}.pdf")
    doc.save(out, garbage=3, deflate=True)
    qr_in = qr_width(html) * k / PT
    print(f"{out.name}: {bw / PT:g} x {bh / PT:g} in, the poster at {k:.1%} ({W * k / PT:.1f} x {H * k / PT:.1f} in); "
          f"28 pt labels -> {28 * k:.1f} pt, 24 pt sources -> {24 * k:.1f} pt, QR code {qr_in:.1f} in "
          f"({qr_in * 2.54:.1f} cm); {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
