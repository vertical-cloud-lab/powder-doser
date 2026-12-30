#!/usr/bin/env python3
"""Shrink a PDF printed by Chrome by rewriting its text operators, without moving any glyph.

Chrome's PDF backend (Skia) shows each glyph with its own operator pair, "dx 0 Td <gid> Tj",
even where dx is just the advance of the glyph before. A 1,000-page text document then has
about 12,000 text operators per page and weighs about 50 MB. This merges each run of such
pairs into one TJ array, "[<gid gid gid> -12 <gid>] TJ", with a number only where the start of a
glyph differs from the end of the one before (by more than 0.01 thousandths of a text unit).

TJ leaves the line matrix at the start of the run, where the original pairs left it at the
start of the last glyph; the text position (the end of the last glyph) is the same. So the line
matrix is set again, with Tm, only where an operator that works from it (Td, TD, T*, ', ")
follows. Glyph widths come from each font's /W (or /Widths) array.

    python3 compact_text.py in.pdf out.pdf

build_si_part2.py runs it on SI Part 2 and then checks that every page renders as before and
that the text extracts as before.
"""
import sys

import pikepdf
from pikepdf import Array, Operator, String

TD, TJ1, TJA, TF, TM, BT, ET = (Operator(o) for o in ("Td", "Tj", "TJ", "Tf", "Tm", "BT", "ET"))
LINE_OPS = {Operator(o) for o in ("Td", "TD", "T*", "'", '"')}


class FontInfo:
    def __init__(self, font):
        self.two_byte = font.get("/Subtype") == "/Type0"
        self.widths = {}
        self.default = 1000.0
        if self.two_byte:
            d = font.DescendantFonts[0]
            self.default = float(d.get("/DW", 1000))
            w = list(d.get("/W", []))
            i = 0
            while i < len(w):
                first = int(w[i])
                nxt = w[i + 1]
                if isinstance(nxt, pikepdf.Array):
                    for k, v in enumerate(nxt):
                        self.widths[first + k] = float(v)
                    i += 2
                else:
                    last, v = int(nxt), float(w[i + 2])
                    for c in range(first, last + 1):
                        self.widths[c] = v
                    i += 3
        else:
            fc = int(font.get("/FirstChar", 0))
            for k, v in enumerate(font.get("/Widths", [])):
                self.widths[fc + k] = float(v)
            self.default = 0.0

    def advance(self, b):
        if self.two_byte:
            codes = (int.from_bytes(b[i:i + 2], "big") for i in range(0, len(b) - 1, 2))
        else:
            codes = iter(b)
        return sum(self.widths.get(c, self.default) for c in codes)


def fonts_of(page):
    res = page.get("/Resources")
    if res is None or "/Font" not in res:
        return {}
    return {str(name): FontInfo(f) for name, f in res.Font.items()}


def compact_page(pdf, page):
    fonts = fonts_of(page)
    ops = pikepdf.parse_content_stream(page)
    out = []
    st = {"font": None, "size": None, "tm": None, "run": None, "pending": None}

    def flush():
        run = st["run"]
        if run is None:
            return
        items = run["items"]
        if len(items) == 1:
            out.append(([String(items[0])], TJ1))
        else:
            out.append(([Array([String(x) if isinstance(x, bytes) else x for x in items])], TJA))
        a, b, c, d, e, f = run["start"]
        dx = run["x"]
        st["tm"] = [a, b, c, d, e + dx * a, f + dx * b]
        st["pending"] = list(st["tm"]) if dx else None
        st["run"] = None

    i, n = 0, len(ops)
    while i < n:
        operands, op = ops[i]
        font, size = st["font"], st["size"]
        if op == TJ1 and font is not None and size and st["tm"] is not None:
            b = bytes(operands[0])
            if st["run"] is None:
                st["run"] = {"start": list(st["tm"]), "items": [b], "last": b, "x": 0.0}
            else:  # Tj straight after Tj: shown at the advanced position, as in a TJ array
                run = st["run"]
                if isinstance(run["items"][-1], bytes):
                    run["items"][-1] += b
                else:
                    run["items"].append(b)
                run["last"] = b
            i += 1
            continue
        if (op == TD and st["run"] is not None and i + 1 < n and ops[i + 1][1] == TJ1
                and float(operands[1]) == 0 and font is not None and size):
            run = st["run"]
            dx = float(operands[0])
            nb = bytes(ops[i + 1][0][0])
            adv = font.advance(run["last"]) * size / 1000.0
            adj = round((adv - dx) * 1000.0 / size, 3)  # TJ numbers are subtracted
            if abs(adj) > 0.01:
                run["items"].append(adj)
                run["items"].append(nb)
            elif isinstance(run["items"][-1], bytes):
                run["items"][-1] += nb
            else:
                run["items"].append(nb)
            run["x"] += dx
            run["last"] = nb
            i += 2
            continue
        flush()
        if op in LINE_OPS and st["pending"] is not None:
            p = st["pending"]
            out.append(([p[0], p[1], p[2], p[3], round(p[4], 5), round(p[5], 5)], TM))
        if op in LINE_OPS or op in (BT, ET, TM):
            st["pending"] = None
        if op == BT:
            st["tm"] = [1, 0, 0, 1, 0, 0]
        elif op == ET:
            st["tm"] = None
        elif op == TM:
            st["tm"] = [float(x) for x in operands]
        elif op == TF:
            st["font"] = fonts.get(str(operands[0]))
            st["size"] = float(operands[1])
        elif op == TD and st["tm"] is not None:
            dx, dy = float(operands[0]), float(operands[1])
            a, b, c, d, e, f = st["tm"]
            st["tm"] = [a, b, c, d, e + dx * a + dy * c, f + dx * b + dy * d]
        elif op in LINE_OPS:
            st["tm"] = None  # TD/T*/'/" need the leading; no run starts until the next Tm/Td
        out.append((operands, op))
        i += 1
    flush()
    page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))


def main(src, dst):
    with pikepdf.open(src) as pdf:
        for page in pdf.pages:
            compact_page(pdf, page)
        pdf.save(dst, object_stream_mode=pikepdf.ObjectStreamMode.generate, compress_streams=True,
                 recompress_flate=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
