#!/usr/bin/env python3
"""List the livestream broadcasts on the BYU VCL Hardware Streams channel (read-only).

Writes broadcasts.csv next to this file: every broadcast of the powder-doser camera
(picam-d1pr) and the atomizer camera (picam-ot2) created on or after --since, with
YouTube's status for each:

- live_status "none" and an actual start: the broadcast received video (it went live).
- live_status "upcoming" and no actual start: the camera Pi created the broadcast
  through the streaming Lambda, but YouTube never received video for it.

Only public data is read, through the YouTube Data API (playlistItems.list on the
channel's uploads playlist, then videos.list). Any token with youtube.readonly works;
in this repo that is YOUTUBE_UPLOAD_TOKEN_PICKLE_B64 via youtube/yt_service.py:

    pip install -r youtube/requirements.txt
    python docs/livestream/2026-12-02-camera-offline/fetch_broadcasts.py --since 2026-11-01
"""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "youtube"))
from yt_service import get_youtube_service  # noqa: E402

HANDLE = "byu-vcl-hardware-streams"
CAMERAS = {"picam-d1pr": "powder doser", "picam-ot2": "atomizer"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-11-01", help="earliest creation date (UTC), YYYY-MM-DD")
    ap.add_argument("--pages", type=int, default=8, help="pages of 50 uploads to scan, newest first")
    args = ap.parse_args()

    yt = get_youtube_service("upload")
    channel = yt.channels().list(part="contentDetails", forHandle=HANDLE).execute()["items"][0]
    uploads = channel["contentDetails"]["relatedPlaylists"]["uploads"]

    ids, token = [], None
    for _ in range(args.pages):
        r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50,
                                    pageToken=token).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        token = r.get("nextPageToken")
        if not token:
            break

    rows = []
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,liveStreamingDetails", id=",".join(ids[k:k + 50])).execute()
        for v in r["items"]:
            title = v["snippet"]["title"]
            cam = next((c for c in CAMERAS if c in title), None)
            if not cam:
                continue
            live = v.get("liveStreamingDetails", {})
            # scheduledStartTime is set 2 min after creation; publishedAt is the creation
            # time only until the archive is processed, so derive creation from the schedule.
            sched = live.get("scheduledStartTime", "")
            rows.append({
                "camera": cam,
                "video_id": v["id"],
                "title": title,
                "live_status": v["snippet"].get("liveBroadcastContent", ""),
                "scheduled_start_utc": sched,
                "actual_start_utc": live.get("actualStartTime", ""),
                "actual_end_utc": live.get("actualEndTime", ""),
            })
    rows = [r for r in rows if r["scheduled_start_utc"][:10] >= args.since]
    rows.sort(key=lambda r: r["scheduled_start_utc"])
    out = HERE / "broadcasts.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for cam in CAMERAS:
        mine = [r for r in rows if r["camera"] == cam]
        went_live = [r for r in mine if r["actual_start_utc"]]
        print(f"{cam}: {len(mine)} broadcasts since {args.since}, {len(went_live)} received video;"
              f" last one with video started {went_live[-1]['actual_start_utc'] if went_live else '-'}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
