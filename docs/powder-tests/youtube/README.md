# The eight walkthroughs on YouTube

[**Eight standard powder tests, animated: flow, density, angle of repose, size, moisture and shear**](https://www.youtube.com/watch?v=LfEAPJNBUk8)
is on the BYU Vertical Cloud Lab channel: public, uploaded 28 Nov 2026 with subscribers notified, as asked in
[PR #190](https://github.com/vertical-cloud-lab/powder-doser/pull/190#issuecomment-7246664590).

It is 4:28 at 1280 × 720 and 30 fps:

- a 10 s intro card that lists the tests and says that every number on screen is illustrative;
- for each test, a 2 s numbered card, then its clip from [`../animations/`](../animations/), unchanged;
- a 13 s closing card of approximate costs, in-house or sent out, from [`../costs.csv`](../costs.csv).

There is no narration. The file has a silent audio track, so tools that expect one can cut from it.

| File | What it is |
|---|---|
| [`build_cut.py`](build_cut.py) | Draws the cards in the clips' own style, joins them with the clips (ffmpeg, x264 CRF 18), and writes `cut.json` and `description.txt` |
| [`cards/`](cards/) | The intro card, the eight numbered cards and the costs card |
| [`cut.json`](cut.json) | Where every card and clip starts in the video, to the frame. A time *t* in a clip is its `start_s` + *t* in the video |
| [`description.txt`](description.txt) | The description exactly as uploaded. The helper added the last line; the YouTube chapters are in it |
| [`upload.json`](upload.json) | The video's id, title, tags and privacy, when it was uploaded, and the sha256 of the file that went up |

The MP4 that went up isn't committed. Rebuild it with:

```bash
pip install pillow matplotlib imageio-ffmpeg
python build_cut.py --out /tmp/powder_tests_cut.mp4
```

The upload used `youtube/yt_service.py` from `main` (see CLAUDE.md, "YouTube uploads"). The video's id, its start
times and each clip's highlight shot in it are also in [`../vertical-lab/manifest.json`](../vertical-lab/manifest.json),
for the vertical lab's highlight on byu-vcl.

The upload token can't edit or delete a video, so a change to the title, description or privacy needs Sterling.
