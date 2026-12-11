# Builds every picture the HIYER poster uses, into ../assets/.
#
#   python scripts/make_assets.py            # fetch the pinned sources with `gh`, crop them, render the drawings
#   python scripts/make_assets.py --offline  # reuse the sources already in /tmp/hiyer-src
#   python scripts/make_assets.py powder drawings   # only these steps (photos, powder, logos, qr, drawings)
#
# Photos come from the lab's other public repositories, pinned to the commits in SOURCES below. The drawings
# (powder bed, stress test, rocket badge) are SVG files in ../svg/, rendered to PNG with headless Chrome.
import os, subprocess, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent.parent
ASSETS = HERE / 'assets'
SRC = pathlib.Path('/tmp/hiyer-src')
ASSETS.mkdir(exist_ok=True)
SRC.mkdir(exist_ok=True)

DAL, VCL, WEB, WET = ('digital-alloy-lab', 'byu-vcl', 'vertical-cloud-lab.github.io', 'digital-wetlab')
SOURCES = {  # local name: (repo, commit, path)
    'dal_teaser.jpg': (DAL, '5502b951aa3ee306bd1080b071701e3752467327', 'docs/static/images/teaser.jpg'),
    'dal_firstrun.jpg': (DAL, '5502b951aa3ee306bd1080b071701e3752467327', 'docs/static/images/yt_firstrun.jpg'),
    'sem_200x.png': (DAL, '9ae2c34', 'preliminary-data/sem-eds-atomized-powders/nab-c63000-k7m2q9/sem_200x.png'),
    'powder_sem_bar.jpg': (DAL, '5502b951aa3ee306bd1080b071701e3752467327', 'docs/static/images/powder_sem.jpg'),
    'coupons_plate.jpg': (DAL, '9ae2c34', 'preliminary-data/tensile-alsi10mg-utah/coupons-on-build-plate.jpg'),
    'coupons_broken.jpg': (DAL, '9ae2c34', 'preliminary-data/tensile-alsi10mg-utah/coupons-after-test.jpg'),
    'vl_teaser.jpg': (VCL, '2e2839890555ad2ed6bb0525bd56619066ac73c8', 'docs/vertical-lab/static/images/teaser.jpg'),
    'vcl_lockup.png': (WEB, 'f2c489ab3adb056d96c8ab31c16222aa634ceb9c', 'docs/static/images/vcl-lockup.png'),
    'logo_hiyer.png': (WET, 'a2b2be6b22cec884233770b15d4cecdeeb0187c9', 'docs/hiyer-poster-2026/assets/logo_hiyer.png'),
    'logo_byu_me.png': (WET, 'a2b2be6b22cec884233770b15d4cecdeeb0187c9', 'docs/hiyer-poster-2026/assets/logo_byu_me.png'),
}


def fetch():
    for name, (repo, sha, path) in SOURCES.items():
        out = SRC / name
        if out.exists() and out.stat().st_size:
            continue
        with open(out, 'wb') as f:
            subprocess.run(['gh', 'api', f'repos/vertical-cloud-lab/{repo}/contents/{path}?ref={sha}',
                            '-H', 'Accept: application/vnd.github.raw'], stdout=f, check=True)


def save_jpg(im, name, q=92):
    im.convert('RGB').save(ASSETS / name, quality=q, subsampling=0)


def upscale(im, factor):
    """Lanczos upscale plus a light unsharp mask, so low-resolution video frames print smoothly."""
    w, h = im.size
    return im.resize((round(w * factor), round(h * factor)), Image.LANCZOS).filter(
        ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def photos():
    # The vertical cloud lab design study (byu-vcl's vertical-lab page): drop the clip's title, slide counter
    # and caption bar.
    vl = Image.open(SRC / 'vl_teaser.jpg').convert('RGB').crop((0, 44, 1280, 640))
    save_jpg(upscale(vl, 2), 'vertical_lab_render.jpg')

    # Atomizer frames from digital-alloy-lab's teaser: three 420 px panels with 10 px gaps; cut above the labels.
    t = Image.open(SRC / 'dal_teaser.jpg').convert('RGB')
    save_jpg(upscale(t.crop((0, 0, 420, 596)), 2.5), 'atom_melt.jpg')
    save_jpg(upscale(t.crop((430, 0, 850, 596)), 2.5), 'atom_drip.jpg')

    # The atomizer itself (first run, digital-alloy-lab yt_firstrun): chamber and generator, without the HMI
    # screen (it reflects a person) and the shoulder in the bottom-left corner.
    fr = Image.open(SRC / 'dal_firstrun.jpg').convert('RGB').crop((70, 40, 760, 700))
    save_jpg(upscale(fr, 2), 'atomizer_machine.jpg')

    # The powder doser (this repo's project page teaser, 30 Sep 2026): the fixed camera's half of the frame, the doser
    # over the balance, above the clip's speed mark.
    REPO = HERE.parent.parent
    dz = Image.open(REPO / 'docs/static/images/teaser_al4047_dose.jpg').convert('RGB').crop((726, 0, 1280, 676))
    save_jpg(upscale(dz, 2), 'powder_doser.jpg')

    # Printed test bars on the build plate (University of Utah, April 2026): cut to the plate.
    cp = Image.open(SRC / 'coupons_plate.jpg').convert('RGB').crop((0, 250, 900, 1010))
    save_jpg(upscale(cp, 1.6), 'coupons_plate.jpg')

    # The five bars after the pull tests at BYU: cut to the bars. The red tape label sits in the top-left corner
    # of the cut; cover it with a patch of the same table, taken from the same rows right of the bars.
    orig = Image.open(SRC / 'coupons_broken.jpg').convert('RGB')
    X0, Y0 = 215, 300
    cb = orig.crop((X0, Y0, 775, 990))
    a = np.array(cb).astype(int)
    red = (a[..., 0] > 120) & (a[..., 0] - a[..., 1] > 50)
    ys, xs = np.where(red)
    if len(xs):
        x1, y1 = xs.max() + 10, ys.max() + 10
        cb.paste(orig.crop((790, Y0, 790 + x1, Y0 + y1)), (0, 0))
    save_jpg(upscale(cb, 1.6), 'coupons_broken.jpg')


def powder():
    # The powder: the full-resolution SEM frame, cut to the same portrait shape as the two atomizer frames, with a
    # 100 um scale bar sized from the 200 um bar digital-alloy-lab drew on its 1200 px copy. The bar and its label sit
    # in a black band along the bottom; the label is 32 pt on the poster, where build_poster.py prints this frame
    # FRAME_IN wide (its `fw`).
    FRAME_IN = 3.73
    b = np.array(Image.open(SRC / 'powder_sem_bar.jpg').convert('L'))
    rows = [y for y in range(700, 801) if (b[y, 1000:1200] > 240).sum() > 80]
    bar = b[rows[len(rows) // 2], 1000:1200] > 240
    um_per_px_1200 = 200 / bar.sum()
    um_per_px = um_per_px_1200 * 1200 / 1800
    sem = Image.open(SRC / 'sem_200x.png').convert('RGB')
    w = round(1170 * 420 / 596)
    sem = sem.crop((300, 15, 300 + w, 15 + 1170))
    d = ImageDraw.Draw(sem)
    L = round(100 / um_per_px)
    size = round(32 / 72 * sem.width / FRAME_IN)    # 32 pt, in pixels of this crop
    font = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', size)
    band = round(size * 1.6)
    yc = sem.height - band / 2
    d.rectangle((0, sem.height - band, sem.width, sem.height), fill=(0, 0, 0))
    x_text = sem.width - round(size * 0.35) - d.textlength('100 µm', font=font)
    d.text((x_text, yc), '100 µm', font=font, fill='white', anchor='lm')
    x_bar = x_text - round(size * 0.35)
    d.rectangle((x_bar - L, yc - 8, x_bar, yc + 8), fill='white')
    save_jpg(upscale(sem, 1.25), 'atom_powder.jpg')
    print(f'SEM: {um_per_px:.3f} um/px, 100 um bar = {L} px, label {size} px')


def logos():
    for n in ('logo_hiyer.png', 'logo_byu_me.png'):
        Image.open(SRC / n).convert('RGBA').save(ASSETS / n)
    # The lab's one-line lockup is black on white: make a white-on-transparent copy for the navy bands.
    lk = Image.open(SRC / 'vcl_lockup.png').convert('L')
    alpha = Image.eval(lk, lambda v: 255 - v)
    white = Image.new('RGBA', lk.size, (255, 255, 255, 0))
    white.putalpha(alpha)
    white.crop(white.getbbox()).save(ASSETS / 'vcl_lockup_white.png')


def qr():
    import segno
    segno.make('https://vertical-cloud-lab.github.io/', error='m').save(
        ASSETS / 'qr_lab_site.png', scale=24, border=2, dark='#002E5D', light='#FFFFFF')


def drawings():
    """Render each SVG in ../svg at its own pixel size with headless Chrome (transparent background)."""
    import re
    for svg in sorted((HERE / 'svg').glob('*.svg')):
        text = svg.read_text()
        w, h = (int(float(v)) for v in re.search(r'width="([\d.]+)"\s+height="([\d.]+)"', text).groups())
        page = pathlib.Path('/tmp') / f'{svg.stem}.html'
        page.write_text('<html><head><style>html,body{margin:0;background:transparent}</style></head><body>'
                        + text + '</body></html>')
        out = ASSETS / f'{svg.stem}.png'
        subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
                        '--default-background-color=00000000', f'--window-size={w},{h}',
                        f'--screenshot={out}', page.as_uri()], check=True, capture_output=True)
        print('rendered', out.name, Image.open(out).size)


if __name__ == '__main__':
    if '--offline' not in sys.argv:
        fetch()
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    for step in (only or ['photos', 'powder', 'logos', 'qr', 'drawings']):
        globals()[step]()
