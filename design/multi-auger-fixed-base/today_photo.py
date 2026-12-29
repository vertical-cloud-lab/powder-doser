"""Poster image: today's 1-auger doser on its own, with no caption (issue #204, 1 Dec 2026).

Ethan asked for an image of today's one-auger doser for the poster: no caption, just the image.

The sharpest photo of the whole doser is the one Sam Charles (swcharles) posted on 11 Sep 2026 in #156
(https://github.com/vertical-cloud-lab/powder-doser/issues/156#issuecomment-5635831808): the doser as tested in
round 2, on its platform over the beaker on the lab's A&D HR-100A. It is the photo behind the paper's Fig. 1a
(PR #209 keeps a 1500 x 2000 copy, paper/v2/assets/photos/rig_2026-09-11.jpg). This script takes the original
attachment, 3024 x 4032.

    python today_photo.py

writes
  * poster/today_1auger.jpg: the photo as posted, byte for byte. Its only EXIF tags are its orientation
    (upright), resolution and pixel size: no location, date or camera.
  * poster/today_1auger_closeup.jpg: the doser on its platform, a 4:3 crop of the same photo (2520 x 1890).

Needs Pillow. The comparison figure (comparison_figure.py) still uses the 30 Sep video frame,
poster/photo_today_1auger.jpg.
"""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTER = HERE / "poster"
URL = "https://github.com/user-attachments/assets/d8ae2e30-4e9a-4aa6-a354-e5696a74de2c"
SHA256 = "1b6778fc7294b1fd2cc87102443cf32d1b6816b2691c2cfd30d640b4455c63a6"
FULL = POSTER / "today_1auger.jpg"
CLOSEUP = POSTER / "today_1auger_closeup.jpg"
CLOSEUP_BOX = (30, 150, 2550, 2040)          # left, top, right, bottom in the 3024 x 4032 photo (4:3)


def main() -> None:
    from PIL import Image
    blob = FULL.read_bytes() if FULL.exists() else b""
    if hashlib.sha256(blob).hexdigest() != SHA256:
        with urllib.request.urlopen(URL) as r:
            blob = r.read()
        got = hashlib.sha256(blob).hexdigest()
        if got != SHA256:
            raise SystemExit(f"{URL} has changed: sha256 {got}, expected {SHA256}")
        FULL.write_bytes(blob)
    im = Image.open(FULL)
    if im.size != (3024, 4032):
        raise SystemExit(f"{FULL.name} is {im.size}, expected 3024 x 4032")
    crop = im.convert("RGB").crop(CLOSEUP_BOX)
    crop.save(CLOSEUP, quality=95, dpi=(300, 300))
    print(f"{FULL.name}: {im.size[0]} x {im.size[1]}   {CLOSEUP.name}: {crop.size[0]} x {crop.size[1]}")


if __name__ == "__main__":
    main()
