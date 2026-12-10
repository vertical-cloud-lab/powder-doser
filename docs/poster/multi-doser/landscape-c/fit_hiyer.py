"""Poster C at HIYER's size: the template's slide, 26.7 x 20 in (landscape, the default) or turned upright (--portrait).

    python build.py poster-4x3.html          # first: the 48.06 x 36 in PDF and build/runs-poster-4x3.json
    python fit_hiyer.py                      # -> poster-hiyer.pdf, .png, .pptx and build/check-poster-hiyer.txt
    python fit_hiyer.py --portrait           # the same from poster-portrait.pdf (36 x 48 in) -> poster-portrait-hiyer.*
    python fit_hiyer.py --src poster-4x3-flow-words --out options/flow-words/poster-hiyer   # a variant (make_options.py)

Asked for on PR 227 (Ethan, 9 Dec 2026): "Take the most recent portrait edition and scale it down to the dimensions
specified by HIYER", then "Meant landscape. Fix that." HIYER gave no size other than its template, whose slide "is
sized for how it will be printed" (the student, 2026-12-04 review, [04:35]); that slide is 24,414,163 x 18,288,000 EMU,
26.7 x 20 in, landscape.

The landscape poster is 3:2 (54 x 36 in), so make_poster.py lays it out again in the slide's 4:3 shape at 9/5 of its
size, 48.06 x 36 in (poster-4x3.html), and this script shrinks that by one factor, 20/36 = 5/9 (55.6 %), with no
reflow: type, pictures, lines and the QR code alike. (The portrait, 36 x 48 in, is already the slide's shape upright.)
- PDF: the source PDF drawn at that scale on the smaller page, so it stays vector with the same embedded font.
- PowerPoint: made from the source HTML by ../html_to_pptx.py --scale, on a slide of exactly the template's size.
- PNG: the new PDF rendered 2400 px wide.
The check prints what the type and the QR code become at this size, and at 150 % of it (40 x 30 in): the template's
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
SLIDE_EMU = (24414163, 18288000)                  # HIYER's template slide, 26.7 x 20 in
QR_IN = 2.75                                      # the QR code's side on the full-size posters (make_poster.footer's qs;
                                                  # 2.5 in for a few minutes on 10 Dec 2026, while the footer was compact)
FIGURE_MIN_PT = 28                                # the smallest type inside the drawings (../panels/build_panels.py)
LAYOUTS = {   # source stem -> (output stem, slide (w, h) in EMU, the drawings' smallest scale on that poster, its size)
    "poster-4x3": ("poster-hiyer", SLIDE_EMU, min(mp.PIC43, mp.TOP43_S), "48.06 x 36 in landscape (4:3)"),
    "poster-portrait": ("poster-portrait-hiyer", SLIDE_EMU[::-1], 1.0, "36 x 48 in portrait"),
}


def main() -> None:
    args = sys.argv[1:]
    src_stem = "poster-portrait" if "--portrait" in args else "poster-4x3"
    if "--src" in args:              # a variant of the 4:3 landscape, made by make_options.py
        src_stem = args[args.index("--src") + 1]
    STEM, slide, fig_k, src_name = LAYOUTS.get(src_stem, ("",) + LAYOUTS["poster-4x3"][1:])
    if "--out" in args:
        STEM = args[args.index("--out") + 1]
        (HERE / STEM).parent.mkdir(parents=True, exist_ok=True)
    W_IN, H_IN = (v / 914400 for v in slide)
    src = pymupdf.open(HERE / f"{src_stem}.pdf")
    W, H = src[0].rect.width, src[0].rect.height
    k = min(W_IN * PT / W, H_IN * PT / H)
    doc = pymupdf.open()
    page = doc.new_page(width=W_IN * PT, height=H_IN * PT)
    page.show_pdf_page(pymupdf.Rect(0, 0, W * k, H * k), without_backdrop(src), 0)
    doc.set_metadata({**src.metadata, "title": f"{(src.metadata.get('title') or 'poster C').split(' (multi-doser')[0]}"
                                                f" (multi-doser poster C at HIYER's size, {W_IN:.1f} x {H_IN:.1f} in)"})
    pdf = HERE / f"{STEM}.pdf"
    doc.save(pdf, garbage=3, deflate=True)
    doc.close()

    doc = pymupdf.open(pdf)
    pg = doc[0]
    pg.get_pixmap(matrix=pymupdf.Matrix(2400 / pg.rect.width, 2400 / pg.rect.width)).save(HERE / f"{STEM}.png")
    fonts = sorted({f[3] for f in pg.get_fonts(full=True)})

    # the QR code, from a 300 dpi render of the footer (the bottom 6 in of the full-size poster)
    import zxingcpp
    from PIL import Image
    clip = pymupdf.Rect(0, pg.rect.height - 6 * PT * k, pg.rect.width, pg.rect.height)
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(300 / PT, 300 / PT), clip=clip)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    decoded = [r.text for r in zxingcpp.read_barcodes(img)]
    doc.close()

    pptx = HERE / f"{STEM}.pptx"
    subprocess.run([sys.executable, str(HERE.parent / "html_to_pptx.py"), str(HERE / f"{src_stem}.html"),
                    "--scale", f"{k:.6f}", "--slide", f"{W_IN:.6f}x{H_IN:.6f}", "--out", str(pptx)],
                   check=True)

    runs = json.loads((HERE / "build" / f"runs-{src_stem}.json").read_text())
    smallest = min(r["pt"] for r in runs)
    sizes = sorted({round(r["pt"], 1) for r in runs})
    fig_min = FIGURE_MIN_PT * fig_k
    lines = [
        f"{STEM}: {W_IN:.2f} x {H_IN:.2f} in (HIYER's template slide{', upright' if H_IN > W_IN else ''}), the {src_name} poster at {k:.2%}",
        f"  live text: smallest {smallest:.0f} pt -> {smallest * k:.1f} pt here, {smallest * k * 1.5:.1f} pt printed at 150 % ({W_IN * 1.5:.0f} x {H_IN * 1.5:.0f} in)",
        f"  live text sizes on the {src_name} poster (pt): {', '.join(f'{v:g}' for v in sizes)}",
        f"  -> here (pt): {', '.join(f'{v * k:.1f}' for v in sizes)}",
        f"  type in the drawings: {fig_min:.1f} pt or more on that poster -> {fig_min * k:.1f} pt here, {fig_min * k * 1.5:.1f} pt at 150 %",
        f"  QR code: {QR_IN * k * 2.54:.1f} cm here, {QR_IN * k * 1.5 * 2.54:.1f} cm at 150 %; decodes to {decoded}",
        f"  fonts in the PDF: {', '.join(fonts)}",
    ]
    ok = decoded == [mp.QR_URL]
    lines.append("  QR OK" if ok else f"  ERROR: QR code should decode to {mp.QR_URL}")
    report = "\n".join(lines)
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build" / f"check-{STEM.replace('/', '-')}.txt").write_text(report + "\n")
    print(report)
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
