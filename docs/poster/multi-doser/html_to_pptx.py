#!/usr/bin/env python3
"""Make an editable PowerPoint copy of an HTML poster: same size, same places, real text.

    python html_to_pptx.py poster-landscape.html            # -> build/poster-landscape.pptx
    python html_to_pptx.py landscape-c/poster-portrait.html --scale 0.5556 --slide 20x26.6997 \
        --out landscape-c/poster-portrait-hiyer.pptx         # the same, shrunk onto a smaller slide

Chrome lays the poster out (print media, as build.py does); this script reads where everything
ended up and rebuilds it in PowerPoint:
  - filled boxes (backgrounds) become rectangles,
  - text blocks become text boxes, with bold, colour and size kept run by run, and Chrome's line
    breaks (wrapping is off, so a line you lengthen won't wrap: add a line break),
  - pictures become pictures, at the size `object-fit: contain` drew them,
  - QR codes (data-qr) become PNG pictures,
  - a figure with data-video="file.mp4" becomes a movie that plays in the slide show, with the
    print still as its poster frame.
Fonts: Lato (PosterSans is Lato renamed); Office's cloud fonts include Lato, Lato Light and Lato Black.
--scale shrinks (or grows) everything by one factor: places, sizes, type, spacing and lines. --slide sets the slide's
size in inches, with the poster at its top left (default: the poster's size times the scale).

Needs: pip install playwright python-pptx segno pillow, and Chrome (CHROME=/usr/bin/google-chrome).
"""
import argparse
import io
import os
import pathlib
import re
import tempfile
import urllib.parse

import segno
from PIL import Image
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

PX = 914400 / 96  # EMU per CSS px (times --scale)
SCALE = 1.0       # --scale, for type sizes, spacing and line widths given in pt

COLLECT_JS = r"""
() => {
  const page = document.querySelector('.poster-page');
  const P = page.getBoundingClientRect();
  const rect = r => ({x: r.left - P.left, y: r.top - P.top, w: r.width, h: r.height});
  const visible = el => { const cs = getComputedStyle(el); return cs.display !== 'none' && cs.visibility !== 'hidden' && +cs.opacity > 0.01; };
  const isBlock = el => ['block', 'flex', 'grid', 'list-item', 'table', 'table-cell', 'inline-block'].includes(getComputedStyle(el).display);
  const out = [];
  const TEXT_SKIP = 'script, style, svg, img, video, .qr, .qr-todo-skip';

  // Where Chrome wrapped the lines: the offsets in a text node whose character starts a new line, judged against the
  // paragraph's previous visible character (a new line when the two overlap by less than half the smaller's height,
  // so a bigger word on the same line doesn't count). PowerPoint gets these as line breaks, because it knows neither
  // white-space: nowrap nor <wbr>, and would otherwise break "three-powder" or "powder-doser" at the hyphen.
  const rng = document.createRange();
  function wraps(node, para) {
    const s = node.textContent, cuts = [];
    for (let i = 0; i < s.length; i++) {
      if (/\s/.test(s[i])) continue;
      rng.setStart(node, i); rng.setEnd(node, i + 1);
      const r = rng.getBoundingClientRect();
      if (!r.width && !r.height) continue;
      const q = para.last;
      if (q && Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top) < 0.5 * Math.min(q.height, r.height)) cuts.push(i);
      para.last = {top: r.top, bottom: r.bottom, height: r.height};
    }
    return cuts;
  }

  // Collects paragraphs of runs. Returns the paragraph still open at the end; callers push it.
  function runsOf(el, paras, cur) {
    const close = p => { if (p.runs.length && !paras.includes(p)) paras.push(p); };
    for (const n of el.childNodes) {
      if (n.nodeType === 3) {
        const raw = n.textContent;
        if (!raw.replace(/\s+/g, ' ').trim() && !cur.runs.length) continue;
        const cs = getComputedStyle(n.parentElement);
        const style = {size: parseFloat(cs.fontSize) * 0.75, weight: +cs.fontWeight, italic: cs.fontStyle === 'italic',
                       color: cs.color, bg: cs.backgroundColor};
        let a = 0;
        for (const c of [...wraps(n, cur), raw.length]) {
          const t = raw.slice(a, c).replace(/\s+/g, ' ');
          if (t) cur.runs.push({t, ...style});
          if (c < raw.length) cur.runs.push({br: true, wrap: true});
          a = c;
        }
      } else if (n.nodeType === 1) {
        if (n.matches(TEXT_SKIP) || !visible(n)) continue;
        if (n.tagName === 'BR') { cur.runs.push({br: true}); cur.last = null; continue; }
        if (isBlock(n)) {
          close(cur);
          const np = runsOf(n, paras, {align: getComputedStyle(n).textAlign, runs: [], spaceBefore: parseFloat(getComputedStyle(n).marginTop) * 0.75});
          close(np);
          cur = {align: cur.align, runs: [], spaceBefore: 0};
          continue;
        }
        cur = runsOf(n, paras, cur);
      }
    }
    return cur;
  }

  function walk(el, inText) {
    if (!visible(el)) return;
    const cs = getComputedStyle(el);
    const r = rect(el.getBoundingClientRect());
    if (r.w < 1 || r.h < 1) return;
    if (el.matches('.qr')) { out.push({kind: 'qr', ...r, data: el.dataset.qr || ''}); return; }
    if (el.matches('.qr-todo')) {
      out.push({kind: 'box', ...r, fill: 'rgba(0,0,0,0)', line: cs.borderTopColor, lineW: parseFloat(cs.borderTopWidth), dash: true, radius: 0});
    } else if (el !== page && cs.backgroundColor && !/rgba\(0, 0, 0, 0\)|transparent/.test(cs.backgroundColor) && !(el.matches('span, b, strong, i, em, s') && cs.display === 'inline')) {
      out.push({kind: 'box', ...r, fill: cs.backgroundColor, radius: parseFloat(cs.borderTopLeftRadius) || 0,
                shadow: cs.boxShadow && cs.boxShadow !== 'none' ? cs.boxShadow : null});
    }
    // a left rule (the quote's accent bar) becomes a thin box of its own
    const bl = parseFloat(cs.borderLeftWidth) || 0;
    if (bl >= 2 && cs.borderLeftStyle !== 'none' && !el.matches('.qr-todo'))
      out.push({kind: 'box', x: r.x, y: r.y, w: bl, h: r.h, fill: cs.borderLeftColor, radius: 0});
    if (el.tagName === 'IMG') {
      const fit = cs.objectFit; let x = r.x, y = r.y, w = r.w, h = r.h;
      if ((fit === 'contain' || fit === 'scale-down') && el.naturalWidth) {
        const s = Math.min(r.w / el.naturalWidth, r.h / el.naturalHeight);
        w = el.naturalWidth * s; h = el.naturalHeight * s; x = r.x + (r.w - w) / 2; y = r.y + (r.h - h) / 2;
      }
      const fig = el.closest('[data-video]');
      out.push({kind: fig ? 'video' : 'img', x, y, w, h, src: el.currentSrc || el.src, video: fig ? new URL(fig.dataset.video, location.href).href : null,
                alt: el.alt || ''});
      return;
    }
    if (el.matches('svg, video, script, style')) return;
    // a text block: has its own text, directly or through inline children
    const own = [...el.childNodes].some(n => (n.nodeType === 3 && n.textContent.trim()) ||
                 (n.nodeType === 1 && !isBlock(n) && n.tagName !== 'BR' && !n.matches(TEXT_SKIP) && n.textContent.trim()));
    if (own && !inText) {
      const paras = []; const last = runsOf(el, paras, {align: cs.textAlign, runs: [], spaceBefore: 0});
      if (last.runs.length && !paras.includes(last)) paras.push(last);
      const range = document.createRange(); range.selectNodeContents(el);
      const tr = rect(range.getBoundingClientRect());
      out.push({kind: 'text', x: tr.x, y: tr.y, w: Math.max(tr.w, 4), h: tr.h, lineHeight: parseFloat(cs.lineHeight) / parseFloat(cs.fontSize) || 1.2, paras});
      return;
    }
    for (const c of el.children) walk(c, inText);
  }
  walk(page, false);
  return {w: P.width, h: P.height, bg: getComputedStyle(page).backgroundColor, items: out};
}
"""


def rgba(s):
    m = re.match(r"rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)", s or "")
    if not m:
        return (0, 0, 0), 1.0
    return tuple(int(float(m.group(i))) for i in (1, 2, 3)), float(m.group(4)) if m.group(4) else 1.0


def outer_shadow(shp, css):
    """Give a shape the CSS box-shadow css (Chrome's computed form, "rgba(0, 0, 0, 0.25) 8.5px 8.5px 76px 0px"; the
    first shadow if there are several) as a PowerPoint outer shadow: the blur radius as blurRad, the offset as a
    distance and a direction, the colour and its alpha. The first powder-doser poster's cards had that shadow in
    PowerPoint (original/poster.pptx: blurRad 723900 EMU, dist 114300, dir 2700000, black at 10 %), and
    original/pptx_to_html.py turned it into the box-shadow these posters use the same way round. Returns False (and
    adds nothing) for an inset shadow or one it can't read."""
    import math
    from lxml import etree
    first = re.split(r",(?![^()]*\))", css)[0]
    if "inset" in first:
        return False
    col = re.search(r"rgba?\([^)]*\)", first)
    nums = [float(v) for v in re.findall(r"(-?[\d.]+)px", re.sub(r"rgba?\([^)]*\)", "", first))]
    if len(nums) < 2:
        return False
    dx, dy, blur = nums[0], nums[1], nums[2] if len(nums) > 2 else 0.0
    (r, g, b), alpha = rgba(col.group(0)) if col else ((0, 0, 0), 1.0)
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    shp.shadow.inherit = False                       # adds an empty <a:effectLst/> in its place in spPr
    eff = shp._element.spPr.find(A + "effectLst")
    sh = etree.SubElement(eff, A + "outerShdw")
    sh.set("blurRad", str(int(round(blur * PX))))
    sh.set("dist", str(int(round(math.hypot(dx, dy) * PX))))
    sh.set("dir", str(int(round(math.degrees(math.atan2(dy, dx)) % 360 * 60000))))
    sh.set("algn", "tl")
    sh.set("rotWithShape", "0")
    clr = etree.SubElement(sh, A + "srgbClr")
    clr.set("val", "%02X%02X%02X" % (r, g, b))
    etree.SubElement(clr, A + "alpha").set("val", str(int(round(alpha * 100000))))
    return True


def local_path(url, base):
    if url.startswith("file://"):
        return urllib.parse.unquote(urllib.parse.urlparse(url).path)
    return str((base / url).resolve())


FACE = {900: "Lato Black", 800: "Lato Black", 700: "Lato", 600: "Lato", 300: "Lato Light"}


def add_text(slide, it):
    pad = 0.03 * it["w"]  # a little slack, in case PowerPoint's Lato sets a line a hair wider than Chrome's
    tb = slide.shapes.add_textbox(Emu(int(it["x"] * PX)), Emu(int(it["y"] * PX)), Emu(int((it["w"] + pad) * PX)), Emu(int(it["h"] * PX)))
    tf = tb.text_frame
    tf.word_wrap = False  # the lines are Chrome's (COLLECT_JS puts a line break wherever it wrapped): no re-wrapping
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    first = True
    for para in it["paras"]:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = {"center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT, "justify": PP_ALIGN.JUSTIFY}.get(para.get("align"), PP_ALIGN.LEFT)
        p.line_spacing = round(it.get("lineHeight", 1.2) / 1.2, 2)
        if para.get("spaceBefore"):
            p.space_before = Pt(para["spaceBefore"] * SCALE)
        runs = para["runs"]
        # trim leading/trailing spaces of the paragraph
        while runs and not runs[0].get("br") and not runs[0]["t"].strip():
            runs = runs[1:]
        for i, r in enumerate(runs):
            if r.get("br"):
                p.add_line_break() if hasattr(p, "add_line_break") else None
                continue
            t = r["t"]
            if i == 0 or runs[i - 1].get("br"):        # the space Chrome dropped at each line's start and end
                t = t.lstrip()
            if i == len(runs) - 1 or runs[i + 1].get("br"):
                t = t.rstrip()
            if not t:
                continue
            run = p.add_run()
            run.text = t
            f = run.font
            f.size = Pt(round(r["size"] * SCALE, 1))
            w = r["weight"]
            f.name = FACE.get(w, "Lato")
            f.bold = w in (600, 700)
            f.italic = r["italic"]
            (cr, cg, cb), _ = rgba(r["color"])
            f.color.rgb = RGBColor(cr, cg, cb)
            (br, bg_, bb), ba = rgba(r.get("bg"))
            if ba > 0.05:  # highlighted words
                rPr = run._r.get_or_add_rPr()
                from lxml import etree
                hl = etree.SubElement(rPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}highlight")
                clr = etree.SubElement(hl, "{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr")
                clr.set("val", "%02X%02X%02X" % (br, bg_, bb))
    return tb


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--out", help="output .pptx (default: build/<name>.pptx)")
    ap.add_argument("--no-video", action="store_true", help="keep the stills only")
    ap.add_argument("--scale", type=float, default=1.0, help="scale everything by this factor (e.g. 0.5556)")
    ap.add_argument("--slide", help="slide size in inches, WxH (default: the poster's size times --scale)")
    a = ap.parse_args()
    global PX, SCALE
    PX, SCALE = 914400 / 96 * a.scale, a.scale
    src = pathlib.Path(a.html).resolve()
    out = pathlib.Path(a.out).resolve() if a.out else src.parent / "build" / (src.stem + ".pptx")
    out.parent.mkdir(parents=True, exist_ok=True)

    chrome = os.environ.get("CHROME") or next((c for c in ["/usr/bin/google-chrome", "/usr/bin/chromium"] if os.path.exists(c)), None)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome) if chrome else p.chromium.launch()
        page = b.new_page()
        page.add_init_script("window.__POSTER_BUILD__ = true")
        page.emulate_media(media="print")
        page.goto(src.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready.then(() => true)")
        box = page.locator(".poster-page").bounding_box()
        page.set_viewport_size({"width": int(box["width"]) + 1, "height": int(box["height"]) + 1})
        data = page.evaluate(COLLECT_JS)
        b.close()

    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(int(data["w"] * PX)), Emu(int(data["h"] * PX))
    if a.slide:
        sw, sh = (float(v) for v in a.slide.lower().split("x"))
        prs.slide_width, prs.slide_height = Emu(round(sw * 914400)), Emu(round(sh * 914400))
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    (r, g, bl), _ = rgba(data["bg"])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(r, g, bl)
    tmp = pathlib.Path(tempfile.mkdtemp())
    n = {"box": 0, "text": 0, "img": 0, "video": 0, "qr": 0}
    for it in data["items"]:
        x, y, w, h = (Emu(int(it[k] * PX)) for k in ("x", "y", "w", "h"))
        k = it["kind"]
        if k == "box":
            (cr, cg, cb), alpha = rgba(it["fill"])
            shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if it.get("radius") else MSO_SHAPE.RECTANGLE, x, y, w, h)
            if it.get("radius"):
                shp.adjustments[0] = min(0.5, it["radius"] / max(1, min(it["w"], it["h"])))
            if alpha < 0.05:
                shp.fill.background()
            else:
                shp.fill.solid()
                shp.fill.fore_color.rgb = RGBColor(cr, cg, cb)
            if it.get("line"):
                (lr, lg, lb), _ = rgba(it["line"])
                shp.line.color.rgb = RGBColor(lr, lg, lb)
                shp.line.width = Emu(int(it.get("lineW", 2) * PX))
                if it.get("dash"):
                    from pptx.enum.dml import MSO_LINE
                    shp.line.dash_style = MSO_LINE.DASH
            else:
                shp.line.fill.background()
            # the box-shadow as a PowerPoint shadow (until 11 Dec 2026 a thin light grey outline stood in for it);
            # anything else gets no shadow, rather than the theme's
            if not (it.get("shadow") and outer_shadow(shp, it["shadow"])):
                shp.shadow.inherit = False
            # and no reference to the theme's effects either, as on the first poster's shapes (effectRef idx 0):
            # PowerPoint lets the empty effect list above override the theme's shadow, but LibreOffice drew it anyway,
            # a small dark shadow under the prompt bubbles
            ref = shp._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}effectRef")
            if ref is not None:
                ref.set("idx", "0")
            shp.text_frame.text = ""
        elif k == "text":
            add_text(slide, it)
        elif k in ("img", "video"):
            path = local_path(it["src"], src.parent)
            if path.lower().endswith(".svg"):
                # PowerPoint gets the PNG that sits next to an SVG (panels/out/ has both); skip it otherwise
                png = path[:-4] + ".png"
                if not os.path.exists(png):
                    continue
                path = png
            vpath = local_path(it["video"], src.parent) if it.get("video") else None
            if k == "video" and not a.no_video and vpath and os.path.exists(vpath):
                slide.shapes.add_movie(vpath, x, y, w, h, poster_frame_image=path, mime_type="video/mp4")
            else:
                slide.shapes.add_picture(path, x, y, w, h)
        elif k == "qr":
            if not it["data"]:
                continue
            png = tmp / f"qr{n['qr']}.png"
            segno.make(it["data"], error="m").save(str(png), scale=20, border=4)
            side = min(it["w"], it["h"])
            slide.shapes.add_picture(str(png), x, y, Emu(int(side * PX)), Emu(int(side * PX)))
        n[k] = n.get(k, 0) + 1
    prs.save(out)
    print(f"{prs.slide_width / 914400:.2f} x {prs.slide_height / 914400:.2f} in (scale {SCALE:g}): "
          + ", ".join(f"{v} {k}" for k, v in n.items()) + f" -> {out}")


if __name__ == "__main__":
    main()
