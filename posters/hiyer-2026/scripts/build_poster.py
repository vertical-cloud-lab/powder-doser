# Builds the HIYER poster on the BYU Vertical Cloud Lab as one 48 x 36 in PowerPoint slide.
# Every box of text, photo, arrow and badge is its own PowerPoint object, so all of it can be edited in PowerPoint.
#
#   python scripts/build_poster.py                       # -> HIYER_poster_Vertical_Cloud_Lab.pptx
#
# Type sizes (issue 236): the title is 72 pt and all the small words are 32 pt. Headings sit between the two
# (subtitle, card titles and step numbers 44 pt; presenter and "Tests running now" 40 pt). The words drawn into the
# pictures print at 32 pt too: the drawings are placed at their natural size (scripts/draw_figures.py), and the
# powder photo's scale bar is sized for its frame (scripts/make_assets.py).
#
# Pictures come from ../assets (scripts/make_assets.py). Text is Arial, which LibreOffice draws with Liberation
# Sans (same widths), so the preview wraps lines where PowerPoint does. At the end, the script re-wraps every text
# box with those widths and lists any box its words might overflow.
import pathlib
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image, ImageFont

HERE = pathlib.Path(__file__).resolve().parent.parent
A = HERE / 'assets'
OUT = HERE / 'HIYER_poster_Vertical_Cloud_Lab.pptx'

hexrgb = RGBColor.from_string
NAVY, ROYAL, WHITE = hexrgb('002E5D'), hexrgb('0062B8'), hexrgb('FFFFFF')
INK, GREY, PALE, BG, LINE = hexrgb('1B2A3A'), hexrgb('4A5868'), hexrgb('DCE8F5'), hexrgb('EDF2F8'), hexrgb('C5D5E6')
SKY = hexrgb('A9CBEF')       # light blue for text on navy
FONT = 'Arial'
TITLE, HEAD, SUBHEAD, SMALL = 72, 44, 40, 32      # point sizes
W, H = 48, 36
M, GAP = 0.9, 0.8            # page margin; gap between the two top cards
I = Inches
CENTER, LEFT, RIGHT = PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.RIGHT
TOP, MIDDLE, BOTTOM = MSO_ANCHOR.TOP, MSO_ANCHOR.MIDDLE, MSO_ANCHOR.BOTTOM

prs = Presentation()
prs.slide_width, prs.slide_height = I(W), I(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
S = slide.shapes


# ---------------------------------------------------------------------------------------------------- fit check
# Greedy word wrap with Liberation Sans's widths (the same as Arial's). PowerPoint sets a single-spaced Arial line
# about 1.2 em tall; LibreOffice a little less, so a box that passes here fits in both.
LIB = pathlib.Path('/usr/share/fonts/truetype/liberation')
LINE_EM = 1.2
FIT = []                     # (name, height needed, box height, widest word, width available)
_fonts = {}


def _font(bold):
    if bold not in _fonts:
        _fonts[bold] = ImageFont.truetype(str(LIB / f'LiberationSans-{"Bold" if bold else "Regular"}.ttf'), 1000)
    return _fonts[bold]


def _width(chars, size):
    """Width in inches of [(character, bold)] at `size` pt."""
    total, run, b0 = 0.0, '', None
    for c, b in chars + [('', None)]:
        if b != b0 and run:
            total += _font(b0).getlength(run)
            run = ''
        run, b0 = run + c, b
    return total / 1000 * size / 72


def runs(text):
    """'plain **bold** plain' -> [(text, bold)]."""
    return [(p, i % 2 == 1) for i, p in enumerate(text.split('**')) if p]


def wrap(para, size, width, bold=False):
    """Lines `para` takes in a box `width` inches wide, and its widest word in inches."""
    words, cur = [], []
    for t, b in runs(para):
        for c in t:
            if c == ' ':
                words.append(cur); cur = []
            else:
                cur.append((c, bold or b))
    words.append(cur)
    space = _font(False).getlength(' ') / 1000 * size / 72
    lines, x, widest = 1, None, 0.0
    for wd in words:
        ww = _width(wd, size)
        widest = max(widest, ww)
        if x is None:
            x = ww
        elif x + space + ww > width + 1e-6 and wd:
            lines, x = lines + 1, ww
        else:
            x += space + ww
    return lines, widest


def needed(paras, size, width, line=1.05, after=14, bold=False):
    """Height in inches a list of paragraphs takes in a box `width` inches wide."""
    paras = [paras] if isinstance(paras, str) else paras
    n = [wrap(p, size, width, bold) for p in paras]
    h = sum(k for k, _ in n) * size / 72 * LINE_EM * line + after / 72 * (len(paras) - 1)
    return h, max(w for _, w in n)


# ---------------------------------------------------------------------------------------------------- helpers
def box(x, y, w, h, fill, line=None, line_w=1.5, shape=MSO_SHAPE.RECTANGLE, radius=None, name=None):
    sh = S.add_shape(shape, I(x), I(y), I(w), I(h))
    sh.shadow.inherit = False
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(line_w)
    if radius is not None:
        sh.adjustments[0] = radius / min(w, h)
    if name:
        sh.name = name
    sh.text_frame.text = ''
    return sh


def text(x, y, w, h, paras, size=SMALL, color=INK, bold_color=NAVY, align=LEFT, anchor=TOP,
         bold=False, after=14, line=1.05, bullets=False, name=None, italic=False):
    """paras: list of strings with **bold** spans (or one string). Bold spans are coloured bold_color."""
    if isinstance(paras, str):
        paras = [paras]
    tb = S.add_textbox(I(x), I(y), I(w), I(h))
    name = name or paras[0].replace('**', '')[:40]
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    ind = 0.42 if bullets else 0
    for k, para in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(after if k < len(paras) - 1 else 0)
        if bullets:
            pPr = p._p.get_or_add_pPr()
            pPr.set('marL', str(Inches(ind))); pPr.set('indent', str(-Inches(ind)))
            buClr = etree.SubElement(pPr, qn('a:buClr'))
            etree.SubElement(buClr, qn('a:srgbClr')).set('val', str(ROYAL))
            etree.SubElement(pPr, qn('a:buSzPct')).set('val', '110000')
            etree.SubElement(pPr, qn('a:buFont')).set('typeface', FONT)
            etree.SubElement(pPr, qn('a:buChar')).set('char', '•')
        for t, b in runs(para):
            r = p.add_run(); r.text = t
            f = r.font; f.name = FONT; f.size = Pt(size); f.italic = italic
            f.bold = bold or b
            f.color.rgb = bold_color if (b and not bold) else color
    need, widest = needed(paras, size, w - ind, line, after, bold)
    FIT.append((name, need, h, widest, w - ind))
    return tb


def picture(path, x, y, w=None, h=None, border=None, name=None):
    im = Image.open(A / path)
    ar = im.width / im.height
    if w is None:
        w = h * ar
    if h is None:
        h = w / ar
    pic = S.add_picture(str(A / path), I(x), I(y), I(w), I(h))
    if border is not None:
        pic.line.color.rgb = border; pic.line.width = Pt(3)
    if name:
        pic.name = name
    return pic, w, h


def natural(path):
    """Width and height in inches of a drawing rendered by make_assets.py (300 px per inch, so 32 pt labels)."""
    im = Image.open(A / path)
    return im.width / 300, im.height / 300


def arrow(x, y, w, h, head, color=ROYAL, shaft=0.5, name=None):
    """Right-pointing block arrow; head = length of the arrowhead in inches."""
    sh = box(x, y, w, h, color, shape=MSO_SHAPE.RIGHT_ARROW, name=name)
    sh.adjustments[0] = shaft              # shaft thickness, as a share of the arrow's height
    sh.adjustments[1] = head / min(w, h)   # OOXML measures the head against the shorter side
    return sh


def card(x, y, w, h, title, number=None):
    """White card with a navy title bar. Returns the y where the card's body starts."""
    box(x, y, w, h, WHITE, line=LINE, line_w=1.5, shape=MSO_SHAPE.RECTANGLE, name=f'card: {title}')
    bar = 1.3
    box(x, y, w, bar, NAVY, name=f'title bar: {title}')
    tx = x + 0.45
    if number is not None:
        d = 0.98
        box(x + 0.4, y + (bar - d) / 2, d, d, WHITE, shape=MSO_SHAPE.OVAL, name=f'step {number}')
        text(x + 0.4, y + (bar - d) / 2 - 0.02, d, d, str(number), HEAD, NAVY, bold=True, align=CENTER,
             anchor=MIDDLE, name=f'step {number} number')
        tx = x + 0.4 + d + 0.35
    text(tx, y, w - (tx - x) - 0.3, bar, title, HEAD, WHITE, bold=True, anchor=MIDDLE, name=f'title: {title}')
    return y + bar


def callout(x, y, w, h, msg, name):
    box(x, y, w, h, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.22, name=name)
    text(x + 0.3, y, w - 0.6, h, msg, SMALL, NAVY, bold_color=NAVY, align=CENTER, anchor=MIDDLE, name=name + ' text')


def caption(x, y, w, h, msg, align=LEFT, name=None):
    return text(x, y, w, h, msg, SMALL, GREY, bold_color=INK, align=align, after=0, line=1.0, name=name)


# ---------------------------------------------------------------------------------------------------- page
box(0, 0, W, H, BG, name='background')

# header: HIYER logo, title block, BYU Mechanical Engineering logo
HB = 5.2
box(0, 0, W, HB, NAVY, name='header')
box(0, HB, W, 0.2, ROYAL, name='header stripe')
_, lw, lh = picture('logo_hiyer.png', M, 0, h=4.1, name='HIYER logo')     # its tagline prints at about 32 pt
S[-1].top = I((HB - lh) / 2)
_, bw, bh = picture('logo_byu_me.png', 0, 0, h=3.5, name='BYU Mechanical Engineering logo')
S[-1].left, S[-1].top = I(W - M - bw), I((HB - bh) / 2)
tx0, tx1 = M + lw + 0.5, W - M - bw - 0.5
text(tx0, 0.68, tx1 - tx0, 1.3, 'The BYU Vertical Cloud Lab', TITLE, WHITE, bold=True, align=CENTER, anchor=MIDDLE,
     name='title')
text(tx0, 2.06, tx1 - tx0, 0.9, 'A lab that runs itself, inventing new metals for space', HEAD, SKY, align=CENTER,
     anchor=MIDDLE, name='subtitle')
text(tx0, 3.16, tx1 - tx0, 0.75, 'Paul Andersen', SUBHEAD, WHITE, bold=True, align=CENTER, anchor=MIDDLE,
     name='presenter')
text(tx0, 3.96, tx1 - tx0, 0.7,
     'Vertical Cloud Lab  ·  Department of Mechanical Engineering  ·  Brigham Young University', SMALL, WHITE,
     align=CENTER, anchor=MIDDLE, name='affiliation')

# rows
R1y, R1h = HB + 0.2 + 0.55, 9.4
R2y = R1y + R1h + 0.6
FOOT = 2.2
R2h = H - FOOT - 0.55 - R2y
CW = (W - 2 * M - GAP) / 2

# ---- card A: what the lab is
x, y0 = M, card(M, R1y, CW, R1h, 'What Is the Vertical Cloud Lab?')
_, iw, ih = picture('vertical_lab_render.jpg', 0, 0, w=12.9, name='vertical lab render')
S[-1].left, S[-1].top = I(x + CW - 0.45 - iw), I(y0 + 0.45)
caption(x + CW - 0.45 - iw, y0 + 0.45 + ih + 0.12, iw, 0.65, '3-D design study of the BYU Vertical Cloud Lab',
        name='render caption')
text(x + 0.45, y0 + 0.4, CW - 0.45 - iw - 0.9, R1h - 1.3 - 0.8, [
    'The Vertical Cloud Lab is a laboratory designed to **run automatically, without the scientist needing to be '
    'there.** Robots move the samples and run the machines, and an AI picks the next experiment.',
    '**Vertical:** instruments are stored in tall towers that bring each one to a robot, saving floor space.',
    '**Cloud:** scientists send requests and watch the results from anywhere.',
], SMALL, after=18, name='intro text')

# ---- card B: the goal and the tests running now
x, y0 = M + CW + GAP, card(M + CW + GAP, R1y, CW, R1h, 'Our Goal: New Metals for Space')
cap_h = 0.6
ph = R1y + R1h - 0.45 - cap_h - 0.1 - (y0 + 0.45)
_, dw, dh = picture('powder_doser.jpg', 0, 0, h=ph, name='powder doser photo')
dx = x + CW - 0.45 - dw
S[-1].left, S[-1].top = I(dx), I(y0 + 0.45)
caption(dx - 0.4, y0 + 0.45 + dh + 0.1, dw + 0.8, cap_h, 'Our robotic powder doser', align=CENTER,
        name='doser caption')
tw = dx - x - 0.45 - 0.55
goal = ('Rockets and satellites need parts that are **light and strong**. Metal 3D printing can build them in one '
        'piece, but only a few aluminum alloys print well, and many rely on rare, imported elements. '
        '**Our goal is to create new metal alloys and test them for use in parts for the space program.**')
gh = needed(goal, SMALL, tw)[0] + 0.1
text(x + 0.45, y0 + 0.4, tw, gh, goal, SMALL, name='goal text')
ty = y0 + 0.4 + gh + 0.3
text(x + 0.45, ty, tw, 0.75, 'Tests running now', SUBHEAD, ROYAL, bold=True, name='tests heading')
text(x + 0.45, ty + 0.85, tw, R1y + R1h - 0.4 - ty - 0.85, [
    '**Atomizer runs:** melting metal and turning it into powder',
    '**Robotic powder doser:** an AI agent weighs out alloy powders',
    '**Electron microscope:** checks the size and shape of each powder',
    '**Pull tests:** 3D-printed aluminum bars stretched until they break',
    '**AI alloy search:** computer models pick which of 15 elements to mix next',
], SMALL, bullets=True, after=8, name='tests list')

# ---- the three steps
SG = 1.8                     # gap between the step cards, where the arrows go
SW = (W - 2 * M - 2 * SG) / 3
xs = [M + k * (SW + SG) for k in range(3)]
TW = 8.0                     # width of each step's text column
PW = SW - 0.9 - TW - 0.3     # and of its photo column
TOP_H = 5.75                 # height of the text-and-photo block at the top of each step
CAP_H = 1.1                  # two lines of caption
CALL_H = 1.2                 # the fact at the bottom of each step


def step(i, title, body, photo, photo_cap):
    """Card with the step's text and photo at the top. Returns x, the body's top, and the band left for a figure."""
    x = xs[i]
    y0 = card(x, R2y, SW, R2h, title, number=i + 1)
    text(x + 0.45, y0 + 0.4, TW, TOP_H, body, SMALL, after=12, name=f'step {i + 1} text')
    im = Image.open(A / photo)
    pw = min(PW, (TOP_H - 0.15 - CAP_H) * im.width / im.height)
    px = x + SW - 0.45 - PW + (PW - pw) / 2
    _, pw, ph = picture(photo, px, y0 + 0.45, w=pw, name=f'step {i + 1} photo')
    caption(x + SW - 0.45 - PW - 0.2, y0 + 0.45 + ph + 0.1, PW + 0.4, CAP_H, photo_cap, align=CENTER,
            name=f'step {i + 1} photo caption')
    return x, y0, (y0 + 0.4 + TOP_H + 0.25, R2y + R2h - 0.45 - CALL_H - 0.3)


def fact(x, msg, name):
    callout(x + 0.45, R2y + R2h - 0.45 - CALL_H, SW - 0.9, CALL_H, msg, name)


# step 1: atomizer
x, y0, (f0, f1) = step(0, 'Make the Powder: The Atomizer',
                       ['**Aluminum rods filled with other metals** (weighed out by our robotic powder doser) are '
                        'melted into **liquid metal.** The liquid **drips onto a plate that vibrates 40,000 times a '
                        'second,** which shakes it apart into tiny droplets. They **cool into round grains of new '
                        'metal powder** before they land.'],
                       'atomizer_machine.jpg', 'Our ultrasonic atomizer')
fg = 1.05                    # gap between the frames, for the arrows
fw = (SW - 0.9 - 2 * fg) / 3
fh = fw / (Image.open(A / 'atom_melt.jpg').width / Image.open(A / 'atom_melt.jpg').height)
lab_h = 1.1
fy = f0 + (f1 - f0 - (fh + 0.12 + lab_h)) / 2
frames = [('atom_melt.jpg', '**Melt**', 'rods + metals'),
          ('atom_drip.jpg', '**Drip & shake**', 'on the vibrating plate'),
          ('atom_powder.jpg', '**New metal powder!**', 'under a microscope')]
for k, (f, t1, t2) in enumerate(frames):
    fx = x + 0.45 + k * (fw + fg)
    picture(f, fx, fy, w=fw, h=fh, name=f'atomizer frame {k + 1}')
    text(fx - fg / 2 + 0.05, fy + fh + 0.12, fw + fg - 0.1, lab_h, [t1, t2], SMALL, INK, bold_color=NAVY,
         align=CENTER, after=0, line=1.0, name=f'atomizer frame {k + 1} label')
    if k < 2:
        arrow(fx + fw + 0.12, fy + fh / 2 - 0.55, fg - 0.24, 1.1, 0.5, name=f'atomizer arrow {k + 1}')
fact(x, 'Each grain is **smaller than a grain of salt.**', 'fact 1')

# step 2: printer
x, y0, (f0, f1) = step(1, 'Print the Parts: Laser Powder Bed',
                       ['The powder is taken to a **laser powder-bed printer** and spread in a thin layer. A **laser '
                        'melts the powder** wherever the part should be, **fusing it into solid metal.** The plate '
                        'lowers, a new layer is spread, and the parts **grow layer by layer.**'],
                       'coupons_plate.jpg', ['Test bars printed', 'from aluminum powder'])
bw2, bh2 = natural('powder_bed.png')
picture('powder_bed.png', x + (SW - bw2) / 2, f0 + (f1 - f0 - bh2) / 2, w=bw2, h=bh2, name='powder bed drawing')
fact(x, 'Each layer is **thinner than a sheet of paper.**', 'fact 2')

# step 3: tests -> space
x, y0, (f0, f1) = step(2, 'Test the Parts: Shear & Stress',
                       ['Printed bars go through **stress tests (pulling)** and **shear tests (sliding)** until they '
                        'break. The machine **records the force and stretch,** showing how strong each alloy is. The '
                        'results are saved, and **the best alloys move on to testing for the space program.**'],
                       'coupons_broken.jpg', ['Our printed bars', 'after pull tests'])
sw_, sh_ = natural('stress_test.png')
picture('stress_test.png', x + 0.45, f0 + (f1 - f0 - sh_) / 2, w=sw_, h=sh_, name='stress test drawing')
rb, rl = 4.9, 0.65           # rocket badge, and its label under it
rx = x + SW - 0.45 - rb
ry = f0 + (f1 - f0 - (rb + 0.1 + rl)) / 2
picture('rocket_badge.png', rx, ry, w=rb, name='rocket badge')
text(rx - 0.4, ry + rb + 0.1, rb + 0.8, rl, 'Space-program testing', SMALL, NAVY, bold=True, align=CENTER,
     name='rocket label')
ax0, ax1 = x + 0.45 + sw_ + 0.2, rx - 0.25
arrow(ax0, ry + rb / 2 - 0.75, ax1 - ax0, 1.5, 1.0, shaft=0.46, name='to space arrow')
text(ax0 - 0.2, ry + rb / 2 - 0.75 - 1.2, ax1 - ax0 + 0.4, 1.1, ['**Best**', '**alloys**'], SMALL, NAVY,
     align=CENTER, anchor=BOTTOM, after=0, line=0.95, name='to space label')
fact(x, 'A printed bar **¼ inch thick held about 3,000 lb!**', 'fact 3')

# arrows between the steps
for k, lab in enumerate(['powder', 'parts']):
    gx = xs[k] + SW
    arrow(gx + 0.2, R2y + R2h / 2 - 1.0, SG - 0.4, 2.0, 0.8, name=f'step arrow {k + 1}')
    text(gx, R2y + R2h / 2 - 1.0 - 0.8, SG, 0.65, lab, SMALL, NAVY, bold=True, align=CENTER, anchor=BOTTOM,
         name=f'step arrow {k + 1} label')

# footer: the professors (bottom left), thanks, and the lab's logo, link and QR code (bottom right)
fy = H - FOOT
box(0, fy, W, FOOT, NAVY, name='footer')
PROF_W = 13.2
text(M, fy, PROF_W, FOOT, ['**Professors**', 'Sam Charles  ·  Will Mulberry  ·  Luke Winters  ·  Sterling Baird'],
     SMALL, WHITE, bold_color=SKY, anchor=MIDDLE, after=6, line=1.0, name='professors')
q = 1.6
picture('qr_lab_site.png', W - M - q, fy + (FOOT - q) / 2, w=q, name='QR code: lab website')
xr, link_w = W - M - q - 0.4, 8.2            # right edge and width of the logo-and-link block
_, vw, vh = picture('vcl_lockup_white.png', 0, 0, h=0.83, name='Vertical Cloud Lab logo')   # 32 pt lettering
blk = vh + 0.15 + 0.6
S[-1].left, S[-1].top = I(xr - vw), I(fy + (FOOT - blk) / 2)
text(xr - link_w, fy + (FOOT - blk) / 2 + vh + 0.15, link_w, 0.6, '**Learn more:** vertical-cloud-lab.github.io',
     SMALL, WHITE, bold_color=SKY, align=RIGHT, name='footer link')
ack0 = M + PROF_W + 0.9
text(ack0, fy, xr - link_w - 0.9 - ack0, FOOT,
     'Thanks to HIYER and the BYU Department of Mechanical Engineering. Photos and renders: BYU Vertical Cloud Lab. '
     'Test bars printed at the University of Utah.', SMALL, SKY, anchor=MIDDLE, after=0, line=1.0,
     name='acknowledgments')

prs.save(OUT)
print('wrote', OUT.name, f'{W} x {H} in,', len(S), 'objects')

# report: every text box's size, and any its words might overflow
sizes = sorted({r.font.size.pt for sh in S if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs})
print('type sizes used (pt):', ', '.join(f'{s:g}' for s in sizes))
bad = [(n, nd, h, wd, av) for n, nd, h, wd, av in FIT if nd > h + 0.01 or wd > av + 0.01]
for n, nd, h, wd, av in bad:
    print(f'  may overflow: {n!r}: needs {nd:.2f} in of {h:.2f} in' + (f'; a word is {wd:.2f} in wide of {av:.2f}' if wd > av else ''))
print('all text fits its box' if not bad else f'{len(bad)} text box(es) to check')
