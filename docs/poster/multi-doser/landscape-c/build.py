"""Render a poster's HTML to PDF and PNG, and check it. The page size comes from the HTML (.poster-page).

    python build.py [poster.html | poster-portrait.html] [--png-width 2400]

Checks, printed and saved to build/check-<name>.txt: the smallest live text in pt (rule: 28 pt), text boxes that
overflow their width or run off the page, and the fonts in use. Text inside pictures is checked when the
pictures are made (../panels/build_panels.py). Needs playwright and Chrome (CHROME=/usr/bin/google-chrome).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")

MEASURE = r"""
() => {
  const page = document.querySelector('.poster-page');
  const P = page.getBoundingClientRect();
  const out = [], over = [];
  const walker = document.createTreeWalker(page, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const t = n.textContent.trim();
    if (!t) continue;
    const el = n.parentElement;
    if (el.closest('svg')) continue;
    const cs = getComputedStyle(el);
    const r = document.createRange(); r.selectNodeContents(n);
    const b = r.getBoundingClientRect();
    out.push({t: t.slice(0, 60), pt: parseFloat(cs.fontSize) * 72 / 96, fam: cs.fontFamily.split(',')[0],
              x: (b.left - P.left) / 96, y: (b.top - P.top) / 96, w: b.width / 96, h: b.height / 96});
  }
  for (const el of page.querySelectorAll('.hd, .prompt, .lab, .price, .url, .name, .affil, .title, .bill, .status, figcaption')) {
    if (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1)
      over.push({cls: el.className, t: el.textContent.trim().slice(0, 50), sw: el.scrollWidth / 96, cw: el.clientWidth / 96,
                 sh: el.scrollHeight / 96, ch: el.clientHeight / 96});
  }
  return {runs: out, over, W: P.width / 96, H: P.height / 96};
}
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("html", nargs="?", default="poster.html")
    ap.add_argument("--png-width", type=int, default=2400)
    a = ap.parse_args()
    src = (HERE / a.html).resolve()
    stem = src.stem
    (HERE / "build").mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1200, "height": 800})
        pg.emulate_media(media="print")
        pg.goto(src.as_uri(), wait_until="networkidle")
        box = pg.locator(".poster-page").bounding_box()
        W, H = round(box["width"] / 96, 3), round(box["height"] / 96, 3)
        pg.set_viewport_size({"width": round(W * 96), "height": round(H * 96)})
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        m = pg.evaluate(MEASURE)
        pg.pdf(path=str(HERE / f"{stem}.pdf"), width=f"{W}in", height=f"{H}in", print_background=True, prefer_css_page_size=True)
        scale = a.png_width / (W * 96)
        pg2 = b.new_page(viewport={"width": round(W * 96), "height": round(H * 96)}, device_scale_factor=scale)
        pg2.emulate_media(media="print")
        pg2.goto(src.as_uri(), wait_until="networkidle")
        pg2.evaluate("document.fonts.ready")
        pg2.wait_for_timeout(500)
        pg2.locator(".poster-page").screenshot(path=str(HERE / f"{stem}.png"))
        b.close()
    runs = m["runs"]
    lines = []
    small = sorted(runs, key=lambda r: r["pt"])[:5]
    lines.append(f"{stem}: {m['W']:g} x {m['H']:g} in")
    lines.append(f"smallest live text: {small[0]['pt']:.1f} pt ({small[0]['t']!r})")
    for r in runs:
        if r["pt"] < 28:
            lines.append(f"  ERROR {r['pt']:.1f} pt < 28: {r['t']!r}")
        if r["x"] < 0 or r["y"] < 0 or r["x"] + r["w"] > m["W"] + 0.01 or r["y"] + r["h"] > m["H"] + 0.01:
            lines.append(f"  ERROR off the page: {r['t']!r}")
    for o in m["over"]:
        lines.append(f"  WARN overflow {o['cls']}: {o['t']!r} scroll {o['sw']:.2f}x{o['sh']:.2f} in box {o['cw']:.2f}x{o['ch']:.2f}")
    lines.append("fonts: " + ", ".join(sorted({r['fam'] for r in runs})))
    report = "\n".join(lines)
    (HERE / "build" / f"check-{stem}.txt").write_text(report + "\n")
    (HERE / "build" / f"runs-{stem}.json").write_text(json.dumps(runs, indent=1))
    print(report)


if __name__ == "__main__":
    main()
