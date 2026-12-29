# QR code: the tri-star dosing animation

Scanning the code opens only the animation (35 s, no sound), in the phone's own
video player:

<https://vertical-cloud-lab.github.io/powder-doser/static/videos/tristar_dosing.mp4>

- **Where it lives.** The lab's project page serves
  `docs/static/videos/tristar_dosing.mp4` at that address. The video is #204's
  `renders/dosing_animation.mp4` (`animate_dosing.py`, `71486e8`), byte for byte.
- **When it goes live.** Only once the file is on `main`:
  `.github/workflows/pages.yml` deploys `docs/static/` on every push to `main`
  that touches it. Until then the link returns 404. Check it before printing:
  `python design/multi-auger-fixed-base/qr_code.py --check-live`.
- **Keep the file's name and path.** A printed code can't be changed. A new
  version of the animation can replace the file under the same name.

| File | What it is |
|---|---|
| `qr_dosing_animation.svg` | The code alone, as vectors. In PowerPoint: *Insert > Pictures*. It comes in at 6.75 cm square, including its white margin; resize it freely. |
| `qr_dosing_animation.png` | The code alone: 900 px, which is 3 in (7.6 cm) at 300 dpi, including its white margin. |
| `qr_tile.png` | The code beside a still from the animation, with a caption and the link. 8.4 × 4.6 in at 300 dpi; the code is 6.3 cm wide. |
| `qr_scan_test.png` | The scan test below. |
| `qr.json` | The link, the code (version 5, error correction M, 37 × 37 modules), what each file decodes to, and the scan test. |

## How big to print it

The scan test films the code with a simulated phone camera (1920 px wide, 66°
field of view), from 0.3 to 3 m, eight tries each, with a few degrees of turn,
up to about 20° of tilt, a little blur, noise and JPEG. "Reads" means at least
7 tries in 8, and at every nearer distance too.

| Code width (without the white margin) | zbar reads it out to | OpenCV reads it out to |
|---|---|---|
| 3 cm | 0.3 m | 0.3 m |
| 4 cm | 0.5 m | 0.3 m |
| 5 cm | 0.75 m | 0.5 m |
| 6 cm | 0.75 m | 0.5 m |
| 8 cm | 1.25 m | 0.75 m |
| 10 cm | 1.5 m | 1.25 m |

- **Print it 5–6 cm wide** for people standing at the poster.
- **Print it 8–10 cm wide** if they should be able to scan it from a metre or
  more away.
- Phone scanners usually do better than zbar or OpenCV, so these distances are
  on the safe side. The test doesn't model glare or dim light, so a matte print
  helps.
- Keep the white margin round it (4 modules, the standard's minimum). Don't
  print it on a coloured or busy background.

## Rebuild

```bash
pip install segno numpy pillow matplotlib opencv-python-headless pyzbar cairosvg   # and libzbar0
python design/multi-auger-fixed-base/qr_code.py                 # about 10 s
python design/multi-auger-fixed-base/qr_code.py --check-live    # also fetch the link and compare it with the file
python design/multi-auger-fixed-base/qr_code.py --url URL --stem qr_other   # the same for another link
```
