"""Poster C's portrait at HIYER's size: the template's slide (26.7 x 20 in) turned upright, 20 x 26.7 in.

    python build.py poster-portrait.html     # first: the 36 x 48 in PDF and build/runs-poster-portrait.json
    python fit_hiyer.py                      # -> poster-portrait-hiyer.pdf, .png, .pptx and build/check-poster-portrait-hiyer.txt

Asked for on PR 227 (Ethan, 9 Dec 2026): "Take the most recent portrait edition and scale it down to the dimensions
specified by HIYER." HIYER gave no size other than its template, whose slide "is sized for how it will be printed"
(the student, 2026-12-04 review, [04:35]); that slide is 24,414,163 x 18,288,000 EMU, 26.7 x 20 in.

The portrait is 36 x 48 in, the same 3:4 shape to within 0.03 in, so everything shrinks by one factor, 20/36 = 5/9
(55.6 %), with no reflow: type, pictures, lines and the QR code alike. The poster sits at the top of the page and the
0.03 in left over is white, at the foot of the (white) footer.
- PDF: the portrait's own PDF drawn at that scale on the smaller page, so it stays vector with the same embedded font.
- PowerPoint: made from poster-portrait.html by ../html_to_pptx.py --scale, on a slide of exactly the template's size.
- PNG: the new PDF rendered 2400 px wide.
The check prints what the type and the QR code become at this size, and at 150 % of it (30 x 40 in): the template's
own notes give its columns as 13.33 in wide and ask for text of "roughly 21 pt", and the HIYER handout asks for about
32 pt text and a 72 pt title "at the intended printing scale", which is that slide printed at 150 %. It also decodes the
QR code from a render of the new PDF.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_poster as mp  # noqa: E402  (this folder's, not ../panels/make_poster.py)

sys.path.insert(1, str(HERE.parent / "panels"))
from fit_board import without_backdrop  # noqa: E402  (paints the browser's grey backdrop white, so no hairline shows)

PT = 72.0
SLIDE_EMU = (18288000, 24414163)                  # HIYER's template slide, 26.7 x 20 in, turned upright
W_IN, H_IN = (v / 914400 for v in SLIDE_EMU)
SRC = HERE / "poster-portrait.pdf"
STEM = "poster-portrait-hiyer"
QR_IN = 2.75                                      # the QR code's side on the 36 x 48 in portrait (make_poster.footer)
FIGURE_MIN_PT = 28                                # the smallest type inside the drawings (../panels/build_panels.py)


def main() -> None:
    src = pymupdf.open(SRC)
    W, H = src[0].rect.width, src[0].rect.height
    k = min(W_IN * PT / W, H_IN * PT / H)
    doc = pymupdf.open()
    page = doc.new_page(width=W_IN * PT, height=H_IN * PT)
    page.show_pdf_page(pymupdf.Rect(0, 0, W * k, H * k), without_backdrop(src), 0)
    doc.set_metadata({**src.metadata, "title": f"{src.metadata.get('title') or 'poster C, portrait'}, "
                                                f"at HIYER's size ({W_IN:g} x {H_IN:.1f} in)"})
    pdf = HERE / f"{STEM}.pdf"
    doc.save(pdf, garbage=3, deflate=True)
    doc.close()

    doc = pymupdf.open(pdf)
    pg = doc[0]
    pg.get_pixmap(matrix=pymupdf.Matrix(2400 / pg.rect.width, 2400 / pg.rect.width)).save(HERE / f"{STEM}.png")
    fonts = sorted({f[3] for f in pg.get_fonts(full=True)})

    # the QR code, from a 600 dpi render of the footer's left end (it sits within 7 in of the left and 6 in of the foot)
    import zxingcpp
    from PIL import Image
    clip = pymupdf.Rect(0, pg.rect.height - 6 * PT * k, 7 * PT * k, pg.rect.height)
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(600 / PT, 600 / PT), clip=clip)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    decoded = [r.text for r in zxingcpp.read_barcodes(img)]
    doc.close()

    pptx = HERE / f"{STEM}.pptx"
    subprocess.run([sys.executable, str(HERE.parent / "html_to_pptx.py"), str(HERE / "poster-portrait.html"),
                    "--scale", f"{k:.6f}", "--slide", f"{W_IN:.6f}x{H_IN:.6f}", "--out", str(pptx)],
                   check=True)

    runs = json.loads((HERE / "build" / "runs-poster-portrait.json").read_text())
    smallest = min(r["pt"] for r in runs)
    sizes = sorted({round(r["pt"], 1) for r in runs})
    lines = [
        f"{STEM}: {W_IN:g} x {H_IN:.2f} in (HIYER's template slide, upright), the 36 x 48 in portrait at {k:.2%}",
        f"  live text: smallest {smallest:.0f} pt -> {smallest * k:.1f} pt here, {smallest * k * 1.5:.1f} pt printed at 150 % (30 x 40 in)",
        f"  live text sizes on the 36 x 48 in poster (pt): {', '.join(f'{v:g}' for v in sizes)}",
        f"  -> here (pt): {', '.join(f'{v * k:.1f}' for v in sizes)}",
        f"  type in the drawings: {FIGURE_MIN_PT} pt or more -> {FIGURE_MIN_PT * k:.1f} pt here, {FIGURE_MIN_PT * k * 1.5:.1f} pt at 150 %",
        f"  QR code: {QR_IN * k * 2.54:.1f} cm here, {QR_IN * k * 1.5 * 2.54:.1f} cm at 150 %; decodes to {decoded}",
        f"  fonts in the PDF: {', '.join(fonts)}",
    ]
    ok = decoded == [mp.QR_URL]
    lines.append("  QR OK" if ok else f"  ERROR: QR code should decode to {mp.QR_URL}")
    report = "\n".join(lines)
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build" / f"check-{STEM}.txt").write_text(report + "\n")
    print(report)
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
