"""Where the eye lands first: the bottom-up contrast check from Edison's fourth rubber duck (edison/rubber-duck-4-print),
written again here. Each poster is shrunk to its 3 m size (600 px across the 54 in landscape, 400 x 533 px for the
portrait), a multiscale centre-surround contrast map is taken in CIELAB (after Itti, Koch & Niebur 1998), and the best
45 px window in each named region is reported. A proxy for first look, not eye tracking.

    python first_look.py ../poster-landscape-panels-b.png ../poster-portrait-panels-b.png
"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, uniform_filter

def lab(a):
    s = np.asarray(a, dtype=np.float32) / 255
    s = np.where(s <= 0.04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
    M = np.array([[.4124564, .2126729, .0193339], [.3575761, .7151522, .1191920], [.1804375, .0721750, .9503041]], np.float32)
    xyz = (s @ M) / [.95047, 1, 1.08883]
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    x, y, z = np.moveaxis(f, -1, 0)
    return np.stack((116 * y - 16, 500 * (x - y), 200 * (y - z)), axis=-1)

def contrast(img, scales=(.7, 1.5, 3.0)):
    a = lab(img)
    layers = []
    for s in scales:
        dog = gaussian_filter(a, (s, s, 0)) - gaussian_filter(a, (3 * s, 3 * s, 0))
        layers.append(np.sqrt(np.sum((dog * np.array([1, .5, .5])) ** 2, axis=-1)))
    return np.mean(layers, axis=0)

def qr_box(im, size, pad=6):
    """The QR code's box in the shrunk poster, found where it is printed (the no-video landscape has it further left),
    or None without OpenCV or a readable code."""
    try:
        import cv2
    except ImportError:
        return None
    ok, pts = cv2.QRCodeDetector().detect(np.asarray(im))
    if not ok or pts is None:
        return None
    xs, ys = pts[0][:, 0] * size[0] / im.width, pts[0][:, 1] * size[1] / im.height
    return int(xs.min()) - pad, int(ys.min()) - pad, int(xs.max()) + pad, int(ys.max()) + pad

def best(score, box):
    x0, y0, x1, y1 = box
    return float(score[y0:y1, x0:x1].max())

for path in sys.argv[1:]:
    im = Image.open(path).convert("RGB")
    land = im.width > im.height
    small = im.resize((600, 400) if land else (400, 533), Image.Resampling.LANCZOS)
    s = contrast(small)
    score = uniform_filter(s, 45, mode="constant")
    r = 22
    score[:r, :] = score[-r:, :] = -np.inf
    score[:, :r] = score[:, -r:] = -np.inf
    rois = ({"billboard": (0, 40, 225, 200), "P0": (0, 200, 225, 390), "BYU": (495, 340, 600, 400), "QR": (370, 345, 420, 395)}
            if land else
            {"billboard": (0, 0, 190, 135), "P0": (195, 0, 400, 175), "BYU": (300, 180, 400, 240), "QR": (215, 185, 260, 235)})
    rois["QR"] = qr_box(im, small.size) or rois["QR"]
    res = {k: round(best(score, b), 2) for k, b in rois.items()}
    top = max(res, key=res.get)
    print(f"{path.split('/')[-1]:45s} {res}  -> first: {top}")
