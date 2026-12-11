#!/usr/bin/env python3
"""Record an HTML animation to MP4 (and a GIF preview and stills), frame by frame.

The page must define
    window.DURATION      length in seconds
    window.renderAt(t)   draw the frame at time t (seconds); may return a Promise
and lay itself out at 1920 x 1080 CSS px. Time is virtual: every frame is drawn on request and
screenshotted, so the video is smooth whatever the machine's speed.

    python record.py continuous_dosing.html                     # -> media/continuous_dosing.mp4
    python record.py continuous_dosing.html --fps 30 --gif --stills 5,20,41
    python record.py prompt_to_outcome.html --start 10 --end 20  # a slice, for checking

Needs: pip install playwright imageio-ffmpeg pillow, and Chrome (CHROME=/usr/bin/google-chrome)
or `playwright install chromium`.
"""
import argparse
import os
import pathlib
import subprocess

from playwright.sync_api import sync_playwright

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:  # fall back to ffmpeg on PATH
    FFMPEG = "ffmpeg"

CHROMES = ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"]


def launch(p):
    for path in [os.environ.get("CHROME")] + CHROMES:
        if path and os.path.exists(path):
            return p.chromium.launch(executable_path=path)
    return p.chromium.launch()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--out", help="output folder (default: media/ next to the HTML)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--crf", type=int, default=20)
    ap.add_argument("--gif", action="store_true", help="also write a 720 px, 6 fps GIF preview (from the MP4)")
    ap.add_argument("--stills", default="", help="comma-separated times (s) to save as PNG stills")
    a = ap.parse_args()

    src = pathlib.Path(a.html).resolve()
    out = pathlib.Path(a.out).resolve() if a.out else src.parent / "media"
    out.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    stills = [float(s) for s in a.stills.split(",") if s.strip()]

    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": a.width, "height": a.height})
        page.add_init_script("window.__RECORDING__ = true")
        page.goto(src.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready.then(() => true)")
        page.wait_for_function("typeof window.renderAt === 'function' && window.DURATION > 0")
        if page.evaluate("typeof window.ready") == "function":
            page.evaluate("window.ready()")
        duration = page.evaluate("window.DURATION")
        end = min(a.end, duration) if a.end else duration
        n = int(round((end - a.start) * a.fps))
        mp4 = out / (f"{stem}.mp4" if not (a.start or a.end) else f"{stem}_{a.start:g}-{end:g}.mp4")
        ff = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(a.fps),
                               "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(a.crf),
                               "-preset", "medium", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
        for i in range(n):
            t = a.start + i / a.fps
            page.evaluate("t => window.renderAt(t)", t)
            png = page.screenshot(type="jpeg", quality=94)  # JPEG frames: about 3x faster than PNG to grab
            ff.stdin.write(png)
            if i % (a.fps * 5) == 0:
                print(f"  {t:6.1f} / {end:.1f} s", flush=True)
        ff.stdin.close()
        ff.wait()
        for s in stills:
            page.evaluate("t => window.renderAt(t)", s)
            page.screenshot(path=str(out / f"{stem}_t{s:05.1f}.png"))
        browser.close()

    if a.gif:
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp4), "-vf",
                        "fps=6,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];"
                        "[b][p]paletteuse=dither=none:diff_mode=rectangle", str(mp4.with_suffix(".gif"))], check=True)
    print(f"{n} frames, {end - a.start:.1f} s -> {mp4}")


if __name__ == "__main__":
    main()
