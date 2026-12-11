# Builds the HIYER poster on the BYU Vertical Cloud Lab as one 48 x 36 in PowerPoint slide.
# Every box of text, photo, arrow and badge is its own PowerPoint object, so all of it can be edited in PowerPoint.
#
#   python scripts/build_poster.py                       # -> HIYER_poster_Vertical_Cloud_Lab.pptx
#
# Pictures come from ../assets (scripts/make_assets.py). Text is Arial, which LibreOffice draws with Liberation
# Sans (same widths), so the preview wraps lines where PowerPoint does.
import pathlib, re
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent.parent
A = HERE / 'assets'
OUT = HERE / 'HIYER_poster_Vertical_Cloud_Lab.pptx'

hexrgb = RGBColor.from_string
NAVY, ROYAL, WHITE = hexrgb('002E5D'), hexrgb('0062B8'), hexrgb('FFFFFF')
INK, GREY, PALE, BG, LINE = hexrgb('1B2A3A'), hexrgb('4A5868'), hexrgb('DCE8F5'), hexrgb('EDF2F8'), hexrgb('C5D5E6')
SKY = hexrgb('A9CBEF')       # light blue for text on navy
FONT = 'Arial'
W, H = 48, 36
I = Inches

prs = Presentation()
prs.slide_width, prs.slide_height = I(W), I(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
S = slide.shapes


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


def runs(text):
    """'plain **bold** plain' -> [(text, bold)]."""
    return [(p, i % 2 == 1) for i, p in enumerate(text.split('**')) if p]


def text(x, y, w, h, paras, size=32, color=INK, bold_color=NAVY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         bold=False, after=14, line=1.05, bullets=False, name=None, italic=False):
    """paras: list of strings with **bold** spans (or one string). Bold spans are coloured bold_color."""
    tb = S.add_textbox(I(x), I(y), I(w), I(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for k, para in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(after if k < len(paras) - 1 else 0)
        if bullets:
            pPr = p._p.get_or_add_pPr()
            ind = Inches(0.42)
            pPr.set('marL', str(ind)); pPr.set('indent', str(-ind))
            for tag in ('a:buClr', 'a:buSzPct', 'a:buFont', 'a:buChar'):
                pass
            buClr = etree.SubElement(pPr, qn('a:buClr'))
            etree.SubElement(buClr, qn('a:srgbClr')).set('val', str(ROYAL))
            etree.SubElement(pPr, qn('a:buSzPct')).set('val', '110000')
            bf = etree.SubElement(pPr, qn('a:buFont')); bf.set('typeface', FONT)
            etree.SubElement(pPr, qn('a:buChar')).set('char', '•')
        for t, b in runs(para):
            r = p.add_run(); r.text = t
            f = r.font; f.name = FONT; f.size = Pt(size); f.italic = italic
            f.bold = bold or b
            f.color.rgb = bold_color if (b and not bold) else color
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
        c = box(x + 0.4, y + (bar - d) / 2, d, d, WHITE, shape=MSO_SHAPE.OVAL, name=f'step {number}')
        text(x + 0.4, y + (bar - d) / 2 - 0.02, d, d, str(number), 44, NAVY, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)
        tx = x + 0.4 + d + 0.35
    text(tx, y, w - (tx - x) - 0.3, bar, title, 44, WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE, name=f'title: {title}')
    return y + bar


def callout(x, y, w, h, msg, name):
    box(x, y, w, h, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.22, name=name)
    text(x + 0.35, y, w - 0.7, h, msg, 28, NAVY, bold_color=NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
         name=name + ' text')


def caption(x, y, w, h, msg, align=PP_ALIGN.LEFT, size=22):
    return text(x, y, w, h, msg, size, GREY, bold_color=INK, align=align, after=0, line=1.0)


# ---------------------------------------------------------------------------------------------------- page
box(0, 0, W, H, BG, name='background')

# header
HB = 6.9
box(0, 0, W, HB, NAVY, name='header')
box(0, HB, W, 0.2, ROYAL, name='header stripe')
_, lw, lh = picture('logo_hiyer.png', 0.9, 0, h=4.25, name='HIYER logo')
S[-1].top = I((HB - lh) / 2)
_, bw, bh = picture('logo_byu_me.png', 0, 0, h=4.0, name='BYU Mechanical Engineering logo')
S[-1].left, S[-1].top = I(W - 0.9 - bw), I((HB - bh) / 2)
tx0, tx1 = 0.9 + lw + 0.5, W - 0.9 - bw - 0.5
text(tx0, 0.75, tx1 - tx0, 2.0, 'The BYU Vertical Cloud Lab', 112, WHITE, bold=True, align=PP_ALIGN.CENTER,
     anchor=MSO_ANCHOR.MIDDLE, name='title')
text(tx0, 2.85, tx1 - tx0, 1.0, 'A lab that runs itself, inventing new metals for space', 54, SKY,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name='subtitle')
text(tx0, 4.25, tx1 - tx0, 1.7,
     ['Paul Andersen', 'Vertical Cloud Lab  ·  Department of Mechanical Engineering  ·  Brigham Young University'],
     34, WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, after=6, name='authors')
S[-1].text_frame.paragraphs[0].runs[0].font.bold = True

# rows
M, GAP = 0.9, 0.8
R1y, R1h = HB + 0.2 + 0.6, 9.55
R2y = R1y + R1h + 0.7
FOOT = 1.75
R2h = H - FOOT - 0.6 - R2y
CW = (W - 2 * M - GAP) / 2

# ---- card A: what the lab is
x, y0 = M, card(M, R1y, CW, R1h, 'What Is the Vertical Cloud Lab?')
_, iw, ih = picture('vertical_lab_render.jpg', 0, 0, w=12.9, name='vertical lab render')
S[-1].left, S[-1].top = I(x + CW - 0.45 - iw), I(y0 + 0.45)
caption(x + CW - 0.45 - iw, y0 + 0.45 + ih + 0.15, iw, 1.2,
        '3-D design study of the BYU Vertical Cloud Lab: instruments stored on trays in vertical lift towers, '
        'run by robot arms on mobile bases.')
text(x + 0.45, y0 + 0.4, CW - 0.45 - iw - 0.9, R1h - 1.3 - 0.8, [
    'The Vertical Cloud Lab is a laboratory designed to **run automatically, without the scientist needing to be '
    'there.** Robots move the samples and run the machines, and an AI picks the next experiment.',
    '**Vertical:** instruments are stored in tall towers that bring each one to a robot, saving floor space.',
    '**Cloud:** scientists send requests and watch the results from anywhere.',
], 32, after=18, name='intro text')

# ---- card B: the goal and the tests running now
x, y0 = M + CW + GAP, card(M + CW + GAP, R1y, CW, R1h, 'Our Goal: New Metals for Space')
ph = R1y + R1h - 0.45 - 0.75 - (y0 + 0.45)
_, dw, dh = picture('powder_doser.jpg', 0, 0, h=ph, name='powder doser photo')
dx = x + CW - 0.45 - dw
S[-1].left, S[-1].top = I(dx), I(y0 + 0.45)
caption(dx - 1.0, y0 + 0.45 + dh + 0.1, dw + 1.0, 0.7, 'Our robotic powder doser at work', align=PP_ALIGN.CENTER)
tw = dx - x - 0.45 - 0.55
text(x + 0.45, y0 + 0.4, tw, 2.9,
     'Rockets and satellites need parts that are **light and strong**. Metal 3D printing can build them in one '
     'piece, but only a few aluminum alloys print well, and many rely on rare, imported elements. '
     '**Our goal is to create new metal alloys and test them for use in parts for the space program.**',
     32, name='goal text')
ty = y0 + 3.45
text(x + 0.45, ty, tw, 0.7, 'Tests running now', 38, ROYAL, bold=True, name='tests heading')
text(x + 0.45, ty + 0.85, tw, R1y + R1h - 0.4 - ty - 0.85, [
    '**Atomizer runs:** melting metal and turning it into powder',
    '**Robotic powder doser:** an AI agent weighs out alloy powders',
    '**Electron microscope:** checks the size and shape of each powder',
    '**Pull tests:** 3D-printed aluminum bars stretched until they break',
    '**AI alloy search:** computer models pick which of 15 elements to mix next',
], 29, bullets=True, after=8, name='tests list')

# ---- the three steps
SW = (W - 2 * M - 2 * 1.5) / 3
xs = [M, M + SW + 1.5, M + 2 * (SW + 1.5)]
TW = 8.0           # width of each step's text column
PW = SW - 0.9 - TW - 0.3
PH = 4.7          # tallest a step's photo may be


def step(i, title, body, photo, photo_cap):
    x = xs[i]
    y0 = card(x, R2y, SW, R2h, title, number=i + 1)
    text(x + 0.45, y0 + 0.4, TW, 5.6, body, 30, after=12, name=f'step {i + 1} text')
    ar = Image.open(A / photo).width / Image.open(A / photo).height
    pw = min(PW, PH * ar)
    px = x + SW - 0.45 - PW + (PW - pw) / 2
    _, pw, ph = picture(photo, px, y0 + 0.45, w=pw, name=f'step {i + 1} photo')
    caption(x + SW - 0.45 - PW, y0 + 0.45 + ph + 0.1, PW, 1.0, photo_cap, align=PP_ALIGN.CENTER)
    return x, y0


# step 1: atomizer
x, y0 = step(0, 'Make the Powder: The Atomizer',
             ['**Aluminum rods filled with other metals** (weighed out by our robotic powder doser) are melted into **liquid metal.** The liquid **drips onto '
              'a plate that vibrates 40,000 times a second,** which shakes it apart into tiny droplets. They '
              '**cool into round grains of new metal powder** before they land.'],
             'atomizer_machine.jpg', 'Our ultrasonic atomizer at BYU')
fy = y0 + 6.1
fw = (SW - 0.9 - 2 * 1.05) / 3
frames = [('atom_melt.jpg', '**Melt**\nrods + metals'),
          ('atom_drip.jpg', '**Drip & shake**\non the vibrating plate'),
          ('atom_powder.jpg', '**New metal powder!**\nseen in a microscope')]
for k, (f, lab) in enumerate(frames):
    fx = x + 0.45 + k * (fw + 1.05)
    _, _, fh = picture(f, fx, fy, w=fw, name=f'atomizer frame {k + 1}')
    t1, t2 = lab.split('\n')
    text(fx - 0.3, fy + fh + 0.12, fw + 0.6, 1.0, [t1, t2], 24, INK, bold_color=NAVY, align=PP_ALIGN.CENTER,
         after=0, line=1.0, name=f'atomizer frame {k + 1} label')
    if k < 2:
        arrow(fx + fw + 0.12, fy + fh / 2 - 0.55, 0.81, 1.1, 0.5, name=f'atomizer arrow {k + 1}')
callout(x + 0.45, R2y + R2h - 0.45 - 1.15, SW - 0.9, 1.15,
        'Each grain is **smaller than a grain of salt.**', 'fact 1')

# step 2: printer
x, y0 = step(1, 'Print the Parts: Laser Powder Bed',
             ['The powder is taken to a **laser powder-bed printer** and spread in a thin layer. A **laser melts '
              'the powder** wherever the part should be, **fusing it into solid metal.** The plate lowers, a new '
              'layer is spread, and the parts **grow layer by layer.**'],
             'coupons_plate.jpg', 'Test bars printed from aluminum powder (Univ. of Utah, 2026)')
_, bw2, bh2 = picture('powder_bed.png', 0, 0, w=SW - 1.3, name='powder bed drawing')
S[-1].left, S[-1].top = I(x + 0.65), I(y0 + 6.0)
callout(x + 0.45, R2y + R2h - 0.45 - 1.15, SW - 0.9, 1.15,
        'Each layer is **thinner than a sheet of paper.**', 'fact 2')

# step 3: tests -> space
x, y0 = step(2, 'Test the Parts: Shear & Stress',
             ['Printed bars go through **stress tests (pulling)** and **shear tests (sliding)** until they break. '
              'The machine **records the force and stretch,** showing how strong each alloy is. The results are '
              'saved, and **the best alloys move on to testing for the space program.**'],
             'coupons_broken.jpg', 'Our printed bars after pull tests at BYU')
ty0 = y0 + 6.1
avail = R2y + R2h - 0.45 - 1.15 - 0.3 - ty0
_, sw_, sh_ = picture('stress_test.png', x + 0.45, ty0, h=avail, name='stress test drawing')
rb = 4.9
rx = x + SW - 0.45 - rb
ry = ty0 + (avail - rb - 0.8) / 2
picture('rocket_badge.png', rx, ry, w=rb, name='rocket badge')
text(rx - 0.4, ry + rb + 0.1, rb + 0.8, 0.8, 'Space-program testing', 28, NAVY, bold=True, align=PP_ALIGN.CENTER,
     name='rocket label')
ax0 = x + 0.45 + sw_ + 0.2
ax1 = rx - 0.25
arrow(ax0, ry + rb / 2 - 0.75, ax1 - ax0, 1.5, 1.0, shaft=0.46, name='to space arrow')
text(ax0 - 0.2, ry + rb / 2 - 0.75 - 1.15, ax1 - ax0 + 0.4, 1.05, ['**Best**', '**alloys**'], 26, NAVY,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM, after=0, line=0.95, name='to space label')
callout(x + 0.45, R2y + R2h - 0.45 - 1.15, SW - 0.9, 1.15,
        'A printed bar **¼ inch thick held about 3,000 lb** before it broke!', 'fact 3')

# arrows between the steps
for k in range(2):
    gx = xs[k] + SW
    lab = ['powder', 'parts'][k]
    arrow(gx + 0.17, R2y + R2h / 2 - 1.0, 1.16, 2.0, 0.8, name=f'step arrow {k + 1}')
    text(gx - 0.1, R2y + R2h / 2 - 1.75, 1.7, 0.6, lab, 24, NAVY, bold=True, align=PP_ALIGN.CENTER,
         name=f'step arrow {k + 1} label')

# footer
fy = H - FOOT
box(0, fy, W, FOOT, NAVY, name='footer')
_, vw, vh = picture('vcl_lockup_white.png', M, 0, h=0.62, name='Vertical Cloud Lab logo')
S[-1].top = I(fy + (FOOT - vh) / 2)
q = 1.35
picture('qr_lab_site.png', W - M - q, fy + (FOOT - q) / 2, w=q, name='QR code: lab website')
text(W - M - q - 0.35 - 7.6, fy, 7.6, FOOT, ['**Learn more:**', 'vertical-cloud-lab.github.io'], 26, WHITE,
     bold_color=SKY, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, after=0, name='footer link')
text(M + vw + 0.8, fy, W - 2 * M - vw - 0.8 - q - 0.35 - 7.6 - 0.6, FOOT,
     'Thanks to HIYER (High Impact BYU Experiential Research) and the BYU Department of Mechanical Engineering. '
     'Photos and renders: BYU Vertical Cloud Lab. Test bars printed at the University of Utah Metal 3D Printing '
     'Core Facility.', 21, SKY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, after=0, name='acknowledgments')

prs.save(OUT)
print('wrote', OUT.name, f'{W} x {H} in,', len(S), 'objects')
