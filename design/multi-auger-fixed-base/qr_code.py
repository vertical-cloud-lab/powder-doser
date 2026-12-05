"""QR code for the poster: the tri-star dosing animation, on the project page.

Scanning the code opens only the animation. It points straight at the MP4 that
the project page (https://vertical-cloud-lab.github.io/powder-doser/) serves
from docs/static/videos/tristar_dosing.mp4, which a phone plays in its browser's
own video player. GitHub's own links to an MP4 serve it as
application/octet-stream, so a phone downloads it instead of playing it.

The video is design/multi-auger-fixed-base/renders/dosing_animation.mp4 from
#204 (animate_dosing.py; branch claude/issue-204-20261201-0406 at 71486e8),
byte for byte. The link goes live once docs/static/videos/tristar_dosing.mp4 is
on main: .github/workflows/pages.yml deploys docs/static/ on every push to main
that touches it.

Writes, in design/multi-auger-fixed-base/poster/:
  qr_dosing_animation.svg   the code alone, vector, for PowerPoint (Insert > Pictures)
  qr_dosing_animation.png   the code alone, 300 dpi, 3 in (7.6 cm) with its quiet zone
  qr_tile.png               the code with a still from the animation and a caption, 300 dpi
  qr_scan_test.png          the scan test below, as a chart
  qr.json                   the link, the code's version and error correction, every check

Checks:
  * every output decodes (zbar and OpenCV) to exactly the link;
  * a rough scan test, to say how big to print it: the code at several printed
    sizes, seen from several distances by a phone camera filming at 1920 x 1080
    with a 66 deg field of view, with a little blur, noise, tilt and JPEG.
    A phone's own scanner is usually better than zbar or OpenCV, so the
    distances are on the safe side; glare and poor light are not modelled.
  * --check-live fetches the link and checks that it is the same playable video.

    python design/multi-auger-fixed-base/qr_code.py                # about 10 s
    python design/multi-auger-fixed-base/qr_code.py --check-live   # once the video is on main
    python design/multi-auger-fixed-base/qr_code.py --url URL --stem qr_other   # another link

Needs segno, numpy, pillow, matplotlib, opencv-python-headless, pyzbar (with
libzbar0) and cairosvg (to check the SVG).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import urllib.error
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import segno
from PIL import Image
from pyzbar import pyzbar

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
POSTER = HERE / "poster"
VIDEO = REPO / "docs" / "static" / "videos" / "tristar_dosing.mp4"
URL = "https://vertical-cloud-lab.github.io/powder-doser/static/videos/tristar_dosing.mp4"
SOURCE = dict(branch="claude/issue-204-20261201-0406", commit="71486e8",
              path="design/multi-auger-fixed-base/renders/dosing_animation.mp4",
              made_by="design/multi-auger-fixed-base/animate_dosing.py")
STILL_AT_S = 29.0                                   # all three modules dosing at once
STILL_CROP = (0, 56, 930, 656)                      # x0, y0, x1, y1: the station, without the panel

ERROR = "m"                                         # 15 % of the code can be lost
BORDER = 4                                          # quiet zone, in modules (the standard's minimum)
DPI = 300

# the poster figures' colours and font (comparison_figure.py, poster_figures.fig_cost)
INK, INK2, INK3 = "#191919", "#5c5c5c", "#767676"
ACCENT = "#6a4ce2"
FONT_DIR = Path("/tmp/fonts")
CARLITO = "https://raw.githubusercontent.com/google/fonts/main/ofl/carlito/"   # OFL; metric clone of Calibri

# the scan test
CAMERA_PX, CAMERA_HFOV_DEG = 1920, 66.0
SIZES_CM = [2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]    # the code's own width, without its quiet zone
DISTANCES_M = [0.3, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0]
TRIALS = 8                                          # random tilts, blur and noise per size and distance
RELIABLE = 7 / 8                                    # "reads reliably": at least this share of the tries
TILE_PX_PER_MODULE = 20                             # the code in the tile: 3 in (7.6 cm) with its quiet zone
BLUES = ["#f2f7fe", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]  # one-hue ramp


# --------------------------------------------------------------------------- #
# decoding
# --------------------------------------------------------------------------- #
def decode(gray: np.ndarray) -> dict:
    """What zbar and OpenCV read from a greyscale image (None if nothing)."""
    z = [s.data.decode("utf-8", "replace") for s in pyzbar.decode(Image.fromarray(gray), symbols=[pyzbar.ZBarSymbol.QRCODE])]
    try:
        o, _, _ = cv2.QRCodeDetector().detectAndDecode(gray)
    except cv2.error:
        o = ""
    return dict(zbar=z[0] if z else None, opencv=o or None)


def to_gray(path_or_img) -> np.ndarray:
    img = Image.open(path_or_img) if not isinstance(path_or_img, Image.Image) else path_or_img
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        bg = Image.new("RGBA", img.size, "white")
        img = Image.alpha_composite(bg, img)
    return np.array(img.convert("L"))


def check_file(path: Path, url: str, gray: np.ndarray | None = None) -> dict:
    got = decode(to_gray(path) if gray is None else gray)
    return dict(file=path.name, **got, ok=(got["zbar"] == url and got["opencv"] == url))


# --------------------------------------------------------------------------- #
# the code
# --------------------------------------------------------------------------- #
def make_code(url: str):
    qr = segno.make_qr(url, error=ERROR, boost_error=True)
    m = np.array([[1 if v else 0 for v in row] for row in qr.matrix], dtype=np.uint8)   # 1 = dark
    return qr, m


def bordered(m: np.ndarray, border=BORDER) -> np.ndarray:
    return np.pad(m, border, constant_values=0)


def save_code(qr, url: str, stem: str) -> list[dict]:
    n = len(qr.matrix) + 2 * BORDER
    png = POSTER / f"{stem}.png"
    scale = 20                                      # 20 px a module: 3 in at 300 dpi for a 45-module code
    qr.save(png, kind="png", scale=scale, border=BORDER, dpi=DPI)
    svg = POSTER / f"{stem}.svg"
    # 1.5 mm a module: the code is 5.55 cm wide (6.75 cm with its quiet zone); scale it freely
    qr.save(svg, kind="svg", scale=1.5, unit="mm", border=BORDER, xmldecl=True, svgns=True,
            title=f"QR code: {url}", desc="Scan to watch the new 3-auger model dose (tilt, rotate, tap)")
    import cairosvg
    raster = cairosvg.svg2png(url=str(svg), output_width=n * 16, background_color="white")
    checks = [check_file(png, url), check_file(svg, url, to_gray(Image.open(io.BytesIO(raster))))]
    for c in checks:
        print(f"  {c['file']}: zbar {'ok' if c['zbar'] == url else c['zbar']}, opencv {'ok' if c['opencv'] == url else c['opencv']}")
    return checks


# --------------------------------------------------------------------------- #
# the tile
# --------------------------------------------------------------------------- #
def font_path(bold=False) -> str:
    name = "Carlito-Bold.ttf" if bold else "Carlito-Regular.ttf"
    p = FONT_DIR / name
    if not p.exists():
        try:
            FONT_DIR.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(CARLITO + name, p)
        except Exception:                                    # noqa: BLE001  (fall back to DejaVu)
            return "/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if bold else "") + ".ttf"
    return str(p)


def still() -> np.ndarray:
    cap = cv2.VideoCapture(str(VIDEO))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(STILL_AT_S * cap.get(cv2.CAP_PROP_FPS))))
    ok, frame = cap.read()
    if not ok:
        raise SystemExit(f"could not read a frame from {VIDEO}")
    x0, y0, x1, y1 = STILL_CROP
    return cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_BGR2RGB)


def make_tile(m: np.ndarray, url: str, stem: str) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon

    for b in (False, True):
        font_manager.fontManager.addfont(font_path(b))
    plt.rcParams.update({"font.family": font_manager.FontProperties(fname=font_path()).get_name(),
                         "text.parse_math": False})

    mb = bordered(m)
    n = mb.shape[0]
    qr_in = n * TILE_PX_PER_MODULE / DPI             # whole pixels a module, so the modules stay sharp
    img = still()
    ih, iw = img.shape[:2]
    pad, gap, title_h, foot_h = 0.25, 0.25, 0.86, 0.38
    thumb_h = qr_in
    thumb_w = thumb_h * iw / ih
    W = pad + thumb_w + gap + qr_in + pad
    H = pad + title_h + qr_in + foot_h + pad * 0.6
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor("white")

    def axes(x, y_top, w, h):                       # inches, y measured down from the top
        return fig.add_axes([x / W, 1 - (y_top + h) / H, w / W, h / H])

    # title and subtitle
    fig.text(pad / W, 1 - (pad + 0.32) / H, "Scan to watch it dose", fontsize=26, fontweight="bold",
             color=INK, va="baseline")
    fig.text(pad / W, 1 - (pad + 0.66) / H,
             "The new 3-auger model: tilt, rotate, tap. One auger at a time, then all three. 35 s, no sound.",
             fontsize=14.5, color=INK2, va="baseline")

    # the still, with a play button
    y = pad + title_h
    ax = axes(pad, y, thumb_w, thumb_h)
    ax.imshow(img, interpolation="lanczos")
    ax.set_xlim(0, iw), ax.set_ylim(ih, 0), ax.set_axis_off()
    for s in ax.spines.values():
        s.set_visible(False)
    ax.add_patch(FancyBboxPatch((1, 1), iw - 2, ih - 2, boxstyle="square,pad=0", fill=False, ec="#d0d0d0", lw=1.0))
    cx, cy, r = iw * 0.50, ih * 0.50, ih * 0.13
    ax.add_patch(Circle((cx, cy), r, fc=(0.10, 0.10, 0.10, 0.62), ec="white", lw=2.2))
    ax.add_patch(Polygon([(cx - r * 0.36, cy - r * 0.50), (cx - r * 0.36, cy + r * 0.50), (cx + r * 0.52, cy)],
                         closed=True, fc="white", ec="none"))

    # the code: whole pixels per module, no smoothing
    ax = axes(pad + thumb_w + gap, y, qr_in, qr_in)
    ax.imshow(1 - mb, cmap="gray", vmin=0, vmax=1, interpolation="nearest", resample=False)
    ax.set_axis_off()

    # the link, for anyone who'd rather type it
    fig.text(pad / W, 1 - (y + qr_in + 0.27) / H, url.replace("https://", ""), fontsize=11, color=INK3,
             va="baseline")

    out = POSTER / f"{stem}_tile.png" if stem != "qr_dosing_animation" else POSTER / "qr_tile.png"
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    c = check_file(out, url)
    print(f"  {out.name}: zbar {'ok' if c['zbar'] == url else c['zbar']}, opencv {'ok' if c['opencv'] == url else c['opencv']}"
          f"; {W:.2f} x {H:.2f} in, the code {qr_in:.2f} in ({qr_in * 2.54:.1f} cm) with its quiet zone")
    return dict(**c, width_in=round(W, 2), height_in=round(H, 2), code_with_quiet_zone_in=round(qr_in, 2))


# --------------------------------------------------------------------------- #
# the scan test
# --------------------------------------------------------------------------- #
def camera_view(m: np.ndarray, code_cm: float, dist_m: float, rng: np.random.Generator) -> np.ndarray:
    """The printed code as a 1080p phone camera might film it: a rough model."""
    mb = bordered(m, BORDER + 6)                    # the quiet zone, then more white poster round it
    n_code = m.shape[0]
    hi = 12                                         # px a module before the camera sees it
    sheet = np.where(np.kron(mb, np.ones((hi, hi), dtype=np.uint8)) > 0, 25, 238).astype(np.float32)  # ink, paper
    mm_per_px_hi = code_cm * 10 / (n_code * hi)
    frame_w_mm = 2 * dist_m * 1000 * math.tan(math.radians(CAMERA_HFOV_DEG / 2))
    cam_px_per_mm = CAMERA_PX / frame_w_mm
    s = mm_per_px_hi * cam_px_per_mm                # camera px per sheet px
    # a slightly turned, tilted view: rotate a few degrees, foreshorten one side
    h, w = sheet.shape
    rot = math.radians(rng.uniform(-8, 8))
    tilt = rng.uniform(0.0, 0.12)                   # up to 12 % keystone (about 20 deg off square)
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    cx, cy = w / 2, h / 2
    pts = []
    for (x, y) in src:
        x, y = (x - cx) * s, (y - cy) * s
        y *= (1 - tilt) if x > 0 else 1.0           # far side a little shorter
        x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        pts.append((x, y))
    pts = np.float32(pts)
    pts -= pts.min(axis=0) - 8
    out_w, out_h = int(pts[:, 0].max() + 8), int(pts[:, 1].max() + 8)
    # area-average down first (what a sensor does), then warp at the camera's scale
    small = cv2.resize(sheet, (max(8, int(w * s)), max(8, int(h * s))), interpolation=cv2.INTER_AREA)
    sw, sh = small.shape[1], small.shape[0]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), pts)
    view = cv2.warpPerspective(small, M, (out_w, out_h), flags=cv2.INTER_LINEAR, borderValue=238)
    view = cv2.GaussianBlur(view, (0, 0), sigmaX=rng.uniform(0.6, 0.9))        # lens and focus
    view = view + rng.normal(0, 3.0, view.shape)                                 # sensor noise
    view = np.clip(view, 0, 255).astype(np.uint8)
    ok, enc = cv2.imencode(".jpg", view, [cv2.IMWRITE_JPEG_QUALITY, 75])
    return cv2.imdecode(enc, cv2.IMREAD_GRAYSCALE)


def scan_test(m: np.ndarray, url: str) -> dict:
    rng = np.random.default_rng(204)
    table = {}
    for size in SIZES_CM:
        row = {}
        for d in DISTANCES_M:
            z = o = 0
            for _ in range(TRIALS):
                got = decode(camera_view(m, size, d, rng))
                z += got["zbar"] == url
                o += got["opencv"] == url
            row[str(d)] = dict(zbar=z, opencv=o, trials=TRIALS)
        table[str(size)] = row

    def reach(size, key):
        best = 0.0
        for d in DISTANCES_M:                       # furthest distance at which 7 tries in 8 decode,
            r = table[str(size)][str(d)]            # with every shorter distance doing as well
            if r[key] >= RELIABLE * TRIALS:
                best = d
            else:
                break
        return best

    summary = {str(sz): dict(zbar_m=reach(sz, "zbar"), opencv_m=reach(sz, "opencv"),
                             module_mm=round(sz * 10 / m.shape[0], 2)) for sz in SIZES_CM}
    for sz, r in summary.items():
        print(f"  {float(sz):>4.1f} cm code ({r['module_mm']} mm a module): 7 of 8 tries or more read out to "
              f"{r['zbar_m']} m (zbar), {r['opencv_m']} m (OpenCV)")
    return dict(camera=f"{CAMERA_PX} px wide frame, {CAMERA_HFOV_DEG:.0f} deg horizontal field of view",
                trials_per_cell=TRIALS, sizes_cm_without_quiet_zone=SIZES_CM, distances_m=DISTANCES_M,
                reads=table, reliable_share=RELIABLE, reads_reliably_out_to_m=summary)


def plot_scan_test(st: dict, m: np.ndarray, stem: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sizes, dists = st["sizes_cm_without_quiet_zone"], st["distances_m"]
    from matplotlib.patches import Rectangle
    nt = st["trials_per_cell"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.0), dpi=150)
    for ax, key, name in zip(axs, ("zbar", "opencv"), ("zbar", "OpenCV")):
        for i, s in enumerate(sizes):
            for j, d in enumerate(dists):
                v = st["reads"][str(s)][str(d)][key]
                c = BLUES[round(v / nt * (len(BLUES) - 1))]
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc=c, ec="white", lw=2))   # 2 px gaps
                ax.text(j, i, str(v), ha="center", va="center", fontsize=9,
                        color="white" if v / nt > 0.55 else INK)
        ax.set_xlim(-0.5, len(dists) - 0.5), ax.set_ylim(len(sizes) - 0.5, -0.5)
        ax.set_xticks(range(len(dists)), [f"{d:g}" for d in dists], color=INK2)
        ax.set_yticks(range(len(sizes)), [f"{s:g} cm" for s in sizes], color=INK2)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_xlabel("distance from the poster (m)", color=INK2)
        ax.set_title(f"Tries read by {name}, of {nt}", fontsize=11, color=INK)
    axs[0].set_ylabel("printed width of the code\n(without its quiet zone)", color=INK2)
    fig.suptitle(f"The QR code ({m.shape[0]} x {m.shape[0]} modules) filmed by a 1080p phone camera: a simulation",
                 fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(POSTER / ("qr_scan_test.png" if stem == "qr_dosing_animation" else f"{stem}_scan_test.png"))
    plt.close(fig)


# --------------------------------------------------------------------------- #
# the link itself
# --------------------------------------------------------------------------- #
def check_live(url: str) -> dict:
    """Is the link up, served as a video, with byte ranges (Safari needs them), and the same file?"""
    out = dict(url=url)
    req = urllib.request.Request(url, headers={"Range": "bytes=0-1", "User-Agent": "powder-doser-qr-check"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            out.update(status=r.status, content_type=r.headers.get("Content-Type"),
                       content_range=r.headers.get("Content-Range"))
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "powder-doser-qr-check"}),
                                    timeout=60) as r:
            body = r.read()
        out["sha256"] = hashlib.sha256(body).hexdigest()
        if VIDEO.exists():
            out["same_as_repo_file"] = out["sha256"] == hashlib.sha256(VIDEO.read_bytes()).hexdigest()
    except urllib.error.HTTPError as e:
        out.update(status=e.code, note="not live yet: the video reaches the site once it is on main"
                   if e.code == 404 else str(e))
    except urllib.error.URLError as e:
        out.update(status=None, note=str(e.reason))
    out["ok"] = (out.get("status") == 206 and (out.get("content_type") or "").startswith("video/mp4")
                 and out.get("same_as_repo_file", True))
    print("  live:", {k: v for k, v in out.items() if k != "url"})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--url", default=URL)
    ap.add_argument("--stem", default="qr_dosing_animation", help="output file names")
    ap.add_argument("--check-live", action="store_true", help="also fetch the link and check it")
    ap.add_argument("--skip-scan-test", action="store_true")
    args = ap.parse_args()
    POSTER.mkdir(parents=True, exist_ok=True)

    qr, m = make_code(args.url)
    print(f"{args.url}\n  {len(args.url)} characters -> QR version {qr.version}, error correction "
          f"{qr.error.upper()}, {m.shape[0]} x {m.shape[0]} modules (+{BORDER} quiet zone each side)")
    files = save_code(qr, args.url, args.stem)
    tile = make_tile(m, args.url, args.stem)
    st = None
    if not args.skip_scan_test:
        print("scan test (simulated 1080p phone camera):")
        st = scan_test(m, args.url)
        plot_scan_test(st, m, args.stem)

    report = dict(
        url=args.url,
        what="Scanning opens only the tri-star dosing animation, in the phone's own video player.",
        qr=dict(version=qr.version, error_correction=qr.error.upper(), modules=m.shape[0], quiet_zone_modules=BORDER,
                characters=len(args.url)),
        video=dict(repo_path=str(VIDEO.relative_to(REPO)),
                   sha256=hashlib.sha256(VIDEO.read_bytes()).hexdigest() if VIDEO.exists() else None,
                   bytes=VIDEO.stat().st_size if VIDEO.exists() else None, source=SOURCE),
        decodes=files + [tile],
        scan_test=st,
    )
    if args.check_live:
        report["live"] = check_live(args.url)
    out = POSTER / ("qr.json" if args.stem == "qr_dosing_animation" else f"{args.stem}.json")
    if out.exists() and st is None:                 # keep an earlier scan test if this run skipped it
        report["scan_test"] = json.loads(out.read_text()).get("scan_test")
    out.write_text(json.dumps(report, indent=1) + "\n")
    print("wrote", out.relative_to(REPO))
    if not all(d["ok"] for d in report["decodes"]):
        raise SystemExit("an output did not decode to the link")


if __name__ == "__main__":
    main()
