"""Render poster C's plum column with each billboard said in the 2026-12-04 poster review, side by side, so the
message can be picked by eye. Nothing on the poster changes; poster.html keeps make_poster.BILL.

    python billboard_options.py        # -> billboard-options/option-1..4.png and billboard-options/options.png

Each option is set in the same box (left 1.42 in, 18.6 in wide) above the same pictograph. Option 1 is the poster's
own, with "via generative prototyping" under it as on the poster; the others already say "generatively prototyped",
so they go without that line and may end where it ends (make_poster.PIC_GAP above the pictograph). A longer billboard
moves up, and if it still doesn't fit its type shrinks in 5 pt steps from 125 pt.
Where each wording comes from is in billboard-options/README.md. Needs playwright, Pillow and Chrome.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

import make_poster as mp

HERE = Path(__file__).resolve().parent
OUT = HERE / "billboard-options"
NW = '<span style="white-space:nowrap">{}</span>'

OPTIONS = [  # (label for the sheet, billboard HTML)
    ("1. On poster C now",
     'We designed a <strong>three-powder doser</strong> to <strong class="tw">run overnight</strong>'),
    ("2. Student's, in the meeting",
     f'Our generatively prototyped <strong>{NW.format("three-auger")} powder dispenser</strong> could be '
     '<strong class="tw">the answer to chemists’ prayers</strong>'),
    ("3. Sterling's start, with 1",
     f'We <strong>{NW.format("generatively prototyped")}</strong> a <strong>{NW.format("three-powder")} doser</strong> '
     'to <strong class="tw">run overnight</strong>'),
    ("4. Sterling's list (21:54 UTC)",
     f'Our generatively prototyped <strong>{NW.format("three-powder")} doser</strong> could let '
     '<strong class="tw">chemists go home at night</strong>'),
]

BILL_END, MIN_TOP = mp.PIC_TOP - mp.PIC_GAP, 1.2   # the lowest a bill may end (as on the poster) and the highest it may start


def html_for(bill: str, pt: int, top: float) -> str:
    body = mp.poster_landscape()
    if bill != mp.BILL:          # the other candidates say "generatively prototyped" themselves
        body = re.sub(r'<p class="via"[^>]*>.*?</p>\n?', "", body)
    body = body.replace(mp.BILL, bill).replace(
        f'class="bill" style="left:1.42in;top:{mp.BILL_TOP}in;width:18.6in"',
        f'class="bill" style="left:1.42in;top:{top:.3f}in;width:18.6in;font-size:{pt}pt"')
    page = mp.page(body, 54, 36, "billboard option")
    if bill == mp.BILL:          # the poster's own billboard keeps its no-wrap bold phrases, as on the poster
        return page
    return page.replace("</style>", ".bill strong { white-space: normal; }\n</style>")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    tmp = HERE / "_billboard_option.html"
    shots = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"))
        pg = b.new_page(viewport={"width": 54 * 96, "height": 36 * 96}, device_scale_factor=40 / 96)
        pg.emulate_media(media="print")
        for i, (label, bill) in enumerate(OPTIONS, 1):
            pt, top = mp.BILL_PT, mp.BILL_TOP
            while True:
                tmp.write_text(html_for(bill, pt, top))
                pg.goto(tmp.as_uri())
                pg.evaluate("document.fonts.ready")
                h = pg.evaluate("document.querySelector('.bill').getBoundingClientRect().height / 96")
                # option 1 sits where it does on the poster; a longer bill ends where option 1 ends
                top = mp.BILL_TOP if mp.BILL_TOP + h <= BILL_END + 0.01 else BILL_END - h
                if top >= MIN_TOP or pt <= 70:
                    tmp.write_text(html_for(bill, pt, top))
                    pg.goto(tmp.as_uri())
                    pg.evaluate("document.fonts.ready")
                    break
                pt, top = pt - 5, mp.BILL_TOP
            f = OUT / f"option-{i}.png"
            pg.screenshot(path=str(f), clip={"x": 0, "y": 0, "width": 20.37 * 96, "height": 36 * 96})
            shots.append((label, f, pt))
            print(f"option {i}: {pt} pt, top {top:.2f} in -> {f.name}")
        b.close()
    tmp.unlink()

    # the four side by side, each labelled underneath
    ims = [Image.open(f) for _, f, _ in shots]
    w, h = ims[0].size
    gap, lab_h = 30, 110
    sheet = Image.new("RGB", (len(ims) * w + (len(ims) - 1) * gap, h + lab_h), "white")
    d = ImageDraw.Draw(sheet)
    font_path = HERE.parent / "fonts"
    try:
        from fontTools.ttLib import TTFont
        t = TTFont(str(font_path / "PosterSans-Bold.woff2"))
        t.flavor = None
        t.save("/tmp/_postersans_bold.ttf")
        fnt = ImageFont.truetype("/tmp/_postersans_bold.ttf", 44)
    except Exception:
        fnt = ImageFont.load_default()
    for k, (im, (label, _, pt)) in enumerate(zip(ims, shots)):
        x = k * (w + gap)
        sheet.paste(im, (x, 0))
        d.text((x + 10, h + 18), f"{label} ({pt} pt)", fill="#000000", font=fnt)
    sheet.save(OUT / "options.png")
    print("wrote", (OUT / "options.png").relative_to(HERE))


if __name__ == "__main__":
    main()
