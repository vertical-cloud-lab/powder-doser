"""Render the poster panels to PDF and PNG, and check them against the poster rules.

    pip install playwright pillow            # uses the system Chrome; or `playwright install chromium`
    python build_panels.py                   # every p*.html, grid*.html and poster*.html here
    python build_panels.py p1_bottleneck.html --dpi 200

Each HTML file sets its print size on <body data-w="14.97" data-h="12.59"> (inches).
Output goes to out/<name>.pdf, out/<name>.png and out/<name>.svg (one file with its fonts and pictures
inside, for <img> in the poster and for Illustrator or Inkscape), and out/check.txt gets:

- the smallest text at print size (rule: >= 28 pt; grey source lines may go to 24 pt),
- text that runs off the page or closer than 0.25 in to its edge,
- pairs of text boxes that overlap,
- the font families actually used (rule: one family).

Exit status is 1 if any text is under 24 pt, off the page or overlapping.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
BUILD = HERE / "out"                   # committed: PDF, PNG and standalone SVG of every panel
SCRATCH = HERE / "build"               # git-ignored: the measured text runs
FONT_DIR = HERE.parent / "fonts"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")

# Runs in the page: every text run with its size in pt at print size and its box in inches.
MEASURE_JS = r"""
() => {
  const PX_PER_IN = 96;
  const out = [];
  const seen = new Set();
  const leaves = [];
  // SVG: <text> and <tspan> that hold their own characters
  document.querySelectorAll('svg text, svg tspan').forEach(el => {
    const own = Array.from(el.childNodes).some(n => n.nodeType === 3 && n.textContent.trim());
    if (own) leaves.push(el);
  });
  // HTML elements with their own text
  document.querySelectorAll('body *:not(svg):not(svg *)').forEach(el => {
    const own = Array.from(el.childNodes).some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && getComputedStyle(el).display !== 'none') leaves.push(el);
  });
  for (const el of leaves) {
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
    let px = parseFloat(cs.fontSize);
    if (el instanceof SVGElement) {
      const m = el.getScreenCTM();
      px = px * Math.sqrt(m.a * m.a + m.b * m.b);
    }
    // only the element's own text nodes, measured with a Range so nested runs aren't double-counted
    const r = document.createRange();
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, text = '';
    el.childNodes.forEach(n => {
      if (n.nodeType !== 3 || !n.textContent.trim()) return;
      r.selectNodeContents(n);
      for (const b of r.getClientRects()) {
        if (b.width === 0 && b.height === 0) continue;
        x0 = Math.min(x0, b.left); y0 = Math.min(y0, b.top);
        x1 = Math.max(x1, b.right); y1 = Math.max(y1, b.bottom);
      }
      text += n.textContent;
    });
    if (x1 < x0) continue;
    out.push({
      text: text.trim().slice(0, 60), pt: px * 0.75,
      family: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(),
      cls: (el.getAttribute('class') || ''),
      fine: el.closest('.src, .fine') !== null,
      x0: x0 / PX_PER_IN, y0: y0 / PX_PER_IN, x1: x1 / PX_PER_IN, y1: y1 / PX_PER_IN,
    });
  }
  return out;
}
"""


def standalone_svg(svg: str, base: Path) -> str:
    """The panel's <svg> as a file of its own: panels.css and the fonts it uses inlined, pictures as data URIs."""
    import base64
    import re
    css = (HERE / "panels.css").read_text()

    import html as _html
    chars = set(_html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", " ", svg, flags=re.S))))
    chars |= set("0123456789 ")

    def font(m):
        """Each face subset to the characters this panel uses, so a standalone SVG stays small."""
        import io
        from fontTools import subset
        f = FONT_DIR / Path(m.group(1)).name
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["*"]
        ft = subset.load_font(str(f), opts)
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars)))
        sub.subset(ft)
        buf = io.BytesIO()
        subset.save_font(ft, buf, opts)
        return 'url("data:font/woff2;base64,' + base64.b64encode(buf.getvalue()).decode() + '")'
    # keep only the faces a panel can use (300 Light is never used)
    css = re.sub(r'@font-face \{[^}]*Light[^}]*\}\n', "", css)
    css = re.sub(r'url\("(\.\./fonts/[^"]+)"\)', font, css)

    def pic(m):
        f = (base / m.group(1)).resolve()
        mime = "image/jpeg" if f.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        return 'href="data:' + mime + ';base64,' + base64.b64encode(f.read_bytes()).decode() + '"'
    svg = re.sub(r'href="((?:assets|\.\./)[^"]+)"', pic, svg)
    head, rest = svg.split(">", 1)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n' + head + '>\n<style>\n' + css + '\n</style>' + rest + "\n")


def overlaps(a, b, tol=0.02):
    return (min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]) > tol and
            min(a["y1"], b["y1"]) - max(a["y0"], b["y0"]) > tol)


def build(page, path: Path, dpi: int, report: list[str]) -> bool:
    url = path.resolve().as_uri()
    page.goto(url)
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    w = float(page.evaluate("document.body.dataset.w"))
    h = float(page.evaluate("document.body.dataset.h"))
    BUILD.mkdir(exist_ok=True)
    stem = path.stem
    page.set_viewport_size({"width": round(w * 96), "height": round(h * 96)})
    page.emulate_media(media="print")
    page.pdf(path=str(BUILD / f"{stem}.pdf"), width=f"{w}in", height=f"{h}in",
             print_background=True, prefer_css_page_size=True)
    runs = page.evaluate(MEASURE_JS)
    page.emulate_media(media="screen")
    # PNG at the requested dpi
    page.evaluate("document.body.classList.add('png')")
    shot = page.screenshot(full_page=False, clip={"x": 0, "y": 0, "width": w * 96, "height": h * 96},
                           scale="device")
    (BUILD / f"{stem}.png").write_bytes(shot)

    svg = page.evaluate("(() => { const s = document.querySelector('svg.art'); return s ? s.outerHTML : null; })()")
    if svg:
        (BUILD / f"{stem}.svg").write_text(standalone_svg(svg, path.parent))

    ok = True
    lines = [f"## {path.name}  ({w:.2f} x {h:.2f} in, {len(runs)} text runs)"]
    if runs:
        small = sorted(runs, key=lambda r: r["pt"])
        lines.append(f"smallest text: {small[0]['pt']:.1f} pt ({small[0]['text']!r})")
        for r in small:
            limit = 24 if r["fine"] else 28
            if r["pt"] < limit - 0.05:
                lines.append(f"  {'ERROR' if r['pt'] < 23.95 else 'WARN'} {r['pt']:.1f} pt < {limit}: {r['text']!r}")
                if r["pt"] < 23.95:
                    ok = False
        fams = sorted({r["family"] for r in runs})
        lines.append(f"font families: {', '.join(fams)}" + ("" if len(fams) == 1 else "   WARN: more than one"))
        edge = 0.25
        for r in runs:
            if r["x0"] < -0.01 or r["y0"] < -0.01 or r["x1"] > w + 0.01 or r["y1"] > h + 0.01:
                lines.append(f"  ERROR off the page: {r['text']!r} ({r['x0']:.2f},{r['y0']:.2f})-({r['x1']:.2f},{r['y1']:.2f})")
                ok = False
            elif r["x0"] < edge or r["y0"] < edge or r["x1"] > w - edge or r["y1"] > h - edge:
                lines.append(f"  WARN within {edge} in of the edge: {r['text']!r}")
        for i in range(len(runs)):
            for j in range(i + 1, len(runs)):
                if overlaps(runs[i], runs[j]):
                    lines.append(f"  ERROR overlap: {runs[i]['text']!r} / {runs[j]['text']!r}")
                    ok = False
        SCRATCH.mkdir(exist_ok=True)
        (SCRATCH / f"{stem}.text.json").write_text(json.dumps(runs, indent=1) + "\n")
    report.extend(lines + [""])
    print("\n".join(lines), flush=True)
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--dpi", type=int, default=150)
    a = ap.parse_args()
    files = [HERE / f for f in a.files] if a.files else sorted(
        [p for pat in ("p*.html", "grid*.html", "poster*.html") for p in HERE.glob(pat)])
    report: list[str] = []
    ok = True
    with sync_playwright() as p:
        kw = {"executable_path": CHROME} if Path(CHROME).exists() else {}
        browser = p.chromium.launch(args=["--no-sandbox", "--allow-file-access-from-files"], **kw)
        ctx = browser.new_context(device_scale_factor=a.dpi / 96)
        page = ctx.new_page()
        for f in files:
            ok &= build(page, f, a.dpi, report)
        browser.close()
    (BUILD / ("check.txt" if not a.files else "check-partial.txt")).write_text("\n".join(report) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
