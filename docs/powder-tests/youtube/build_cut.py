"""One YouTube cut of the eight powder-test walkthroughs: an intro card, a numbered card before each clip,
the clips themselves (unchanged, from ../animations/), and a closing card with approximate costs.

    python build_cut.py --out /tmp/powder_tests_cut.mp4 [--commit <sha>]
    python build_cut.py --description-only --commit <sha>    # description.txt only, from cut.json

Writes cards/*.png and cut.json here (the frame-exact start of every card and clip in the cut, so a shot in
a clip can be found in the uploaded video), and description.txt (the YouTube description, chapters included).
The MP4 itself isn't committed: it is these cards and the committed clips, re-encoded once, with a silent
audio track. --commit is the powder-doser commit the description's links pin to.

Needs pillow, matplotlib (for its DejaVu fonts, the clips' own) and imageio-ffmpeg.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
import matplotlib
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ANIM = HERE.parent / "animations"
CARDS = HERE / "cards"
W, H, FPS = 1280, 720, 30
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

INTRO_S, SECTION_S, COSTS_S = 10.0, 2.0, 13.0   # YouTube chapters must each be at least 10 s

# The clips' own colours (render/common.py): background gradient, ink, badges.
BG_TOP, BG_BOTTOM = (196, 209, 226), (245, 247, 250)
INK, INK2 = (25, 28, 33), (70, 76, 84)
BLUE, ORANGE, DARK = (47, 109, 181), (224, 122, 31), (24, 28, 34)

CLIPS = [  # name, card title, the clip's own subtitle, its badges, short label for the progress strip
    ("hall_flow", "Hall flowmeter and Carney funnel", "Flow rate of metal powders: seconds for 50 g to run out",
     ["ASTM B213", "ASTM B964"], "Hall / Carney"),
    ("density", "Apparent and tap density → Hausner ratio",
     "How loosely the powder packs, and how much tapping compacts it", ["ASTM B212", "ASTM B527"], "Density"),
    ("angle_of_repose", "Angle of repose, fixed funnel", "Slope of a poured cone of powder on a fixed-diameter base",
     ["ISO 4324", "USP <1174>"], "Angle of repose"),
    ("sieve", "Sieve analysis", "Size distribution of metal powders above about 45 µm, by mass",
     ["ASTM B214", "ASTM E11 sieves"], "Sieves"),
    ("laser_diffraction", "Laser diffraction", "Particle-size distribution from the angles of scattered light",
     ["ASTM B822", "ISO 13320"], "Laser diffraction"),
    ("moisture_lod", "Moisture by loss on drying", "Mass lost on drying at 105 °C, as % of the moist sample",
     ["USP <731>", "gravimetric"], "Moisture"),
    ("ft4_shear", "FT4 shear cell", "Shear strength of a consolidated bed → flow function ffc",
     ["ASTM D7891-24"], "FT4 shear"),
    ("ring_shear", "Schulze ring shear tester", "Shear strength of a consolidated bed → flow function ffc",
     ["ASTM D6773-22"], "Ring shear"),
]

# PR #190's "Costs at a glance" (prices found 28 Oct 2026; every row's source is in ../costs.csv).
COSTS = [
    ("Hall and Carney flow, apparent density", "$341–$791, unbranded kit with both funnels",
     "Not listed: quote only"),
    ("Tap density → Hausner ratio", "$60, two Class A cylinders, tapped by hand", "$250 with bulk density"),
    ("Angle of repose", "$35–$60, ring stand and funnel", "$175"),
    ("Sieve analysis", "$654 for six sieves, plus a Ro-Tap shaker: $2,250 used, $3,460 new", "$275"),
    ("Laser diffraction", "$35k–$100k new, $15k–$27k used",
     "$5.10–$9.10 plus $64.40 a job at the University of Utah; $385"),
    ("Moisture, loss on drying", "$833–$908, oven and desiccator, plus a balance", "$150"),
    ("Shear cell (FT4 or ring shear)", "About $9.7k for a refurbished Brookfield PFT; about $40k new",
     "$650 with wall friction"),
]

_FONT_DIR = Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(_FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def background() -> Image.Image:
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        s = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * s) for a, b in zip(BG_TOP, BG_BOTTOM)))
    return img


def wrap(d: ImageDraw.ImageDraw, text: str, f, width: float) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and d.textlength(trial, font=f) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


def badges(d, x, y, names, f, pad=12, h=34):
    for name, col in zip(names, (BLUE, ORANGE)):
        bw = d.textlength(name, font=f) + 2 * pad
        d.rounded_rectangle((x, y, x + bw, y + h), radius=h // 2 - 4, fill=col)
        d.text((x + pad, y + (h - f.size) / 2 - 2), name, font=f, fill="white")
        x += bw + 10
    return x


def dark_box(d, y0, kicker, text, x0=40, x1=W - 40):
    f_k, f_t = font(15, True), font(21)
    lines = wrap(d, text, f_t, x1 - x0 - 48)
    y1 = y0 + 40 + 29 * len(lines)
    d.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=DARK)
    d.text((x0 + 24, y0 + 12), kicker, font=f_k, fill=(244, 170, 90))
    for i, line in enumerate(lines):
        d.text((x0 + 24, y0 + 36 + 29 * i), line, font=f_t, fill=(245, 247, 250))
    return y1


def intro_card() -> Image.Image:
    img = background()
    d = ImageDraw.Draw(img)
    d.text((60, 46), "BYU VERTICAL CLOUD LAB  ·  POWDER-DOSER PROJECT", font=font(18, True), fill=ORANGE)
    d.text((60, 74), "Eight standard powder tests, animated", font=font(50, True), fill=INK)
    d.text((60, 140), "How a powder's flow, density, particle size, moisture and shear strength are measured",
           font=font(24), fill=INK2)
    f_n, f_t, f_s = font(20, True), font(22, True), font(18)
    for i, (_, title, _, std, _) in enumerate(CLIPS):
        col, row = divmod(i, 4)
        x, y = 60 + col * 640, 206 + row * 84
        d.ellipse((x, y, x + 38, y + 38), fill=ORANGE)
        num = str(i + 1)
        d.text((x + 19 - d.textlength(num, font=f_n) / 2, y + 7), num, font=f_n, fill="white")
        d.text((x + 54, y + 1), title, font=f_t, fill=INK)
        d.text((x + 54, y + 33), ", ".join(std), font=f_s, fill=BLUE)
    dark_box(d, 562, "SCHEMATICS, NOT VENDOR CAD",
             "Each test is put together and run by hand at a bench, as its standard describes. Every number on "
             "screen is illustrative, plausible for gas-atomized 316L or AlSi10Mg (table salt in the moisture "
             "test), not a measurement. Long steps are time-lapsed.")
    return img


def section_card(i: int) -> Image.Image:
    name, title, sub, std, _ = CLIPS[i]
    img = background()
    d = ImageDraw.Draw(img)
    x, y = 90, 200
    d.text((x, y), f"{i + 1} / {len(CLIPS)}", font=font(30, True), fill=ORANGE)
    size = 54
    while d.textlength(title, font=font(size, True)) > W - 2 * x:
        size -= 2
    d.text((x, y + 48 + (54 - size) / 2), title, font=font(size, True), fill=INK)
    d.text((x, y + 124), sub, font=font(27), fill=INK2)
    badges(d, x, y + 180, std, font(21, True), h=38)
    # progress strip: every test, this one highlighted
    f = font(16)
    fb = font(16, True)
    seg = (W - 120) / len(CLIPS)
    for j, c in enumerate(CLIPS):
        x0 = 60 + j * seg
        on = j == i
        d.rounded_rectangle((x0 + 4, 618, x0 + seg - 4, 624), radius=3,
                            fill=ORANGE if on else ((120, 128, 138) if j < i else (205, 212, 222)))
        lab = c[4]
        ff = fb if on else f
        d.text((x0 + seg / 2 - d.textlength(lab, font=ff) / 2, 634), lab, font=ff,
               fill=INK if on else (110, 118, 128))
    return img


def costs_card() -> Image.Image:
    img = background()
    d = ImageDraw.Draw(img)
    d.text((50, 30), "APPROXIMATE COSTS, USD", font=font(18, True), fill=ORANGE)
    d.text((50, 56), "Doing each test in-house, or sending it out", font=font(38, True), fill=INK)
    cols = [(50, 330), (400, 440), (860, 370)]   # x, width
    f_h, f_c, f_t = font(17, True), font(18), font(18, True)
    y = 124
    d.rounded_rectangle((36, y - 6, W - 36, y + 30), radius=8, fill=DARK)
    for (x, _), head in zip(cols, ("Test", "In-house, one time", "Send it out, per sample")):
        d.text((x, y + 1), head, font=f_h, fill=(244, 170, 90))
    y += 44
    for k, row in enumerate(COSTS):
        cells = [wrap(d, text, f_t if c == 0 else f_c, w) for c, ((x, w), text) in enumerate(zip(cols, row))]
        n = max(len(c) for c in cells)
        h = 25 * n + 14
        if k % 2 == 0:
            d.rounded_rectangle((36, y - 6, W - 36, y + h - 8), radius=8, fill=(255, 255, 255))
        for c, ((x, _), lines) in enumerate(zip(cols, cells)):
            for li, line in enumerate(lines):
                d.text((x, y + 25 * li), line, font=f_t if c == 0 else f_c, fill=INK)
        y += h
    notes = ("List prices found 28 Oct 2026. Send-out prices are Micromeritics' list unless a lab is named. "
             "Balances, shipping, tax and operator time are not included.")
    f_n = font(17)
    for li, line in enumerate(wrap(d, notes, f_n, W - 100)):
        d.text((50, y + 6 + 24 * li), line, font=f_n, fill=INK2)
    dark_box(d, H - 92, "EVERY PRICE, WITH ITS SOURCE, AND THE CODE FOR THESE ANIMATIONS",
             "github.com/vertical-cloud-lab/powder-doser  ·  pull request 190  ·  docs/powder-tests/")
    return img


def frames_of(p: Path) -> int:
    out = subprocess.run([FFMPEG, "-hide_banner", "-i", str(p), "-map", "0:v:0", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return int(re.findall(r"frame=\s*(\d+)", out)[-1])


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stamp(frame: int) -> str:
    s = int(frame // FPS)
    return f"{s // 60}:{s % 60:02d}"


# The same costs as the closing card, written out for the description.
COSTS_TEXT = [
    "Hall and Carney flow, apparent density: $341–$791 in-house for an unbranded kit with both funnels; "
    "no contract lab lists a price.",
    "Tap density and the Hausner ratio: $60 for two Class A cylinders, tapped by hand; $250 sent out, "
    "with bulk density.",
    "Angle of repose: $35–$60 for a ring stand and funnel; $175 sent out.",
    "Sieve analysis: $654 for six sieves, plus a Ro-Tap shaker at $2,250 used or $3,460 new; $275 sent out.",
    "Laser diffraction: $35k–$100k new, $15k–$27k used; sent out, $5.10–$9.10 a sample plus $64.40 a job at "
    "the University of Utah, or $385 at Micromeritics.",
    "Moisture by loss on drying: $833–$908 for an oven and a desiccator, plus a balance; $150 sent out.",
    "Shear cell (FT4 or ring shear): about $9.7k for a refurbished Brookfield PFT, about $40k new; $650 sent "
    "out, with wall friction.",
]


def description(cut: dict, commit: str) -> str:
    tree = f"https://github.com/vertical-cloud-lab/powder-doser/tree/{commit}/docs/powder-tests"
    blob = f"https://github.com/vertical-cloud-lab/powder-doser/blob/{commit}/docs/powder-tests"
    chap = [f"{stamp(0)} Eight tests, and what the numbers on screen are"]
    for c in cut["clips"]:
        std = ", ".join(s.replace("USP <", "USP ").replace(">", "") for s in c["standards"] if s != "gravimetric")
        chap.append(f"{stamp(c['card_frame'])} {c['index']}/8 {c['title'].replace(' → ', ', ')} ({std})")
    chap.append(f"{stamp(cut['costs_frame'])} Approximate costs: in-house or sent out")
    text = f"""Eight standard tests of a metal powder's flow, density, particle size, moisture and shear strength, animated in 3-D: the Hall flowmeter and Carney funnel, apparent and tap density (the Hausner ratio), angle of repose, sieve analysis, laser diffraction, loss on drying, and two shear cells, the FT4 and a Schulze ring shear tester. Each one shows the apparatus being put together and then the test running as its ASTM, ISO or USP standard describes, with a live chart of what it measures. They were made for the BYU Vertical Cloud Lab's powder-doser project, whose auger doser gives its own flowability numbers, to show the standard tests those numbers are compared with.

These are schematics, not vendor CAD. Where a standard fixes a dimension (the 2.54 and 5.08 mm orifices, the 25 cm³ density cup, 200 mm sieves, the 25 mm FT4 vessel), the geometry follows it; the rest is drawn to look like common commercial apparatus. Every number on screen is illustrative, chosen to be plausible for gas-atomized 316L or AlSi10Mg (table salt in the moisture test), not a measurement. The procedures are paraphrased from public summaries of the standards, so work from the standard itself to run a test. No PPE, dust control or grounding is shown: fine aluminium, magnesium and titanium powders need a hazard review first.

Chapters
{chr(10).join(chap)}

Approximate costs in USD, from list prices found on 28 Oct 2026. Buying is a one-time cost; sending out is per sample, at Micromeritics' list price unless a lab is named. Balances, shipping, tax and operator time are not included.
{chr(10).join(COSTS_TEXT)}
Every price with its source (126 rows): {blob}/costs.csv

Rendered in Python with PyVista and VTK (off-screen, software OpenGL), Pillow, matplotlib and ffmpeg. The powder motion is drawn, not simulated, and long steps are time-lapsed, as each caption says. No narration.

Scripts, notes and sources: {tree}
Discussion: https://github.com/vertical-cloud-lab/powder-doser/pull/190"""
    assert "<" not in text and ">" not in text, "YouTube rejects < and > in a description"
    assert len(text.encode()) < 4800, len(text.encode())
    return text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("/tmp/powder_tests_cut.mp4"))
    ap.add_argument("--commit", default="HEAD")
    ap.add_argument("--cards-only", action="store_true")
    ap.add_argument("--description-only", action="store_true", help="rewrite description.txt from cut.json")
    args = ap.parse_args()
    commit = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", args.commit],
                            capture_output=True, text=True, check=True).stdout.strip()
    if args.description_only:
        cut = json.loads((HERE / "cut.json").read_text())
        (HERE / "description.txt").write_text(description(cut, commit) + "\n")
        return

    CARDS.mkdir(exist_ok=True)
    intro_card().save(CARDS / "00_intro.png")
    for i, c in enumerate(CLIPS):
        section_card(i).save(CARDS / f"{i + 1:02d}_{c[0]}.png")
    costs_card().save(CARDS / "99_costs.png")
    if args.cards_only:
        return

    inputs, parts, clips = [], [], []
    frame = 0

    def card(png: Path, seconds: float):
        nonlocal frame
        inputs.extend(["-loop", "1", "-framerate", str(FPS), "-t", f"{seconds:.3f}", "-i", str(png)])
        start = frame
        frame += round(seconds * FPS)
        return start

    card(CARDS / "00_intro.png", INTRO_S)
    for i, (name, title, sub, std, _) in enumerate(CLIPS):
        card_frame = card(CARDS / f"{i + 1:02d}_{name}.png", SECTION_S)
        mp4 = ANIM / f"{name}.mp4"
        n = frames_of(mp4)
        inputs.extend(["-i", str(mp4)])
        clips.append(dict(index=i + 1, name=name, title=title, standards=std, file=f"docs/powder-tests/animations/{name}.mp4",
                          sha256=sha256(mp4), frames=n, card_frame=card_frame, start_frame=frame,
                          start_s=round(frame / FPS, 3), end_s=round((frame + n) / FPS, 3)))
        frame += n
    costs_frame = card(CARDS / "99_costs.png", COSTS_S)
    total = frame
    n_in = sum(1 for a in inputs if a == "-i")
    chains = "".join(f"[{k}:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p[v{k}];" for k in range(n_in))
    concat = "".join(f"[v{k}]" for k in range(n_in)) + f"concat=n={n_in}:v=1:a=0[cat];"
    fades = f"[cat]fade=t=in:st=0:d=0.6,fade=t=out:st={total / FPS - 1.2:.3f}:d=1.2[vout]"
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *inputs,
           "-f", "lavfi", "-t", f"{total / FPS:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
           "-filter_complex", chains + concat + fades, "-map", "[vout]", "-map", f"{n_in}:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-r", str(FPS), "-g", str(FPS // 2), "-bf", "2", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", "-shortest", str(args.out)]
    subprocess.run(cmd, check=True)

    cut = dict(what="powder-doser PR #190's eight powder-test walkthroughs as one YouTube cut",
               fps=FPS, size=[W, H], frames=total, seconds=round(total / FPS, 3),
               intro_s=INTRO_S, section_card_s=SECTION_S, costs_s=COSTS_S,
               costs_frame=costs_frame, costs_start_s=round(costs_frame / FPS, 3), clips=clips,
               file=dict(bytes=args.out.stat().st_size, sha256=sha256(args.out), frames=frames_of(args.out)),
               note="start_s is where each clip's first frame sits in the cut; a time t in a clip is start_s + t "
                    "in the video. card_frame is its numbered card, two seconds earlier.")
    (HERE / "cut.json").write_text(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
    (HERE / "description.txt").write_text(description(cut, commit) + "\n")
    print(json.dumps({k: cut[k] for k in ("frames", "seconds", "file")}, indent=1))


if __name__ == "__main__":
    main()
