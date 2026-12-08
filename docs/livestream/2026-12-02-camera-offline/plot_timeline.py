#!/usr/bin/env python3
"""Timeline of the powder-doser camera's broadcasts (picam-d1pr) from broadcasts.csv.

    python docs/livestream/2026-12-02-camera-offline/plot_timeline.py   # writes timeline.png

Top row: broadcasts that received video, as bars from YouTube's actual start to its
actual end (a broadcast still live is drawn up to NOW). Bottom row: broadcasts the camera
Pi created that never received video. The outage is the longest gap between broadcasts
with video. Times are lab local time (America/Denver).
"""
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = ZoneInfo("America/Denver")
NOW = datetime(2026, 12, 8, 20, 35, tzinfo=timezone.utc)  # when the CSV was fetched
START = datetime(2026, 11, 1, 0, 0, tzinfo=LAB)
RIGHT = NOW.astimezone(LAB) + timedelta(hours=14)  # room for a broadcast that is still live

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
LIVE, EMPTY, NONE_FILL = "#257de0", "#dc3c3d", "#efefef"


def t(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(LAB) if s else None


rows = [r for r in csv.DictReader(open(HERE / "broadcasts.csv")) if r["camera"] == "picam-d1pr"]
live = sorted((t(r["actual_start_utc"]), t(r["actual_end_utc"]) or NOW.astimezone(LAB))
              for r in rows if r["actual_start_utc"])
# scheduledStartTime is set 2 min after the Lambda created the broadcast
CREATED = timedelta(minutes=2)
empty = [t(r["scheduled_start_utc"]) - CREATED for r in rows if not r["actual_start_utc"]]
# the outage: the longest gap between one broadcast's video ending and the next one's starting
gap = max(range(len(live) - 1), key=lambda i: live[i + 1][0] - live[i][1])
last_video_end, back_at = live[gap][1], live[gap + 1][0]
during = [e for e in empty if last_video_end < e < back_at]
last_created = max(during)

fig, ax = plt.subplots(figsize=(11, 3.3), dpi=150)
fig.patch.set_facecolor("white")
Y_LIVE, Y_EMPTY = 1.0, 0.0

for s, e in live:
    # the white edge separates neighbouring bars; a short bar still live would vanish under it
    ax.barh(Y_LIVE, mdates.date2num(e) - mdates.date2num(s), left=mdates.date2num(s), height=0.42,
            color=LIVE, edgecolor="white", linewidth=0 if e == NOW.astimezone(LAB) else 0.6)
ax.plot(empty, [Y_EMPTY] * len(empty), linestyle="none", marker="|", markersize=16, markeredgewidth=1.6,
        color=EMPTY)

# nothing created at all, from the last empty broadcast until video came back
ax.axvspan(last_created, back_at, color=NONE_FILL, zorder=0)
ax.text(RIGHT, -0.78, f"no broadcasts at all\n{last_created:%d %b %H:%M} – {back_at:%d %b %H:%M} (grey)",
        ha="right", va="center", fontsize=8.5, color=INK)
ax.annotate(f"back: {back_at:%a %d %b, %H:%M} MST\n(still live at {NOW.astimezone(LAB):%H:%M})",
            xy=(back_at, Y_LIVE + 0.21), xytext=(RIGHT, 1.62), fontsize=8.5, color=INK, ha="right",
            va="center", arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))

ax.annotate(f"last video: {last_video_end:%a %d %b, %H:%M} MST\n(the scheduled reboot)",
            xy=(last_video_end, Y_LIVE + 0.21), xytext=(last_video_end - (last_video_end - START) * 0.32, 1.62),
            fontsize=8.5, color=INK, ha="center",
            arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))
n_after = len(during)
ax.annotate(f"{n_after} broadcasts created after that,\nnone received video",
            xy=(last_video_end + (last_created - last_video_end) / 2, Y_EMPTY - 0.22),
            xytext=(last_video_end + (last_created - last_video_end) / 2 - (last_video_end - START) * 0.30, -0.78),
            fontsize=8.5, color=INK, ha="center", arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))
nov4 = [e for e in empty if e < last_video_end]
if nov4:
    ax.annotate(f"4 Nov: {len(nov4)} empty broadcasts;\nthe 21:00 reboot fixed it", xy=(nov4[0], Y_EMPTY - 0.22),
                xytext=(nov4[0] + (last_video_end - START) * 0.12, -0.78), fontsize=8.5, color=INK, ha="center",
                arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))

ax.set_yticks([Y_LIVE, Y_EMPTY], ["received video", "created, no video"], fontsize=9, color=INK)
ax.set_ylim(-1.15, 2.05)
ax.set_xlim(START, RIGHT)
ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 4, 8, 12, 16, 20, 24, 28], tz=LAB))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b", tz=LAB))
ax.xaxis.set_minor_locator(mdates.DayLocator(tz=LAB))
ax.tick_params(axis="x", labelsize=8.5, colors=INK2)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", which="major", color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.set_title("Powder-doser livestream (picam-d1pr): every broadcast since 1 Nov 2026", loc="left", fontsize=11,
             color=INK, pad=8)
fig.text(0.012, 0.015, "Lab time (MST). Each boot or watchdog restart of the camera Pi creates a broadcast through the "
         f"streaming Lambda; YouTube records whether it ever went live. Data: YouTube Data API, {NOW:%d %b %Y %H:%M} UTC.",
         fontsize=7.2, color=INK2)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(HERE / "timeline.png", facecolor="white")
print("wrote", HERE / "timeline.png")
