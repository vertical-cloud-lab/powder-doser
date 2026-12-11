"""Save a print-resolution still of part of an animation, for a static poster panel.

    python figure_still.py dosing_schedule.html 53 ../figures/key_figure.png --clip 880,250,1000,700 --scale 4

The animation is rendered at time t (seconds) exactly as record.py renders a frame, and the clip
(x, y, width, height, in the animation's 1920 x 1080 coordinates) is saved at --scale times that
size, so text and lines stay sharp when the panel is printed large.
Needs: pip install playwright pillow, and Chrome (CHROME=/usr/bin/google-chrome).
"""
import argparse
import pathlib

from playwright.sync_api import sync_playwright

from record import launch


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("t", type=float)
    ap.add_argument("out")
    ap.add_argument("--clip", default="0,0,1920,1080", help="x,y,w,h in the animation's pixels")
    ap.add_argument("--scale", type=float, default=3)
    a = ap.parse_args()
    x, y, w, h = (float(v) for v in a.clip.split(","))
    src = pathlib.Path(a.html).resolve()
    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=a.scale)
        page.add_init_script("window.__RECORDING__ = true")
        page.goto(src.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready.then(() => true)")
        page.wait_for_function("typeof window.renderAt === 'function' && window.DURATION > 0")
        if page.evaluate("typeof window.ready") == "function":
            page.evaluate("window.ready()")
        page.evaluate("t => window.renderAt(t)", a.t)
        page.evaluate("t => window.renderAt(t)", a.t)   # twice, so anything laid out on the first call settles
        page.screenshot(path=a.out, clip={"x": x, "y": y, "width": w, "height": h})
        browser.close()
    print(f"t = {a.t} s, clip {a.clip} at {a.scale}x -> {a.out}")


if __name__ == "__main__":
    main()
