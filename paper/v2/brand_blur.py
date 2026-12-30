"""Plain Gaussian blur over brand logos, model numbers and maker's labels in photographs.

Digital Discovery's author guidelines: "Figures including logos, trademarks or brands names ...
should not be used."  Decided by Sterling on issue #239 (SUBMISSION-DECISIONS.md, item 8): blur
them with a plain, non-AI blur and say so in the captions.  The blur is PIL's
ImageFilter.GaussianBlur over a rectangle, with a slightly softened edge; nothing is generated
or filled in.  The asset files are unchanged: make_photo_figures.py and make_fig2_timeline.py
call blur_brands() on each photograph as they load it.

Boxes are (left, top, right, bottom) in pixels of each asset as stored (after EXIF rotation for
assets/photos/).  Every photograph in the paper and SI was checked on 29 Dec 2026; the ones not
listed show no logo, brand name or legible maker's label at print size.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

BOXES: dict[str, list[tuple[int, int, int, int]]] = {
    # assets/photos/ (make_photo_figures.py)
    "rig_2026-09-11.jpg": [                 # Fig. 1a, 1500 x 2000
        (445, 1770, 680, 1885),             # balance maker's logo and name
        (1120, 1585, 1275, 1660),           # balance model number and capacity
        (678, 232, 768, 350),               # solenoid maker's label (part number, CE mark)
        (980, 610, 1027, 715),              # servo brand sticker
    ],
    "video_loaded_t17.jpg": [               # Fig. 5c, 1920 x 1080 video frame
        (1285, 812, 1365, 862),             # balance maker's logo
        (1555, 810, 1655, 862),             # balance model number
    ],
    "video_fit_auger_t10.jpg": [            # Fig. 5b
        (330, 295, 395, 350),               # label on a bottle in the background
    ],
    "solenoid_bracket_2026-11-17.jpg": [    # Fig. 3a, 4032 x 3024
        (2440, 1000, 2910, 1370),           # solenoid maker's label
    ],
    # assets/timeline/ (make_fig2_timeline.py)
    "eng_rig_2026-09-11.jpg": [             # Fig. 2a, 1424 x 893
        (645, 155, 735, 275),               # solenoid maker's label
        (945, 535, 990, 645),               # servo brand sticker
    ],
    "eng_rig_2026-11-19.jpg": [             # Fig. 2a, 640 x 958
        (300, 40, 385, 100),                # solenoid maker's label
    ],
    "eng_glovebox_first_dose.jpg": [        # Fig. 2a, 1400 x 915
        (185, 580, 295, 615),               # balance maker's name
        (240, 255, 335, 295),               # balance model label
        (1150, 330, 1245, 395),             # logo on a device in the background
        (1335, 660, 1400, 745),             # logo on a second balance
    ],
    "eng_tapcollar_rig_2026-09-11.jpg": [   # Fig. 3a, 396 x 397
        (205, 160, 285, 245),               # solenoid maker's label
        (262, 262, 300, 318),               # label in the background
    ],
}


def blur_brands(im: Image.Image, name: str) -> Image.Image:
    """Return `im` with every box listed for the asset `name` blurred."""
    boxes = BOXES.get(Path(name).name)
    if not boxes:
        return im
    im = im.convert("RGB").copy()
    for left, top, right, bottom in boxes:
        radius = max(3.0, 0.2 * min(right - left, bottom - top))
        pad = int(2 * radius)
        L, T = max(left - pad, 0), max(top - pad, 0)
        R, B = min(right + pad, im.width), min(bottom + pad, im.height)
        region = im.crop((L, T, R, B)).filter(ImageFilter.GaussianBlur(radius))
        mask = Image.new("L", region.size, 0)
        ImageDraw.Draw(mask).rectangle((left - L, top - T, right - L, bottom - T), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(radius / 3))
        im.paste(region, (L, T), mask)
    return im
