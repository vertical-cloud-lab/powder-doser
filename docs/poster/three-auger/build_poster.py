"""Second draft of Ethan's HIYER poster for the three-auger doser (issue #225), made from his first draft.

    python build_poster.py      # three-auger-poster-draft1.pptx -> three-auger-poster-draft2.pptx

It keeps the first draft's template, columns, section order, authors and acknowledgements, and changes only what
README.md lists: the section sentences are shorter (and name Claude, which ran #204, rather than Claude Fable),
Figure 1 becomes the doser comparison from #204, Figure 4 is the 300 dpi render with its callouts set bigger, the
QR-code placeholder becomes the QR code, and Future Work gains "build and test the prototype".  Every text change
is in TEXT below, so any of them can be put back by editing one line.

Inputs: three-auger-poster-draft1.pptx (Ethan's attachment on #225, sha256 c869e6d8...) and figures/ (see README).
"""
from __future__ import annotations

import copy
import hashlib
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
DRAFT1 = HERE / "three-auger-poster-draft1.pptx"
DRAFT2 = HERE / "three-auger-poster-draft2.pptx"
DRAFT1_SHA = "c869e6d8650c83d3ac0e354bb1437fb86b695e6f41fcc5432bcd22e0d84da6cb"

COL = 8.8999                      # the template's column width (in)
X = [0.0, COL, 2 * COL]           # column left edges

TEXT = {
    "title": "Programmable Multi-Auger Powder Dispenser\vfor Self-Driving Labs",
    "intro": ("Introduction:", " We used AI CAD tools to give the lab's low-cost powder dispenser three augers, so a "
                               "self-driving lab can dose three powders without swapping augers by hand."),
    "method": ("Method:", " We prompted Claude, Anthropic's AI agent, with key dimensions to adapt the single-auger "
                          "model; it proposed concepts and built parts in Onshape, which we refined by hand."),
    "model": ("Model:", " Three doser modules share one tri-star base over a single beaker. Each tilts on its own "
                        "linear actuator, so all three powders stay loaded."),
    "demo": ("Demonstration:", " Like the single-auger dispenser, each module doses in three steps (tilt, auger "
                               "rotation, solenoid taps) whose settings can be optimized for each powder."),
    "fig1": ("Figure 1:", " From a commercial doser to the lab's single-auger dispenser to the new three-auger "
                          "model. *Ten three-powder blends take 10 hands-on steps instead of 30 (20 auger swaps)."),
    "fig2": ("Figure 2:", " Claude's first concept for the tripod stand (left), and the leg unit it then built in "
                          "Onshape through the REST API (right), with little human input beyond the prompts."),
    "fig3": ("Figure 3:", " The new model over an A&D HR-250AZ balance, each part labeled."),
    "fig4": ("Figure 4:", " One module, and what each motor does in a dose."),
    "future": [
        "Build and test the prototype",
        "Tune each powder's settings with Bayesian optimization, with an AI agent running the doser",
        "Automate auger swaps with a robotic arm, for more than three powders",
    ],
    "refs_extra": "github.com/vertical-cloud-lab/powder-doser",
}


LIB = Path("/usr/share/fonts/truetype/liberation")


def text_lines(label, body, pt, width_in, bold_label=True):
    """How many lines PowerPoint needs for a label + body paragraph in Times New Roman at pt, width_in wide.
    Liberation Serif has Times New Roman's metrics, so its widths stand in for them."""
    from PIL import ImageFont
    k = 10                                                    # measure at 10 px per point
    reg = ImageFont.truetype(str(LIB / "LiberationSerif-Regular.ttf"), round(pt * k))
    bld = ImageFont.truetype(str(LIB / "LiberationSerif-Bold.ttf"), round(pt * k))
    limit = width_in * 72 * k
    words = [(w, True) for w in label.split()] + [(w, False) for w in body.split()]
    lines, cur = 1, 0.0
    space = reg.getlength(" ")
    for w, b in words:
        wl = (bld if (b and bold_label) else reg).getlength(w)
        if cur and cur + space + wl > limit:
            lines, cur = lines + 1, wl
        else:
            cur = cur + (space if cur else 0) + wl
    return lines


def section_height(label, body, pt=33.34):
    """Height of one of the template's section boxes: 0.5 in insets each side, 0.2 in top and bottom."""
    return text_lines(label, body, pt, COL - 1.0) * pt * 1.09 / 72 + 0.40


def by_id(slide, sid):
    return next(s for s in slide.shapes if s.shape_id == sid)


def delete(shape):
    el = shape._element
    el.getparent().remove(el)


def set_label_text(shape, label, body):
    """A paragraph made of a label run (bold or italic) and a body run: keep both runs' formatting, drop the rest."""
    p = shape.text_frame.paragraphs[0]
    runs = p.runs
    runs[0].text, runs[1].text = label, body
    for r in runs[2:]:
        r._r.getparent().remove(r._r)


def place(shape, x, y, w=None, h=None):
    shape.left, shape.top = Inches(x), Inches(y)
    if w is not None:
        shape.width = Inches(w)
    if h is not None:
        shape.height = Inches(h)


def picture(slide, path, x, y, w):
    with Image.open(path) as im:
        h = w * im.height / im.width
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))
    return pic, h


def caption(slide, template, label, body, x, y, w, h):
    """A new caption text box, copied from one of Ethan's (Times New Roman 21.3 pt, italic label)."""
    el = copy.deepcopy(template._element)
    slide.shapes._spTree.append(el)
    cap = slide.shapes[-1]
    set_label_text(cap, label, body)
    place(cap, x, y, w, h)
    return cap


def main():
    if hashlib.sha256(DRAFT1.read_bytes()).hexdigest() != DRAFT1_SHA:
        print("three-auger-poster-draft1.pptx is not the file attached on #225", file=sys.stderr)
        return 1
    prs = Presentation(str(DRAFT1))
    s = prs.slides[0]
    cap_tpl = copy.deepcopy(by_id(s, 21)._element)          # Figure 1's caption box, kept as a style template

    # ---- title: Title Case, and a line break so it sits on two even lines ---------------------------------- #
    by_id(s, 53).text_frame.paragraphs[0].text = TEXT["title"]

    # ---- column 1: introduction, figure 1, method, figure 2 ------------------------------------------------- #
    x0 = X[0]
    intro = by_id(s, 54)
    set_label_text(intro, *TEXT["intro"])
    h_intro = section_height(*TEXT["intro"])
    place(intro, x0, 3.9606, COL, h_intro)
    for sid in (18, 61, 21):                                  # photo, its side text, its caption
        delete(by_id(s, sid))
    y1 = 3.9606 + h_intro + 0.15
    _, h1 = picture(s, FIG / "fig1_comparison.png", x0 + 0.10, y1, COL - 0.20)
    tpl_shape = type("T", (), {"_element": cap_tpl})
    n1 = text_lines(*TEXT["fig1"], 21.3, COL - 0.65, bold_label=False)
    caption(s, tpl_shape, *TEXT["fig1"], x0 + 0.25, y1 + h1 + 0.03, COL - 0.45, n1 * 0.33 + 0.1)
    method = by_id(s, 55)
    set_label_text(method, *TEXT["method"])
    y_method = y1 + h1 + 0.03 + n1 * 0.33 + 0.25
    h_method = section_height(*TEXT["method"])
    place(method, x0, y_method, COL, h_method)
    # figure 2 (Ethan's two images, arrow and oval) moves up with the method box; its caption follows
    fig2 = [by_id(s, i) for i in (8, 12, 14, 2)]
    top2 = min(sh.top for sh in fig2)
    dy = Inches(y_method + h_method + 0.15) - top2
    for sh in fig2:
        sh.top = sh.top + dy
    bottom2 = max(sh.top + sh.height for sh in fig2)
    c2 = by_id(s, 17)
    set_label_text(c2, *TEXT["fig2"])
    c2.top = bottom2 + Inches(0.05)

    # ---- column 2: model, figure 3, figure 4 ------------------------------------------------------------- #
    x1 = X[1]
    model = by_id(s, 56)
    set_label_text(model, *TEXT["model"])
    h_model = section_height(*TEXT["model"])
    place(model, x1, 3.9606, COL, h_model)
    f3 = by_id(s, 3)                                          # the labelled station over the balance (unchanged)
    w3 = COL - 0.30
    y_f3 = 3.9606 + h_model + 0.10
    place(f3, x1 + 0.15, y_f3, w3, w3 * f3.height / f3.width)
    y3 = y_f3 + w3 * 2300 / 3840
    c3 = by_id(s, 22)
    set_label_text(c3, *TEXT["fig3"])
    n3 = text_lines(*TEXT["fig3"], 21.3, COL - 0.65, bold_label=False)
    place(c3, x1 + 0.25, y3 + 0.02, COL - 0.45, n3 * 0.33 + 0.1)
    delete(by_id(s, 7))                                       # the first draft's Figure 4 image
    y4 = y3 + 0.02 + n3 * 0.33 + 0.2
    _, h4 = picture(s, FIG / "fig4_module_functions.png", x1 + 0.20, y4, COL - 0.40)
    c4 = by_id(s, 9)
    set_label_text(c4, *TEXT["fig4"])
    place(c4, x1 + 0.25, y4 + h4 + 0.02, COL - 0.45, 0.45)

    # ---- column 3: demonstration and the QR code, future work, acknowledgements ------------------------------ #
    x2 = X[2]
    demo = by_id(s, 57)
    set_label_text(demo, *TEXT["demo"])
    h_demo = section_height(*TEXT["demo"])
    place(demo, x2, 3.9606, COL, h_demo)
    delete(by_id(s, 20))                                      # "QR code ... will go here"
    yq = 3.9606 + h_demo + 0.15
    _, hq = picture(s, FIG / "qr_tile.png", x2 + 0.9, yq, COL - 1.8)
    y_fw = yq + hq + 0.15
    place(by_id(s, 58), x2, y_fw)                             # "Future Work:" header
    fw = by_id(s, 5)
    paras = fw.text_frame.paragraphs
    first = paras[0]._p
    for p in paras[1:]:                                       # keep one bullet paragraph as the pattern
        p._p.getparent().remove(p._p)
    for i, t in enumerate(TEXT["future"]):
        if i:
            new = copy.deepcopy(first)
            fw.text_frame._txBody.append(new)
        fw.text_frame.paragraphs[i].runs[0].text = t
    n_fw = sum(text_lines("", t, 33.3, COL - 0.75 - 0.2 - 0.31) for t in TEXT["future"])
    h_fw = n_fw * 33.3 * 1.2 / 72 + 0.15
    place(fw, x2 + 0.39, y_fw + 0.98, COL - 0.75, h_fw)
    y_ack = y_fw + 0.98 + h_fw + 0.10
    place(by_id(s, 59), x2, y_ack)                            # "Acknowledgements" header
    ack = by_id(s, 62)
    p2 = ack.text_frame.paragraphs[1]._p
    new = copy.deepcopy(p2)
    p2.addnext(new)
    ack.text_frame.paragraphs[2].runs[0].text = TEXT["refs_extra"]
    place(ack, x2, y_ack + 1.0, COL, 19.75 - (y_ack + 1.0))

    # drop the images the deleted pictures used, so draft 2 doesn't carry them
    xml = s._element.xml
    for rid, rel in list(s.part.rels.items()):
        if rel.reltype.endswith("/image") and f'"{rid}"' not in xml:
            s.part.drop_rel(rid)
    prs.save(str(DRAFT2))
    print("wrote", DRAFT2.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
