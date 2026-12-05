"""The narrated pre-read video for the tri-auger design review (issue #228, 4 Dec 2026).

video/script.json holds every segment: its slide or image or clip, and the sentences the narrator says.  This script
  1. speaks each sentence with Kokoro (https://huggingface.co/hexgrad/Kokoro-82M, Apache-2.0), a local text-to-speech
     model, so nothing leaves the runner (cached in /tmp/review_tts by the sentence's text);
  2. draws each segment's frame at 1920 x 1080 (title bar, the slide or the image, room for subtitles);
  3. cuts each segment with ffmpeg (clips play under their frame's title, and hold their last frame if the narration
     runs longer);
  4. joins them, burns in subtitles of exactly what is said, and writes the chapters for the YouTube description.

    pip install kokoro soundfile pillow numpy      # and ffmpeg with libass
    python make_video.py                           # about 5 min on 4 cores; writes video/tri_auger_design_review.mp4
    python make_video.py --only bom                # one segment, to check its frame and timing

Outputs in video/: the MP4 (not committed if over 50 MB), its subtitles (.srt), chapters.txt, timing.json and one
frame per segment in video/frames/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VID = HERE / "video"
FR = VID / "frames"
TTS = Path("/tmp/review_tts")
WORK = Path("/tmp/review_video")
W, H, FPS, SR = 1920, 1080, 30, 24000
TOP, BOTTOM = 132, 196                 # title bar; room left for the subtitles
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK, INK2, ACCENT, RULE = (25, 25, 25), (102, 102, 102), (37, 125, 224), (226, 226, 226)
LEAD, GAP, TAIL = 0.6, 0.35, 0.9       # s of silence before, between and after sentences


def font(size, bold=False):
    from PIL import ImageFont
    sys.path.insert(0, str(HERE.parent))
    try:
        import poster_figures as PF                 # Carlito, as on the posters, if it can be fetched
        return PF.pil_font(size, bold)
    except Exception:
        return ImageFont.truetype(FONT_B if bold else FONT, size)


# --------------------------------------------------------------------------- #
# speech
# --------------------------------------------------------------------------- #
_PIPE = {}


def spoken(text, say):
    for k in sorted(say, key=len, reverse=True):
        text = text.replace(k, say[k])
    return text


def speak(text, voice):
    TTS.mkdir(exist_ok=True)
    key = hashlib.sha1(f"{voice}|{text}".encode()).hexdigest()[:16]
    fn = TTS / f"{key}.npy"
    if fn.exists():
        return np.load(fn)
    if "pipe" not in _PIPE:
        from kokoro import KPipeline
        _PIPE["pipe"] = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    parts = []
    for res in _PIPE["pipe"](text, voice=voice, speed=1.0):
        a = res.audio if hasattr(res, "audio") else res[2]
        parts.append(np.asarray(a.detach().cpu().numpy() if hasattr(a, "detach") else a, dtype=np.float32))
    audio = np.concatenate(parts)
    np.save(fn, audio)
    return audio


def write_wav(path, audio):
    a = np.clip(audio, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())


# --------------------------------------------------------------------------- #
# frames
# --------------------------------------------------------------------------- #
def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def base_frame(seg, k, n):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    if seg["id"] != "title":
        d.rectangle((0, 0, W, TOP), fill=(248, 248, 248))
        d.rectangle((0, TOP - 4, W, TOP), fill=ACCENT)
        d.text((64, TOP / 2 - 2), seg["title"], font=font(56, True), fill=INK, anchor="lm")
        d.text((W - 64, TOP / 2 - 2), f"Tri-auger design review  ·  {k}/{n}", font=font(28), fill=INK2,
               anchor="rm")
    return im, d


def slide_frame(seg, k, n):
    im, d = base_frame(seg, k, n)
    if seg["id"] == "title":
        d.rectangle((0, 0, 28, H), fill=ACCENT)
        d.text((150, 250), seg["title"], font=font(112, True), fill=INK)
        d.text((150, 400), seg["subtitle"], font=font(64), fill=ACCENT)
        y = 560
        for b in seg["bullets"]:
            for i, line in enumerate(wrap(d, b, font(36), W - 300)):
                d.text((150, y), line, font=font(36), fill=INK2)
                y += 50
            y += 22
        return im
    f = font(44)
    y = TOP + 60
    for b in seg["bullets"]:
        lines = wrap(d, b, f, W - 260)
        d.ellipse((96, y + 16, 112, y + 32), fill=ACCENT)
        for line in lines:
            d.text((140, y), line, font=f, fill=INK)
            y += 58
        y += 26
    return im


def image_frame(seg, k, n):
    from PIL import Image
    im, d = base_frame(seg, k, n)
    src = Image.open((VID / seg["image"]).resolve()).convert("RGB")
    box_w, box_h = W - 80, H - TOP - BOTTOM - 30
    s = min(box_w / src.width, box_h / src.height)
    src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    im.paste(src, ((W - src.width) // 2, TOP + 15 + (box_h - src.height) // 2))
    if seg.get("caption"):
        d.text((W - 64, H - BOTTOM - 8), seg["caption"], font=font(26), fill=INK2, anchor="rb")
    return im


# --------------------------------------------------------------------------- #
# subtitles
# --------------------------------------------------------------------------- #
def chunks(sentence, limit=84):
    """Split a sentence into subtitle lines of at most about `limit` characters, at word boundaries."""
    words = sentence.split()
    n = max(1, round(len(sentence) / limit + 0.49))
    target = len(sentence) / n
    out, cur = [], ""
    for w_ in words:
        if cur and len(cur) + 1 + len(w_) > target * 1.12 and len(out) < n - 1:
            out.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    out.append(cur)
    return out


def ts(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


# --------------------------------------------------------------------------- #
def run(cmd):
    subprocess.run(cmd, check=True)


def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="build just this segment (by id)")
    a = ap.parse_args()
    S = json.loads((VID / "script.json").read_text())
    segs = S["segments"]
    if a.only:
        segs = [s for s in segs if s["id"] == a.only]
    VID.mkdir(exist_ok=True)
    FR.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    t0, srt, chapters, timing, files = 0.0, [], [], [], []
    n = len(S["segments"])
    for seg in segs:
        k = 1 + [s["id"] for s in S["segments"]].index(seg["id"])
        # narration
        pieces, starts, t = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD
        for sent in seg["say"]:
            audio = speak(spoken(sent, S["say"]), S["voice"])
            starts.append((t, t + len(audio) / SR, sent))
            pieces += [audio, np.zeros(int(GAP * SR), np.float32)]
            t += len(audio) / SR + GAP
        speech = t - GAP + TAIL
        dur = speech
        clip_len = None
        if seg["kind"] == "clip":
            clip_len = probe_duration((VID / seg["clip"]).resolve())
            dur = max(speech, clip_len + 0.4)
        audio = np.concatenate(pieces)
        audio = np.concatenate([audio, np.zeros(max(0, int(dur * SR) - len(audio)), np.float32)])[: int(dur * SR)]
        wav = WORK / f"{seg['id']}.wav"
        write_wav(wav, audio)
        # frame
        if seg["kind"] == "slide":
            im = slide_frame(seg, k, n)
        elif seg["kind"] == "image":
            im = image_frame(seg, k, n)
        else:
            im, d = base_frame(seg, k, n)
            if seg.get("caption"):
                d.text((W // 2, H - BOTTOM - 4), seg["caption"], font=font(26), fill=INK2, anchor="mb")
        png = FR / f"{k:02d}_{seg['id']}.png"
        im.save(png)
        out = WORK / f"{k:02d}_{seg['id']}.mp4"
        enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
               "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", str(out)]
        if seg["kind"] == "clip":
            box_w, box_h = W - 80, H - TOP - BOTTOM - 20 - (36 if seg.get("caption") else 0)
            fc = (f"[1:v]fps={FPS},scale={box_w}:{box_h}:force_original_aspect_ratio=decrease,"
                  f"tpad=stop_mode=clone:stop_duration={max(0.0, dur - clip_len) + 1:.2f}[c];"
                  f"[0:v][c]overlay=x=(W-w)/2:y={TOP + 10}:shortest=0,format=yuv420p[v]")
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(png),
                 "-i", str((VID / seg["clip"]).resolve()), "-i", str(wav), "-filter_complex", fc,
                 "-map", "[v]", "-map", "2:a"] + enc)
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(png),
                 "-i", str(wav), "-map", "0:v", "-map", "1:a"] + enc)
        real = probe_duration(out)
        files.append(out)
        chapters.append((t0, seg["title"] if seg["id"] != "title" else "Introduction"))
        for s0, s1, sent in starts:
            parts = chunks(sent)
            tot = sum(len(p) for p in parts)
            u = s0
            for p in parts:
                du = (s1 - s0) * len(p) / tot
                srt.append((t0 + u, t0 + u + du, p))
                u += du
        timing.append(dict(id=seg["id"], start=round(t0, 2), seconds=round(real, 2), speech=round(speech, 2),
                           clip=None if clip_len is None else round(clip_len, 2), frame=str(png.relative_to(HERE))))
        print(f"{seg['id']:10s} {real:6.1f} s", flush=True)
        t0 += real
    # join, then burn the subtitles
    lst = WORK / "list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in files))
    body = WORK / "body.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(body)])
    name = "tri_auger_design_review" + (f"_{a.only}" if a.only else "")
    srt_path = VID / f"{name}.srt"
    srt_path.write_text("".join(f"{i + 1}\n{ts(s)} --> {ts(e)}\n{txt}\n\n" for i, (s, e, txt) in enumerate(srt)))
    style = ("FontName=Liberation Sans,FontSize=11,PrimaryColour=&H00191919,BackColour=&H00F2F2F2,"
             "OutlineColour=&H00F2F2F2,BorderStyle=3,Outline=6,Shadow=0,MarginV=16,MarginL=14,MarginR=14,Alignment=2")
    # (libass scales SRT styles from a 384 x 288 script: FontSize 11 is about 41 px, the margins about 70 px)
    final = VID / f"{name}.mp4"
    sub_arg = str(srt_path).replace(":", r"\:").replace("'", r"\'")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(body), "-vf",
         f"subtitles='{sub_arg}':force_style='{style}'", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
         "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(final)])
    chap = "\n".join(f"{int(s // 60)}:{int(s % 60):02d} {t}" for s, t in chapters)
    (VID / ("chapters.txt" if not a.only else f"chapters_{a.only}.txt")).write_text(chap + "\n")
    info = dict(file=final.name, seconds=round(probe_duration(final), 1), voice=S["voice"],
                tts="Kokoro-82M (hexgrad), local", segments=timing, chapters=chap.splitlines())
    if not a.only:
        (VID / "timing.json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps({k: v for k, v in info.items() if k != "segments"}, indent=1))


if __name__ == "__main__":
    main()
