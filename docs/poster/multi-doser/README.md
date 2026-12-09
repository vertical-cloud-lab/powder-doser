# The multi-doser poster: landscape and portrait drafts, a digital copy of the first poster, two animations

Poster drafts for the three-auger ("multi-") doser of [#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204),
which Ethan Webster is presenting at HIYER ([#225](https://github.com/vertical-cloud-lab/powder-doser/issues/225)),
asked for in [PR 227](https://github.com/vertical-cloud-lab/powder-doser/pull/227). They are built from the lab's first
powder-doser #betterposter, Ethan's drafts in [`../three-auger/`](../three-auger) and what Philip Lampkin (chemist,
University of Utah) wrote in this repo. Ideas for swapping every piece are in [`IDEAS.md`](IDEAS.md).

| File | What it is |
|---|---|
| [`landscape-c/`](landscape-c) | **Newest (5 Dec): poster C**, on the first powder-doser poster's landscape layout: its cost figure and text word for word, the chemistry top left, generative prototyping as a prompt → output chain bottom left, headshots with names, the BYU VCL and BYU logos, no fine print or issue numbers. Landscape 54 × 36 in: [PDF](landscape-c/poster.pdf), [PNG](landscape-c/poster.png), [PPTX](landscape-c/poster.pptx). Portrait 36 × 48 in, on the first poster's portrait layout: [PDF](landscape-c/poster-portrait.pdf), [PNG](landscape-c/poster-portrait.png), [PPTX](landscape-c/poster-portrait.pptx); **the landscape at HIYER's size** (its template slide, 26.7 × 20 in, since 9 Dec; it replaces the portrait at that size made earlier that day): [PDF](landscape-c/poster-hiyer.pdf), [PNG](landscape-c/poster-hiyer.png), [PPTX](landscape-c/poster-hiyer.pptx). Since 9 Dec its billboard is the student's "answer to chemists' prayers" and its QR code opens the project page's three-auger section; options for the chemistry panel and published figures in [`landscape-c/chemistry-options/`](landscape-c/chemistry-options) |
| [`poster-landscape.html`](poster-landscape.html) | 54 × 36 in draft. Open it in a browser: the two animation panels play. [PDF](poster-landscape.pdf), [PNG](poster-landscape.png), [PPTX](poster-landscape.pptx) |
| [`poster-portrait.html`](poster-portrait.html) | 36 × 48 in draft with a different billboard. [PDF](poster-portrait.pdf), [PNG](poster-portrait.png), [PPTX](poster-portrait.pptx) |
| [`poster-landscape-panels-b.html`](poster-landscape-panels-b.html), [`poster-portrait-panels-b.html`](poster-portrait-panels-b.html) | **The newest:** the same posters with five static panels in place of the animations and cards, and the billboard "We designed a three-powder doser to run overnight" (Edison's wording). [Landscape PDF](poster-landscape-panels-b.pdf) ([fitted to 40 × 30 in](poster-landscape-panels-b-40x30.pdf)), [PNG](poster-landscape-panels-b.png), [PPTX](poster-landscape-panels-b.pptx) · [Portrait PDF](poster-portrait-panels-b.pdf) ([fitted to 30 × 40 in](poster-portrait-panels-b-30x40.pdf)), [PNG](poster-portrait-panels-b.png), [PPTX](poster-portrait-panels-b.pptx) |
| [`poster-landscape-panels.html`](poster-landscape-panels.html), [`poster-portrait-panels.html`](poster-portrait-panels.html) | The same with the team's billboard. [Landscape PDF](poster-landscape-panels.pdf) ([fitted to 40 × 30 in](poster-landscape-panels-40x30.pdf)), [PNG](poster-landscape-panels.png), [PPTX](poster-landscape-panels.pptx) · [Portrait PDF](poster-portrait-panels.pdf) ([fitted to 30 × 40 in](poster-portrait-panels-30x40.pdf)), [PNG](poster-portrait-panels.png), [PPTX](poster-portrait-panels.pptx) |
| [`poster-landscape-panels-b-no-video.pdf`](poster-landscape-panels-b-no-video.pdf), [`poster-portrait-panels-b-no-video.pdf`](poster-portrait-panels-b-no-video.pdf), and A's [`poster-landscape-panels-no-video.pdf`](poster-landscape-panels-no-video.pdf), [`poster-portrait-panels-no-video.pdf`](poster-portrait-panels-no-video.pdf) | The posters without the YouTube placeholder and its "Watch the animations" line, ready to print before the playlist exists. B landscape: [PNG](poster-landscape-panels-b-no-video.png), [PPTX](poster-landscape-panels-b-no-video.pptx), [fitted to 40 × 30 in](poster-landscape-panels-b-no-video-40x30.pdf) · B portrait: [PNG](poster-portrait-panels-b-no-video.png), [PPTX](poster-portrait-panels-b-no-video.pptx), [fitted to 30 × 40 in](poster-portrait-panels-b-no-video-30x40.pdf) · A landscape: [PNG](poster-landscape-panels-no-video.png), [PPTX](poster-landscape-panels-no-video.pptx), [fitted to 40 × 30 in](poster-landscape-panels-no-video-40x30.pdf) · A portrait: [PNG](poster-portrait-panels-no-video.png), [PPTX](poster-portrait-panels-no-video.pptx), [fitted to 30 × 40 in](poster-portrait-panels-no-video-30x40.pdf) |
| [`panels/`](panels) | The five static panels (a pictograph for the plum column and four cards for the 2 × 2 grid), how they follow Doumont and #betterposter, eleven Edison reviews (one of poster C), sources, and the scripts that build the four posters above (and their copies fitted to a 40 × 30 in board) ([README](panels/README.md)) |
| [`IDEAS.md`](IDEAS.md) | Billboard sentences, titles and panel swaps, with where each comes from, and what to check with Philip |
| [`original/`](original) | The digital copy of Sterling's poster: `poster.html` and a one-slide `poster.pptx`, made by `pptx_to_html.py` |
| [`animations/dosing_schedule.html`](animations/dosing_schedule.html) | Animation 1, why dose powder on a schedule: Philip's block-copolymer dosing program, by hand vs. the doser ([MP4](animations/media/dosing_schedule.mp4), [GIF](animations/media/dosing_schedule.gif)) |
| [`animations/prompt_to_outcome.html`](animations/prompt_to_outcome.html) | Animation 2, how the doser was designed: #204 from the first ask to the design, in the style of the AI-design deck ([MP4](animations/media/prompt_to_outcome.mp4), [GIF](animations/media/prompt_to_outcome.gif)) |
| [`figures/`](figures) | Print stills of the animations (`key_figure.png`, `schedule_still.png`, `process_still.png`), the bottleneck panel from the second deck, the BYU logo |
| `betterposter.css`, `build.py`, `preview.js`, `fonts/` | The HTML #betterposter template from [byu-vcl PR 495](https://github.com/vertical-cloud-lab/byu-vcl/pull/495) at `67f9a34`, unchanged |
| [`multidoser.css`](multidoser.css) | The two layouts on top of it, in the first poster's colours (plum, gold, one purple accent) |
| [`html_to_pptx.py`](html_to_pptx.py) | Makes the PPTX copy of a poster: text stays text, and the animation panels become videos with the still as their poster frame |

## Building

```bash
pip install playwright pillow segno imageio-ffmpeg python-pptx
export CHROME=/usr/bin/google-chrome          # or: playwright install chromium

python build.py poster-landscape.html         # checks (overflow, type size, billboard), then build/*.pdf and *.png
python build.py poster-portrait.html
python html_to_pptx.py poster-landscape.html  # build/poster-landscape.pptx
python html_to_pptx.py poster-portrait.html
cp build/poster-*.{pdf,png,pptx} .            # build/ is git-ignored

cd animations
python record.py dosing_schedule.html --gif --stills 9,12,31,44,53,62,65.5,70    # media/: MP4, GIF, stills
python record.py prompt_to_outcome.html --gif --stills 5,14,17,28,36,52,58,66,76
python figure_still.py dosing_schedule.html 53 ../figures/schedule_still.png --scale 2
python figure_still.py prompt_to_outcome.html 52 ../figures/process_still.png --scale 2
python figure_still.py dosing_schedule.html 53 ../figures/key_figure.png --clip 870,244,1010,662 --scale 4
```

`key_figure.png` is that last clip with the counter row (`--clip 1236,905,644,108 --scale 4`) pasted 20 px under it,
260 px right of centre. In a browser the posters play the MP4s; printed (and in `build.py`'s PDF) they show the stills.
The PPTX copies keep Chrome's line breaks, with wrapping turned off (PowerPoint knows neither `white-space: nowrap`
nor `<wbr>`), so a line you lengthen in PowerPoint needs a line break of its own. The PPTX files of the two drafts
above predate that and may wrap a line differently from their PDFs; the panel posters' are current.
Each animation is a single HTML page driven by `renderAt(t)`, so `record.py` captures it frame by frame and any
frame can be re-made exactly.

## What Philip said

Every quote on the posters and in the animations, checked word for word against the comments on 2026-12-04.
All are his, in this repo; the 24 Jul notes are his, posted by Sterling.

| When | Where | What |
|---|---|---|
| 2026-10-20 | [#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-6298772227) | "Monomers could be dosed sequentially (i.e., dose once, then wait an hour, then dose the other) to get discrete blocks of monomer A and then B. Alternatively, monomers could be dosed simultaneously to get a "mixed" block where both A and B are present." / "Let's assume we'd want to dose 0.25 to 5 g of monomer at a time." / "…at the end of the reaction we'd want anywhere between 5 to 25 g of polymer!" / "The goals is to allow the doser to dose repeatedly over several hours, yielding long block copolymers with specific sequences." / "2 powders are fine for the demonstration!" |
| 2026-11-10 | [#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204#issuecomment-6756895160) | On the three-auger render: "looks well-suited for dosing into a beaker or Erlenmeyer flask. Both reaction vessels are suitable for running long term polymerization to yield block copolymers." |
| 2026-07-24 | [#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-5074182337) | Glovebox trial: "Getting the device into and dosing solids within the glovebox wirelessly using Claude as the control agent worked!", "The 1 mL auger with chunky solid norborene monomer worked well.", "the Lessard lab would like to build a few!", and the block-copolymer idea: "sequentially dosing monomers into an ongoing reaction" |
| 2026-07-02 | [#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117#issuecomment-4869135295) | AIBN for frontal polymerizations, run neat (so a solid doser beats stock solutions); Grubbs G2 in a glovebox, where "Precisely and accurately weighing solids in gloveboxes is a time-intensive pain"; toxic solids; teaching labs |
| 2026-06-30 | [#117](https://github.com/vertical-cloud-lab/powder-doser/issues/117) (body, relayed) | 0.1–10 mg into vials or 96-well plates; 0.5–3 mg of initiator into 10 mm test tubes; many dosers in parallel, for many vessel types |
| 2026-06-30 | [PR 91](https://github.com/vertical-cloud-lab/powder-doser/pull/91#issuecomment-4845822397) (relayed) | "generative AI can quickly get you \~80% of the way to a very useful device that changes what chemists can accomplish" |

**What he didn't say**, so the posters don't say it for him: no continuous stream, feed rate or overnight
dosing (his protocol is separate doses with waits); no named monomers or model reaction (the slides he offered
never reached GitHub); nothing about how he doses today. The animation's doses (1 g an hour apart, and the
scene-3 program) are made up within his numbers, and it says so on screen.

## The YouTube playlist

Not done yet. The two animations are ready to upload (`youtube/yt_service.py upload …`), but the repo's token can
upload and list only: it can't create a playlist or add to one, so the playlist needs Sterling (or the full-control
token). Following the lab's rule, these drafts would go up **unlisted**. Both posters have a dashed placeholder where
the playlist QR goes: put the playlist URL in a `<div class="qr" data-qr="…">` in place of the `qr-todo` box and rebuild.
For the four panel posters, `python panels/make_poster.py --playlist <URL>` does that (or `--no-playlist` leaves
the block out); then rebuild them as in [`panels/README.md`](panels/README.md#rebuilding).

## Before printing

1. Ask Philip whether he's OK being named and quoted (posters and videos), and the other questions at the end of
   [`IDEAS.md`](IDEAS.md).
2. Pick one billboard per poster (`IDEAS.md` §1); the PDFs are drafts.
3. Replace the playlist placeholder with a real QR, and scan both QR codes from the printed size. Or print a poster without the block (`poster-*-panels*-no-video.pdf`, A or B); the project page still has the lab's powder-doser playlist, though not these animations.
4. The price line uses $75,000 for a Quantos, as the first poster did; `paper/background/01` puts a standalone
   Quantos at $30,000–50,000 (see [`../three-auger/README.md`](../three-auger/README.md)).
5. Re-run `python build.py …` with no errors before sending a PDF to the printer, and ask for matte or satin
   paper (gloss shows the room's lights on the dark plum).
6. For the panel posters, follow [`panels/README.md`](panels/README.md#what-is-illustrative-and-what-to-check-before-printing):
   print the letter-size proof tiles at 100 % to check the type and scan the QR code at its printed size.
7. **Check the board.** These posters are 54 × 36 and 36 × 48 in, but HIYER's template (Ethan's poster) is laid out
   for 40 × 30 in. The panel posters come fitted to 40 × 30 in (landscape, at 74 %) and 30 × 40 in (portrait, at
   83 %) as well; the table in [`panels/README.md`](panels/README.md#what-is-illustrative-and-what-to-check-before-printing)
   says what the type becomes, and how to put the cards into HIYER's template itself instead (89 % in one of its
   columns).
