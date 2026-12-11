"""Small helpers for writing the panels' SVG by hand, in pt (1 SVG unit = 1 pt at print size)."""
from __future__ import annotations

import html
import re

PT_PER_IN = 72.0


def esc(s: str) -> str:
    """Escape text for SVG, with typographic apostrophes (Philip’s, not Philip's)."""
    return html.escape(s.replace("'", "\u2019"), quote=False)


def rich(x: float, y: float, s: str, cls: str = "lab", anchor: str = "start", extra: str = "",
         line_h: float | None = None) -> str:
    """Text with **bold**, {grey} and [[highlight-free accent]] runs; '\n' starts a new line.

    Lines are broken by hand, as Doumont recommends, so the SVG never wraps on its own.
    """
    size = {"h": 46, "q": 40, "lab": 32, "labb": 32, "big": 64, "num": 40, "src": 24}.get(cls.split()[0], 32)
    lh = line_h or size * 1.22
    out = [f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}" {extra}>']
    for i, line in enumerate(s.split("\n")):
        first = True
        for tok in re.split(r"(\*\*.+?\*\*|\{.+?\})", line):
            if not tok:
                continue
            attrs = ""
            if tok.startswith("**"):
                tok, attrs = tok[2:-2], ' font-weight="700"'
            elif tok.startswith("{"):
                tok, attrs = tok[1:-1], ' class="g"'
            pos = f' x="{x:.1f}" dy="{0 if i == 0 else lh:.1f}"' if first else ""
            out.append(f"<tspan{pos}{attrs}>{esc(tok)}</tspan>")
            first = False
    out.append("</text>")
    return "".join(out)


def page(title: str, w_in: float, h_in: float, body: str, bg: str = "var(--paper)", extra_css: str = "") -> str:
    """One panel: an HTML page whose only content is an SVG of w_in x h_in inches."""
    W, H = w_in * PT_PER_IN, h_in * PT_PER_IN
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<link rel="stylesheet" href="panels.css">
<style>
@page {{ size: {w_in:.3f}in {h_in:.3f}in; margin: 0; }}
{extra_css}
</style>
</head>
<body data-w="{w_in:.3f}" data-h="{h_in:.3f}">
<svg class="art" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" width="{w_in:.3f}in" height="{h_in:.3f}in" role="img" aria-label="{esc(title)}">
<rect width="{W:.1f}" height="{H:.1f}" fill="{bg}"/>
{body}
</svg>
</body>
</html>
"""


def zigzag_right(x: float, y: float, w: float, h: float, tooth: float = 8.0) -> str:
    """A receipt: a rectangle whose right end is torn (zig-zag)."""
    n = max(2, int(round(h / tooth)))
    step = h / n
    pts = [(x, y), (x + w, y)]
    for i in range(n):
        pts.append((x + w + (tooth * 0.6 if i % 2 == 0 else 0), y + step * (i + 0.5)))
        pts.append((x + w, y + step * (i + 1)))
    pts.append((x, y + h))
    return "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + " Z"


# ---------------------------------------------------------------- measuring text with the poster's own font
_FONT_DIR = __import__("pathlib").Path(__file__).resolve().parent.parent / "fonts"
_CACHE = __import__("pathlib").Path("/tmp/postersans-ttf")
_FONTS: dict = {}
_WEIGHTS = {300: "Light", 400: "Regular", 700: "Bold", 900: "Black"}


def _font(weight: int = 400):
    """PosterSans (Lato) at 1000 units, for measuring. The woff2 files are converted to TTF once."""
    if weight not in _FONTS:
        from fontTools.ttLib import TTFont
        from PIL import ImageFont
        name = _WEIGHTS[weight]
        ttf = _CACHE / f"PosterSans-{name}.ttf"
        if not ttf.exists():
            _CACHE.mkdir(exist_ok=True)
            f = TTFont(str(_FONT_DIR / f"PosterSans-{name}.woff2"))
            f.flavor = None
            f.save(str(ttf))
        _FONTS[weight] = ImageFont.truetype(str(ttf), 1000)
    return _FONTS[weight]


def text_width(s: str, size: float, weight: int = 400) -> float:
    """Width of s in pt at `size` pt, as esc() will print it (typographic apostrophes)."""
    return _font(weight).getlength(s.replace("'", "\u2019")) * size / 1000.0


def runs(x: float, y: float, parts: list, size: float = 32, hl: str = "#fff1a8", pad: float = 4.0) -> str:
    """One line of text made of runs, each (text, style) with style a set of words from
    {'b' bold, 'g' grey, 'hl' highlighter, 'mention' GitHub @-mention, 'w' white}. Runs are placed at
    measured x positions, so highlights fit their words exactly."""
    out_bg, out_fg = [], []
    cx = x
    for text, style in parts:
        st = set(style.split()) if isinstance(style, str) else set(style)
        weight = 700 if ("b" in st or "mention" in st) else 400
        w = text_width(text, size, weight)
        if "hl" in st and text.strip():
            lead = len(text) - len(text.lstrip())
            trail = len(text) - len(text.rstrip())
            x0 = cx + text_width(text[:lead], size, weight)
            x1 = cx + w - text_width(text[len(text) - trail:], size, weight) if trail else cx + w
            out_bg.append(f'<rect x="{x0 - pad:.1f}" y="{y - size * 0.82:.1f}" width="{x1 - x0 + 2 * pad:.1f}" '
                          f'height="{size * 1.08:.1f}" fill="{hl}"/>')
        if "mention" in st:
            out_bg.append(f'<rect x="{cx - pad:.1f}" y="{y - size * 0.82:.1f}" width="{w + 2 * pad:.1f}" '
                          f'height="{size * 1.08:.1f}" rx="6" fill="#e3ecfb"/>')
        fill = "#1f56c2" if "mention" in st else ("#666666" if "g" in st else ("#ffffff" if "w" in st else "#191919"))
        out_fg.append(f'<text x="{cx:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
                      f'style="fill:{fill};white-space:pre">{esc(text)}</text>')
        cx += w
    return "".join(out_bg + out_fg)


def wrap(s: str, size: float, width: float, weight: int = 400) -> str:
    """Break s into lines no wider than `width` pt at `size` pt (for fine print; headings are broken by hand)."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = (cur + " " + word).strip()
        if cur and text_width(trial, size, weight) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return "\n".join(lines)
