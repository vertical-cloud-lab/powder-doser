#!/usr/bin/env python3
"""Turn one PowerPoint slide into an HTML page that looks the same, and a one-slide PPTX copy.

    python pptx_to_html.py powder-doser-betterposter.pptx --slide 1 --out .

writes   poster.html      every shape absolutely positioned in inches, text as real text
         assets/          the slide's pictures (SVG where PowerPoint kept one, crops applied in CSS)
         poster.pptx      the same slide alone, so the copy can be edited in PowerPoint

Covers what the lab's poster uses: text boxes (runs, colours, weights, line breaks, insets,
anchoring), rectangles with fills and soft shadows, pictures with crops, groups, connector lines
and the "Not allowed" and L-shape presets. Ink strokes (78 dots of 0.02 in on the poster) are
skipped. Fonts: Segoe UI where installed (Windows), otherwise PosterSans (Lato) from ../fonts/.
"""
import argparse
import colorsys
import copy
import html
import math
import os
import pathlib

from lxml import etree
from pptx import Presentation

EMU = 914400.0
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "asvg": "http://schemas.microsoft.com/office/drawing/2016/SVG/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
}
A = "{%s}" % NS["a"]
P = "{%s}" % NS["p"]
R = "{%s}" % NS["r"]

FONT_STACK = {
    "Segoe UI Black": ('"Segoe UI Black", "Segoe UI", "PosterSans", "Lato", sans-serif', 900),
    "Segoe UI Semibold": ('"Segoe UI Semibold", "Segoe UI", "PosterSans", "Lato", sans-serif', 700),
    "Segoe UI Light": ('"Segoe UI Light", "Segoe UI", "PosterSans", "Lato", sans-serif', 300),
    "Segoe UI": ('"Segoe UI", "PosterSans", "Lato", sans-serif', 400),
    "Rift Soft Light": ('"Rift Soft", "PosterSans", "Lato", sans-serif', 300),
    "Abadi": ('"Abadi", "PosterSans", "Lato", sans-serif', 400),
    "Calibri": ('"Calibri", "Carlito", "PosterSans", sans-serif', 400),
    "Calibri Light": ('"Calibri Light", "Carlito", "PosterSans", sans-serif', 300),
}


def q(el, path):
    return el.find(path, NS)


def inch(v):
    return f"{v:.4f}in"


class Theme:
    def __init__(self, slide):
        master = slide.slide_layout.slide_master
        theme_part = next(r.target_part for r in master.part.rels.values() if r.reltype.endswith("/theme"))
        t = etree.fromstring(theme_part.blob)
        self.colors = {}
        scheme = t.find(".//a:clrScheme", NS)
        for child in scheme:
            name = etree.QName(child).localname
            c = child[0]
            self.colors[name] = c.get("lastClr") if etree.QName(c).localname == "sysClr" else c.get("val")
        for alias, real in (("bg1", "lt1"), ("tx1", "dk1"), ("bg2", "lt2"), ("tx2", "dk2")):
            self.colors[alias] = self.colors[real]
        self.minor = t.find(".//a:minorFont/a:latin", NS).get("typeface")
        self.major = t.find(".//a:majorFont/a:latin", NS).get("typeface")


def resolve_color(el, theme):
    """el is a colour element (srgbClr, schemeClr, prstClr, sysClr). Returns (rgb hex, alpha)."""
    tag = etree.QName(el).localname
    if tag == "srgbClr":
        rgb = el.get("val")
    elif tag == "schemeClr":
        rgb = theme.colors.get(el.get("val"), "000000")
    elif tag == "sysClr":
        rgb = el.get("lastClr", "000000")
    elif tag == "prstClr":
        rgb = {"black": "000000", "white": "FFFFFF"}.get(el.get("val"), "000000")
    else:
        return None, 1.0
    r, g, b = (int(rgb[i:i + 2], 16) / 255 for i in (0, 2, 4))
    alpha = 1.0
    for mod in el:
        m, v = etree.QName(mod).localname, int(mod.get("val", "0")) / 100000
        if m in ("lumMod", "lumOff"):
            h, l, s = colorsys.rgb_to_hls(r, g, b)
            l = l * v if m == "lumMod" else min(1.0, l + v)
            r, g, b = colorsys.hls_to_rgb(h, l, s)
        elif m == "shade":
            r, g, b = r * v, g * v, b * v
        elif m == "tint":
            r, g, b = (x + (1 - x) * (1 - v) for x in (r, g, b))
        elif m == "alpha":
            alpha = v
    return "#%02x%02x%02x" % tuple(round(max(0, min(1, x)) * 255) for x in (r, g, b)), alpha


def css_color(rgb, alpha):
    if alpha >= 0.999:
        return rgb
    r, g, b = (int(rgb[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{alpha:.3f})"


def fill_of(sppr, theme):
    if sppr is None:
        return None
    sf = q(sppr, "a:solidFill")
    if sf is not None and len(sf):
        return css_color(*resolve_color(sf[0], theme))
    return None


class Converter:
    def __init__(self, slide, outdir):
        self.slide = slide
        self.theme = Theme(slide)
        self.out = pathlib.Path(outdir)
        (self.out / "assets").mkdir(parents=True, exist_ok=True)
        self.html = []
        self.saved = {}

    # ---------- geometry ----------
    @staticmethod
    def xfrm(el):
        x = el.find("./p:spPr/a:xfrm", NS)
        if x is None:
            x = el.find("./p:grpSpPr/a:xfrm", NS)
        if x is None:
            x = el.find("./p:xfrm", NS)
        return x

    def box(self, el, T):
        x = self.xfrm(el)
        if x is None:
            return None
        off, ext = q(x, "a:off"), q(x, "a:ext")
        X, Y = T(int(off.get("x")), int(off.get("y")))
        X2, Y2 = T(int(off.get("x")) + int(ext.get("cx")), int(off.get("y")) + int(ext.get("cy")))
        rot = int(x.get("rot", "0")) / 60000
        return dict(x=X / EMU, y=Y / EMU, w=(X2 - X) / EMU, h=(Y2 - Y) / EMU, rot=rot,
                    flipH=x.get("flipH") == "1", flipV=x.get("flipV") == "1")

    @staticmethod
    def pos_css(b):
        css = f"left:{inch(b['x'])};top:{inch(b['y'])};width:{inch(b['w'])};height:{inch(b['h'])};"
        tr = []
        if b["rot"]:
            tr.append(f"rotate({b['rot']:.3f}deg)")
        if b["flipH"]:
            tr.append("scaleX(-1)")
        if b["flipV"]:
            tr.append("scaleY(-1)")
        if tr:
            css += "transform:" + " ".join(tr) + ";"
        return css

    # ---------- walk ----------
    def walk(self, parent, T):
        for el in parent:
            tag = etree.QName(el).localname
            if tag == "sp":
                self.shape(el, T)
            elif tag == "pic":
                self.picture(el, T)
            elif tag == "cxnSp":
                self.connector(el, T)
            elif tag == "grpSp":
                x = self.xfrm(el)
                off, ext = q(x, "a:off"), q(x, "a:ext")
                choff, chext = q(x, "a:chOff"), q(x, "a:chExt")
                ox, oy, cx, cy = (int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy")))
                chx, chy, chcx, chcy = (int(choff.get("x")), int(choff.get("y")), int(chext.get("cx")), int(chext.get("cy")))
                sx, sy = (cx / chcx if chcx else 1), (cy / chcy if chcy else 1)

                def T2(px, py, T=T, ox=ox, oy=oy, chx=chx, chy=chy, sx=sx, sy=sy):
                    return T(ox + (px - chx) * sx, oy + (py - chy) * sy)
                self.html.append(f'<!-- group: {html.escape(self.name(el))} -->')
                self.walk(el, T2)
            elif tag == "AlternateContent":
                continue  # ink strokes (contentPart) with picture fallbacks: dots, skipped
            elif tag == "graphicFrame":
                self.html.append(f'<!-- skipped graphic frame {html.escape(self.name(el))} -->')

    @staticmethod
    def name(el):
        c = el.find(".//p:cNvPr", NS)
        return c.get("name") if c is not None else "?"

    # ---------- shapes ----------
    def shape(self, el, T):
        b = self.box(el, T)
        if b is None:
            return
        sppr = q(el, "p:spPr")
        geom = q(sppr, "a:prstGeom")
        prst = geom.get("prst") if geom is not None else "rect"
        fill = fill_of(sppr, self.theme)
        if fill is None and q(sppr, "a:noFill") is None and q(sppr, "a:solidFill") is None:
            ref = el.find("./p:style/a:fillRef", NS)
            if ref is not None and ref.get("idx") not in (None, "0") and len(ref):
                fill = css_color(*resolve_color(ref[0], self.theme))
        line = None
        ln = q(sppr, "a:ln")
        if ln is not None and q(ln, "a:noFill") is None:
            sf = q(ln, "a:solidFill")
            w = int(ln.get("w", "12700")) / EMU
            if sf is not None and len(sf):
                line = (css_color(*resolve_color(sf[0], self.theme)), w)
            elif el.find("./p:style/a:lnRef", NS) is not None and q(ln, "a:noFill") is None and sf is None and prst == "line":
                ref = el.find("./p:style/a:lnRef", NS)
                line = (css_color(*resolve_color(ref[0], self.theme)), w)
        shadow = ""
        sh = sppr.find("./a:effectLst/a:outerShdw", NS)
        if sh is not None:
            blur = int(sh.get("blurRad", "0")) / EMU
            dist = int(sh.get("dist", "0")) / EMU
            ang = math.radians(int(sh.get("dir", "0")) / 60000)
            col = css_color(*resolve_color(sh[0], self.theme)) if len(sh) else "rgba(0,0,0,0.3)"
            shadow = f"box-shadow:{inch(dist * math.cos(ang))} {inch(dist * math.sin(ang))} {inch(blur)} {col};"
        nm = html.escape(self.name(el))
        style = self.pos_css(b)
        if prst == "noSmoking":
            self.html.append(f'<div class="sh" data-name="{nm}" style="{style}">{self.svg_no_smoking(b, fill or "#000", geom)}</div>')
        elif prst == "corner":
            self.html.append(f'<div class="sh" data-name="{nm}" style="{style}">{self.svg_corner(b, fill or "#000", geom)}</div>')
        elif prst == "line":
            self.html.append(f'<div class="sh" data-name="{nm}" style="{style}">{self.svg_line(b, line)}</div>')
        else:
            css = style
            if fill:
                css += f"background:{fill};"
            if line:
                css += f"outline:{inch(line[1])} solid {line[0]};outline-offset:-{inch(line[1] / 2)};"
            if prst == "round2SameRect":
                gd = geom.find(".//a:gd[@name='adj1']", NS)
                adj = int(gd.get("fmla").split()[1]) / 100000 if gd is not None else 0.16667
                rr = adj * min(b["w"], b["h"])
                css += f"border-radius:{inch(rr)} {inch(rr)} 0 0;"
            elif prst == "roundRect":
                css += f"border-radius:{inch(0.16667 * min(b['w'], b['h']))};"
            elif prst == "ellipse":
                css += "border-radius:50%;"
            css += shadow
            inner = self.text(el, default_color=self.style_font_color(el))
            self.html.append(f'<div class="sh" data-name="{nm}" style="{css}">{inner}</div>')

    def style_font_color(self, el):
        ref = el.find("./p:style/a:fontRef", NS)
        if ref is not None and len(ref):
            return css_color(*resolve_color(ref[0], self.theme))
        return None

    @staticmethod
    def svg_no_smoking(b, fill, geom):
        w, h = b["w"], b["h"]
        m = min(w, h)
        gd = geom.find(".//a:gd[@name='adj']", NS)
        t = (int(gd.get("fmla").split()[1]) / 100000 if gd is not None else 0.1875) * m
        rx, ry = w / 2, h / 2
        irx, iry = rx - t, ry - t
        # the bar runs top-left to bottom-right, as wide as the ring is thick
        ang = math.atan2(h, w)
        hx, hy = t / 2 * math.sin(ang), t / 2 * math.cos(ang)
        cx, cy = w / 2, h / 2
        L = math.hypot(irx, iry) * 2
        dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
        bar = (f"M{cx - dx - hx:.4f},{cy - dy + hy:.4f} L{cx + dx - hx:.4f},{cy + dy + hy:.4f} "
               f"L{cx + dx + hx:.4f},{cy + dy - hy:.4f} L{cx - dx + hx:.4f},{cy - dy - hy:.4f} Z")
        return (f'<svg viewBox="0 0 {w:.4f} {h:.4f}" width="100%" height="100%" style="overflow:visible">'
                f'<defs><clipPath id="c{id(geom)}"><ellipse cx="{cx}" cy="{cy}" rx="{irx}" ry="{iry}"/></clipPath></defs>'
                f'<path fill="{fill}" fill-rule="evenodd" d="M{cx - rx},{cy} a{rx},{ry} 0 1,0 {2 * rx},0 a{rx},{ry} 0 1,0 {-2 * rx},0 Z '
                f'M{cx - irx},{cy} a{irx},{iry} 0 1,0 {2 * irx},0 a{irx},{iry} 0 1,0 {-2 * irx},0 Z"/>'
                f'<path fill="{fill}" clip-path="url(#c{id(geom)})" d="{bar}"/></svg>')

    @staticmethod
    def svg_corner(b, fill, geom):
        w, h = b["w"], b["h"]
        m = min(w, h)
        a1 = geom.find(".//a:gd[@name='adj1']", NS)
        a2 = geom.find(".//a:gd[@name='adj2']", NS)
        dy = (int(a1.get("fmla").split()[1]) / 100000 if a1 is not None else 0.5) * m
        dx = (int(a2.get("fmla").split()[1]) / 100000 if a2 is not None else 0.5) * m
        pts = f"0,0 {dx:.4f},0 {dx:.4f},{h - dy:.4f} {w:.4f},{h - dy:.4f} {w:.4f},{h:.4f} 0,{h:.4f}"
        return f'<svg viewBox="0 0 {w:.4f} {h:.4f}" width="100%" height="100%"><polygon fill="{fill}" points="{pts}"/></svg>'

    @staticmethod
    def svg_line(b, line):
        col, wid = line if line else ("#000", 1 / 72)
        x1, y1, x2, y2 = 0, 0, b["w"], b["h"]
        return (f'<svg viewBox="0 0 {max(b["w"], 1e-4):.4f} {max(b["h"], 1e-4):.4f}" width="100%" height="100%" '
                f'preserveAspectRatio="none" style="overflow:visible"><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="{col}" stroke-width="{wid:.4f}" vector-effect="non-scaling-stroke" '
                f'style="stroke-width:{wid * 96:.2f}px"/></svg>')

    def connector(self, el, T):
        b = self.box(el, T)
        sppr = q(el, "p:spPr")
        ln = q(sppr, "a:ln")
        col, w = "#000000", 12700 / EMU
        if ln is not None:
            w = int(ln.get("w", "12700")) / EMU
            sf = q(ln, "a:solidFill")
            if sf is not None and len(sf):
                col = css_color(*resolve_color(sf[0], self.theme))
            else:
                ref = el.find("./p:style/a:lnRef", NS)
                if ref is not None and len(ref):
                    col = css_color(*resolve_color(ref[0], self.theme))
        else:
            ref = el.find("./p:style/a:lnRef", NS)
            if ref is not None and len(ref):
                col = css_color(*resolve_color(ref[0], self.theme))
        self.html.append(f'<div class="sh" data-name="{html.escape(self.name(el))}" style="{self.pos_css(b)}">'
                         f'{self.svg_line(b, (col, w))}</div>')

    # ---------- pictures ----------
    def save_part(self, rid, stem):
        part = self.slide.part.related_part(rid)
        if part.partname in self.saved:
            return self.saved[part.partname]
        ext = os.path.splitext(str(part.partname))[1]
        fn = f"assets/{stem}{ext}"
        (self.out / fn).write_bytes(part.blob)
        self.saved[part.partname] = fn
        return fn

    def picture(self, el, T):
        b = self.box(el, T)
        blip = el.find(".//a:blip", NS)
        if blip is None or b is None:
            return
        stem = self.name(el).replace(" ", "_").lower()
        svg = blip.find(".//asvg:svgBlip", NS)
        rid = svg.get(R + "embed") if svg is not None else blip.get(R + "embed")
        if not rid:
            return
        src = self.save_part(rid, stem)
        sr = el.find(".//a:srcRect", NS)
        l = t = r = bb = 0.0
        if sr is not None:
            l, t, r, bb = (int(sr.get(k, "0")) / 100000 for k in ("l", "t", "r", "b"))
        alt = el.find(".//p:cNvPr", NS).get("descr") or ""
        nm = html.escape(self.name(el))
        style = self.pos_css(b)
        if not any((l, t, r, bb)):
            self.html.append(f'<img class="sh" data-name="{nm}" style="{style}" src="{src}" alt="{html.escape(alt)}">')
            return
        iw, ih = b["w"] / (1 - l - r), b["h"] / (1 - t - bb)
        self.html.append(f'<div class="sh crop" data-name="{nm}" style="{style}"><img src="{src}" alt="{html.escape(alt)}" '
                         f'style="position:absolute;left:{inch(-l * iw)};top:{inch(-t * ih)};width:{inch(iw)};height:{inch(ih)};max-width:none"></div>')

    # ---------- text ----------
    def text(self, el, default_color=None):
        tb = q(el, "p:txBody")
        if tb is None:
            return ""
        bp = q(tb, "a:bodyPr")
        ins = [int(bp.get(k, d)) / EMU for k, d in (("tIns", "45720"), ("rIns", "91440"), ("bIns", "45720"), ("lIns", "91440"))]
        anchor = {"t": "flex-start", "ctr": "center", "b": "flex-end"}.get(bp.get("anchor", "t"), "flex-start")
        wrap = bp.get("wrap", "square")
        scale = 1.0
        na = q(bp, "a:normAutofit")
        if na is not None and na.get("fontScale"):
            scale = int(na.get("fontScale")) / 100000
        paras = []
        for p in tb.findall("a:p", NS):
            ppr = q(p, "a:pPr")
            algn = {"l": "left", "ctr": "center", "r": "right", "just": "justify"}.get(ppr.get("algn", "l") if ppr is not None else "l", "left")
            pcss = f"text-align:{algn};"
            if ppr is not None:
                for kind, prop in (("a:spcBef", "margin-top"), ("a:spcAft", "margin-bottom")):
                    s = ppr.find(f"{kind}/a:spcPts", NS)
                    if s is not None:
                        pcss += f"{prop}:{int(s.get('val')) / 100:.1f}pt;"
                ls = ppr.find("a:lnSpc/a:spcPct", NS)
                if ls is not None:
                    pcss += f"--ls:{int(ls.get('val')) / 100000:.3f};"
            parts, max_pt = [], 0
            end = q(p, "a:endParaRPr")
            for child in p:
                tag = etree.QName(child).localname
                if tag == "r":
                    rpr = q(child, "a:rPr")
                    t = child.find("a:t", NS).text or ""
                    css, pt = self.run_css(rpr, default_color, scale)
                    max_pt = max(max_pt, pt)
                    parts.append(f'<span style="{css}">{html.escape(t)}</span>')
                elif tag == "br":
                    parts.append("<br>")
            if not parts:
                css, pt = self.run_css(end, default_color, scale)
                parts.append(f'<span style="{css}">&#8203;</span>')
            paras.append(f'<p style="{pcss}">{"".join(parts)}</p>')
        ws = "white-space:nowrap;" if wrap == "none" else ""
        return (f'<div class="tx" style="padding:{inch(ins[0])} {inch(ins[1])} {inch(ins[2])} {inch(ins[3])};'
                f'justify-content:{anchor};{ws}">{"".join(paras)}</div>')

    def run_css(self, rpr, default_color, scale):
        size = 18.0
        face = None
        bold = italic = under = False
        color = default_color or css_color(*resolve_color(etree.fromstring(f'<a:schemeClr xmlns:a="{NS["a"]}" val="tx1"/>'), self.theme))
        if rpr is not None:
            if rpr.get("sz"):
                size = int(rpr.get("sz")) / 100
            bold = rpr.get("b") == "1"
            italic = rpr.get("i") == "1"
            under = rpr.get("u") not in (None, "none")
            sf = q(rpr, "a:solidFill")
            if sf is not None and len(sf):
                color = css_color(*resolve_color(sf[0], self.theme))
            lat = q(rpr, "a:latin")
            if lat is not None:
                face = lat.get("typeface")
        if face in (None, "+mn-lt"):
            face = self.theme.minor
        elif face == "+mj-lt":
            face = self.theme.major
        stack, weight = FONT_STACK.get(face, (f'"{face}", "PosterSans", sans-serif', 400))
        if bold and weight < 700:
            weight = 700
        pt = size * scale
        lh = 1.33 if "Segoe" in face else 1.22
        css = (f"font-family:{html.escape(stack, quote=False)};font-weight:{weight};font-size:{pt:.1f}pt;"
               f"line-height:calc({lh} * var(--ls, 1));color:{color};")
        if italic:
            css += "font-style:italic;"
        if under:
            css += "text-decoration:underline;"
        return css.replace('"', "'"), pt

    def run(self):
        sw = self.slide.part.package.presentation_part.presentation.slide_width / EMU
        sh = self.slide.part.package.presentation_part.presentation.slide_height / EMU
        tree = self.slide._element.find("./p:cSld/p:spTree", NS)
        bg = None
        bgpr = self.slide._element.find("./p:cSld/p:bg/p:bgPr", NS)
        if bgpr is not None:
            bg = fill_of(bgpr, self.theme)
        self.walk(tree, lambda x, y: (x, y))
        return sw, sh, bg or "#ffffff"


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<!-- Made by pptx_to_html.py from slide {slide} of {source}. Every shape keeps its PowerPoint position in inches. -->
<style>
@page {{ size: {w:.2f}in {h:.2f}in; margin: 0; }}
@font-face {{ font-family: "PosterSans"; font-weight: 300; src: url("../fonts/PosterSans-Light.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 400; src: url("../fonts/PosterSans-Regular.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 400; font-style: italic; src: url("../fonts/PosterSans-Italic.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 700; src: url("../fonts/PosterSans-Bold.woff2") format("woff2"); }}
@font-face {{ font-family: "PosterSans"; font-weight: 900; src: url("../fonts/PosterSans-Black.woff2") format("woff2"); }}
html, body {{ margin: 0; padding: 0; background: #8c8c8c; }}
.poster-page {{ position: relative; width: {w:.2f}in; height: {h:.2f}in; overflow: hidden; background: {bg};
               -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.sh {{ position: absolute; box-sizing: border-box; display: block; }}
.sh.crop {{ overflow: hidden; }}
.tx {{ position: absolute; inset: 0; display: flex; flex-direction: column; box-sizing: border-box; }}
.tx p {{ margin: 0; }}
@media screen {{ .poster-page {{ transform-origin: 0 0; transform: scale(var(--preview-scale, 1)); }} }}
</style>
</head>
<body>
<main class="poster-page">
{body}
</main>
<script>
// Fit the poster to the window on screen; printing and build renders are unscaled.
(function () {{
  if (window.__POSTER_BUILD__) return;
  const page = document.querySelector('.poster-page');
  const fit = () => document.documentElement.style.setProperty('--preview-scale',
      Math.min(window.innerWidth / page.offsetWidth, window.innerHeight / page.offsetHeight));
  window.addEventListener('resize', fit); fit();
}})();
</script>
</body>
</html>
"""


def one_slide_copy(src, index, dst):
    """Save the deck with only slide `index` (1-based). Parts no other slide uses are dropped on save."""
    prs = Presentation(src)
    sld_ids = prs.slides._sldIdLst
    for i, sid in reversed(list(enumerate(list(sld_ids), 1))):
        if i != index:
            prs.part.drop_rel(sid.rId)
            sld_ids.remove(sid)
    prs.save(dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx")
    ap.add_argument("--slide", type=int, default=1)
    ap.add_argument("--out", default=".")
    ap.add_argument("--title", default="Poster")
    a = ap.parse_args()
    prs = Presentation(a.pptx)
    slide = prs.slides[a.slide - 1]
    conv = Converter(slide, a.out)
    w, h, bg = conv.run()
    out = pathlib.Path(a.out)
    (out / "poster.html").write_text(PAGE.format(title=html.escape(a.title), slide=a.slide, source=html.escape(os.path.basename(a.pptx)),
                                                 w=w, h=h, bg=bg, body="\n".join(conv.html)), encoding="utf-8")
    one_slide_copy(a.pptx, a.slide, out / "poster.pptx")
    print(f"{w:.1f} x {h:.1f} in, {len(conv.html)} elements, {len(conv.saved)} pictures -> {out}")


if __name__ == "__main__":
    main()
