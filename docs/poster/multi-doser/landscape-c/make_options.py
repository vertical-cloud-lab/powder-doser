"""Options for poster C at HIYER's size (PR 227, Ethan, 10 Dec 2026): the cost figure, the pictograph and the flow
between the four panels. Each option is poster-4x3.html with one or two things changed, built and fitted to HIYER's
slide like the poster itself.

    python make_options.py                  # writes poster-4x3-<option>.html here
    python make_options.py --build          # and builds each: options/<option>/poster-hiyer.pdf, .png, .pptx
    python make_options.py --build flow-words flow-arrows     # only these
    python make_options.py --sheets         # the side-by-side sheets options/cost.png, pictograph.png, flow.png
    python make_options.py --build --pptx flow-words-arrows    # keep that option's PowerPoint copy too

The poster itself (poster-hiyer.*) has none of these changes beyond the ones on it; see options/README.md.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_poster as mp  # noqa: E402

# the chain heading as it was on 10 Dec 2026, when these options were made (it says "a powder dispensing solution" since 11 Dec)
LINK_CHAIN = ("So we prototyped a doser with an AI agent:", "each prompt in plain words became CAD",
              "and each result set up the next prompt")
LINK_HW = ("Our design: three augers share", mp.H_HW[1], mp.H_HW[2])

OPTIONS = {   # name -> (what it shows, settings on make_poster)
    "cost-a": ("Cost figure a: the Quantos, the Autotrickler and its jammed tube", dict(COST_IMG="../panels/out/cost_focus_a.svg")),
    "cost-c": ("Cost figure c: the Quantos and the Autotrickler alone; the jamming in words", dict(COST_IMG="../panels/out/cost_focus_c.svg")),
    "cost-d": ("Cost figure d: the CHRONECT XPR ($300k) in place of the Quantos", dict(COST_IMG="../panels/out/cost_focus_d.svg")),
    "cost-full": ("The first poster's whole cost figure (poster C until 10 Dec 2026)", dict(COST_IMG="../figures/bottleneck_panel.png")),
    "flow-words": ("Flow 1: linking words in two headings (So we prototyped…, Our design:)",
                   dict(H_CHAIN=LINK_CHAIN, H_HW=LINK_HW)),
    "flow-arrows": ("Flow 2: plum arrows from heading to heading", dict(FLOW=("arrows",))),
    "flow-questions": ("Flow 3: a question over each heading", dict(FLOW=("kickers",))),
    "flow-words-arrows": ("Flow 1 + 2: linking words and arrows", dict(H_CHAIN=LINK_CHAIN, H_HW=LINK_HW, FLOW=("arrows",))),
    "picto-clocks": ("Pictograph option: two 24-hour clocks", dict(P0_SVG="../panels/out/p0c_clocks.svg")),
    "picto-mass": ("Pictograph option: powder added over a day and a night", dict(P0_SVG="../panels/out/p0c_mass.svg")),
    "picto-simple": ("Pictograph option: the strips, bigger and simpler", dict(P0_SVG="../panels/out/p0c_simple.svg")),
}


def write(name: str) -> Path:
    title, over = OPTIONS[name]
    saved = {k: getattr(mp, k) for k in over}
    for k, v in over.items():
        setattr(mp, k, v)
    try:
        if "P0_SVG" in over:     # the pictograph's height comes from its page; point p0_size at the option's
            stem = Path(over["P0_SVG"]).stem
            mp.p0_size = (lambda st: lambda: _size(st))(stem)
        html = mp.page(mp.poster_landscape_43(), round(mp.W43, 4), 36, f"Poster C option: {title}")
    finally:
        for k, v in saved.items():
            setattr(mp, k, v)
        mp.p0_size = _P0_SIZE
    out = HERE / f"poster-4x3-{name}.html"
    out.write_text(html)
    return out


def _size(stem):
    import re
    m = re.search(r'data-w="([\d.]+)" data-h="([\d.]+)"', (HERE.parent / "panels" / f"{stem}.html").read_text())
    return float(m.group(1)), float(m.group(2))


_P0_SIZE = mp.p0_size


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = args or list(OPTIONS)
    for n in names:
        print("wrote", write(n).name)
    mp.render_overlays()
    if "--build" in sys.argv:
        for n in names:
            subprocess.run([sys.executable, str(HERE / "build.py"), f"poster-4x3-{n}.html"], check=True)
            subprocess.run([sys.executable, str(HERE / "fit_hiyer.py"), "--src", f"poster-4x3-{n}",
                            "--out", f"options/{n}/poster-hiyer"], check=True)
            for ext in ("pdf", "png"):      # the 48 x 36 in source isn't kept, as for the poster
                (HERE / f"poster-4x3-{n}.{ext}").unlink(missing_ok=True)
            # kept: the PNG of every option, and the PDF of the flow options (whole posters, ready to print); the
            # PowerPoint copies aren't kept (3.5 MB each): --build <option> makes them again
            if "--pptx" not in sys.argv:
                (HERE / "options" / n / "poster-hiyer.pptx").unlink(missing_ok=True)
            if not n.startswith("flow"):
                (HERE / "options" / n / "poster-hiyer.pdf").unlink(missing_ok=True)
    if "--sheets" in sys.argv:
        sheets()


def sheets() -> None:
    """Side-by-side sheets of the options, cut from the 2400 px renders at HIYER's size (options/*.png)."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/tmp/postersans-ttf/PosterSans-Bold.ttf", 40)
    k = 2400 / mp.W43                                         # px per inch of the 48.06 x 36 in layout

    def cut(png, box):
        im = Image.open(png).convert("RGB")
        return im.crop(tuple(round(v * k) for v in box))

    def sheet(items, box, out, cols, scale=1.0):
        tiles = []
        for label, png in items:
            c = cut(png, box)
            if scale != 1.0:
                c = c.resize((round(c.width * scale), round(c.height * scale)), Image.LANCZOS)
            t = Image.new("RGB", (c.width, c.height + 64), "#ffffff")
            t.paste(c, (0, 64))
            ImageDraw.Draw(t).text((8, 10), label, fill="#191919", font=font)
            tiles.append(t)
        w, h = tiles[0].size
        rows = (len(tiles) + cols - 1) // cols
        sh = Image.new("RGB", (cols * w + (cols - 1) * 24, rows * h + (rows - 1) * 24), "#9a9a9a")
        for i, t in enumerate(tiles):
            sh.paste(t, ((i % cols) * (w + 24), (i // cols) * (h + 24)))
        sh.save(HERE / "options" / out, optimize=True)
        print("wrote options/" + out, sh.size)

    poster = HERE / "poster-hiyer.png"
    opt = lambda n: HERE / "options" / n / "poster-hiyer.png"
    sheet([("On the poster now (b)", poster), ("a", opt("cost-a")), ("c", opt("cost-c")), ("d", opt("cost-d")),
           ("Before: the first poster's whole figure", opt("cost-full"))],
          (32.9, 1.8, 46.75, 13.0), "cost.png", 3)
    sheet([("On the poster now", poster), ("Clocks", opt("picto-clocks")), ("Powder added", opt("picto-mass")),
           ("Simpler strips", opt("picto-simple"))], (0, 0, 18.0, 36.0), "pictograph.png", 4, 0.75)
    sheet([("On the poster now", poster), ("1. Linking words", opt("flow-words")), ("2. Arrows", opt("flow-arrows")),
           ("3. A question over each heading", opt("flow-questions")), ("1 + 2. Words and arrows", opt("flow-words-arrows"))],
          (18.0, 0, mp.W43, 30.0), "flow.png", 3, 0.7)


if __name__ == "__main__":
    main()
