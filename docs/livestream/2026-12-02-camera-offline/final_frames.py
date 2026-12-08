#!/usr/bin/env python3
"""Tile the last frame YouTube kept of every powder-doser broadcast into one image.

    python docs/livestream/2026-12-02-camera-offline/final_frames.py --since 2026-12-02T14

Reads broadcasts.csv (write it first with fetch_broadcasts.py) and, for each picam-d1pr
broadcast that received video and started at or after --since (UTC, ISO prefix), downloads
YouTube's thumbnail from i.ytimg.com (public, no token). While a broadcast is live, YouTube
refreshes its thumbnail every 5 minutes; once it ends, the thumbnail stays at the last refresh.
So each tile shows the bench a few minutes before that broadcast ended, with the camera's own
clock (MST) burned into the top. A tile whose clock is much earlier than the broadcast's end
means video stopped reaching YouTube before the broadcast was ended.

Writes final_frames.jpg next to this file, 7 tiles per row, oldest first.
"""
import argparse
import csv
import io
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
# the camera's portrait frame sits in the middle of YouTube's 1280x720 thumbnail
CROP = (438, 0, 842, 720)
TILE = (202, 360)
COLS = 7


def thumbnail(video_id, live):
    name = "maxresdefault_live" if live else "maxresdefault"
    with urllib.request.urlopen(f"https://i.ytimg.com/vi/{video_id}/{name}.jpg", timeout=30) as r:
        return Image.open(io.BytesIO(r.read())).convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-12-02T14", help="earliest actual start (UTC), ISO prefix")
    args = ap.parse_args()

    rows = [r for r in csv.DictReader(open(HERE / "broadcasts.csv"))
            if r["camera"] == "picam-d1pr" and r["actual_start_utc"] and r["actual_start_utc"] >= args.since]
    rows.sort(key=lambda r: r["actual_start_utc"])
    tiles = []
    for r in rows:
        im = thumbnail(r["video_id"], live=r["live_status"] == "live")
        tiles.append(im.crop(CROP).resize(TILE))
        print(r["video_id"], r["actual_start_utc"], "->", r["actual_end_utc"] or "still live")

    n_rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TILE[0], n_rows * TILE[1]), "white")
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % COLS) * TILE[0], (i // COLS) * TILE[1]))
    out = HERE / "final_frames.jpg"
    sheet.save(out, quality=88)
    print("wrote", out)


if __name__ == "__main__":
    main()
