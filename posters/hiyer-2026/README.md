# HIYER poster: the BYU Vertical Cloud Lab

A 48 × 36 in poster for HIYER (High Impact BYU Experiential Research) on the BYU Vertical Cloud Lab
([issue 236](https://github.com/vertical-cloud-lab/powder-doser/issues/236)), in BYU navy (`#002E5D`), royal
(`#0062B8`) and white.

- **[`HIYER_poster_Vertical_Cloud_Lab.pptx`](HIYER_poster_Vertical_Cloud_Lab.pptx)**: one 48 × 36 in slide. Every
  text box, photo, arrow and drawing is its own PowerPoint object, so all of it can be edited in PowerPoint.
- **[`HIYER_poster_Vertical_Cloud_Lab.pdf`](HIYER_poster_Vertical_Cloud_Lab.pdf)**: the same slide as a print-ready
  48 × 36 in PDF.

**Type sizes** ([asked for on the issue](https://github.com/vertical-cloud-lab/powder-doser/issues/236)): the title
is 72 pt and every small word is 32 pt: body text, bullets, captions, labels, the facts at the bottom of each step
and the footer. Headings sit between the two: the subtitle, card titles and step numbers are 44 pt, and the
presenter's name and "Tests running now" 40 pt. The words drawn into the pictures print at 32 pt too: the powder-bed
and stress-test drawings are placed at their natural size, and the "100 µm" scale bar is sized for its frame.
[`scripts/build_poster.py`](scripts/build_poster.py) lists the sizes it used and checks that every text box's words
fit it.

![Poster preview](preview.png)

*The preview and the PDF are the .pptx itself, drawn by LibreOffice ([`scripts/render.sh`](scripts/render.sh)) with
Liberation Sans standing in for Arial (the two have the same letter widths), so PowerPoint should wrap the lines the same
way. Open the .pptx to check before printing.*

## What's on it

The order asked for in the issue:

1. **Title band:** HIYER logo, "The BYU Vertical Cloud Lab", the subtitle "A lab that runs itself, inventing new metals
   for space", the presenter (Paul Andersen), and the BYU Mechanical Engineering logo.
2. **What Is the Vertical Cloud Lab?** A lab designed to run automatically, without the scientist needing to be there,
   with a render of the lab.
3. **Our Goal: New Metals for Space**, with the tests running now and a photo of the lab's robotic powder doser.
4. **Three steps, left to right, joined by arrows:**
   1. **The atomizer:** aluminum rods filled with other metals melt, drip onto a vibrating plate, and freeze into
      powder. The atomizer, then melt → drip → powder, with arrows pointing to the new powder.
   2. **The laser powder-bed printer:** a cut-away drawing of the powder bed, with the laser fusing powder into solid
      parts, and a photo of printed test bars on the build plate.
   3. **Shear and stress tests:** a drawing of a bar being pulled until it breaks, an arrow to a rocket badge for
      space-program testing, and a photo of the lab's bars after their pull tests.
5. **Footer:** the professors (Sam Charles, Will Mulberry, Luke Winters and Sterling Baird) in the bottom left corner,
   thanks, and the Vertical Cloud Lab logo with a link and QR code to the lab's website.

## Before printing

- **Names.** Paul Andersen is the presenter (title band), and the professors are Sam Charles, Will Mulberry, Luke
  Winters and Sterling Baird (bottom left). Check the spelling and order, and add any teammates HIYER wants listed.
- **Size.** It's 48 × 36 in, as asked. Another HIYER poster this term
  ([digital-wetlab #99](https://github.com/vertical-cloud-lab/digital-wetlab/issues/99)) was made 26.7 × 20 in, which
  its README calls the size the class sets. Check which one HIYER wants. Both are 4:3, so this one prints at
  26.7 × 20 in without any change to the layout (print the PDF with "fit to page").
- **Shear tests.** The lab's repositories record pull (tensile) tests on printed bars, but no shear tests yet. The poster says the parts go through "stress tests (pulling) and shear tests (sliding)", as the issue asked;
  check with the lab that shear tests are planned or running.
- **The lab image is a render** of the vertical-lab design study, not a photo, and its caption says so.
- **Photo resolution.** The atomizer photos are frames from the lab's videos, about 110 to 150 dpi at print size. That
  is fine from a few feet away but soft up close. Swap in full-resolution photos if you have them (right-click →
  *Change Picture* keeps the size and position).
- **Print a letter-size proof first,** and scan the QR code (bottom right) from it. It opens
  <https://vertical-cloud-lab.github.io/>.

## Where everything comes from

| On the poster | Source |
|---|---|
| HIYER and BYU Mechanical Engineering logos | `docs/hiyer-poster-2026/assets/` in digital-wetlab at [`a2b2be6`](https://github.com/vertical-cloud-lab/digital-wetlab/tree/a2b2be6b22cec884233770b15d4cecdeeb0187c9/docs/hiyer-poster-2026/assets), taken from the HIYER draft poster on [digital-wetlab #99](https://github.com/vertical-cloud-lab/digital-wetlab/issues/99) |
| Vertical Cloud Lab logo (footer) | `docs/static/images/vcl-lockup.png` in vertical-cloud-lab.github.io at [`f2c489a`](https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489ab3adb056d96c8ab31c16222aa634ceb9c/docs/static/images/vcl-lockup.png), made white |
| Vertical lab render | `docs/vertical-lab/static/images/teaser.jpg` in byu-vcl at [`2e28398`](https://github.com/vertical-cloud-lab/byu-vcl/blob/2e2839890555ad2ed6bb0525bd56619066ac73c8/docs/vertical-lab/static/images/teaser.jpg), the vertical-lab design study, cut to drop its title, slide counter and caption |
| Atomizer | `docs/static/images/yt_firstrun.jpg` in digital-alloy-lab at [`5502b95`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5502b951aa3ee306bd1080b071701e3752467327/docs/static/images/yt_firstrun.jpg), a frame of the [first run](https://youtu.be/58wJ_Khwgyk), cut to the chamber and generator |
| Melt and drip frames | panels 1 and 2 of `docs/static/images/teaser.jpg` in digital-alloy-lab at [`5502b95`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/5502b951aa3ee306bd1080b071701e3752467327/docs/static/images/teaser.jpg): 630 bronze melting on 27 Oct 2026 ([video](https://youtu.be/2brsz-90seg)) and the 10 Nov 2026 run through the chamber window ([video](https://youtu.be/A9JGApq1X-A)) |
| Powder | `sem_200x.png` in digital-alloy-lab [`9ae2c34`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/9ae2c34/preliminary-data/sem-eds-atomized-powders/nab-c63000-k7m2q9): the lab's atomized nickel aluminum bronze powder at 200×. The 100 µm scale bar is sized from the 200 µm bar on digital-alloy-lab's own copy (`powder_sem.jpg`), 1.14 µm per pixel |
| Robotic powder doser | this repo's [`docs/static/images/teaser_al4047_dose.jpg`](../../docs/static/images/teaser_al4047_dose.jpg): the doser weighing Al 4047 for an atomizer charge, 30 Sep 2026 ([#166](https://github.com/vertical-cloud-lab/powder-doser/pull/166)) |
| Printed test bars | `coupons-on-build-plate.jpg` in digital-alloy-lab [`9ae2c34`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/9ae2c34/preliminary-data/tensile-alsi10mg-utah): ten AlSi10Mg bars printed on the University of Utah's Aconity MIDI, April 2026 |
| Bars after the pull tests | `coupons-after-test.jpg` in the same folder (pulled at BYU on 29 Apr 2026). A red tape label in the corner is covered with a patch of the same table |
| "¼ inch thick held about 3,000 lb" | `results.csv` in the same folder: the four valid tests broke at 368 to 390 MPa on 35.3 to 36.0 mm² (6 × 6 mm) sections, 13.3 to 13.8 kN, or 2,980 to 3,090 lb |
| "vibrates 40,000 times a second" | the atomizer's 40 kHz ultrasonic plate (its HMI in the first-run frame, and the 40 kHz bench scan on the digital-alloy-lab project page) |
| "Aluminum rods filled with other metals" | digital-alloy-lab project page: a new composition's charge is "a short cup machined from aluminum bar and filled with the alloying additions", melted under argon |
| "which of 15 elements to mix next" | digital-alloy-lab's TMS 2027 ultrasonic atomization abstract: a palette of 15 alloying elements |
| Powder bed, stress test and rocket drawings | drawn for this poster: [`scripts/draw_figures.py`](scripts/draw_figures.py) writes [`svg/`](svg) |

## Rebuilding

Needs Python with `python-pptx`, `Pillow`, `numpy`, `segno` and `pymupdf`, the GitHub CLI (`gh`, to fetch the pinned
photos), Google Chrome (to draw the SVGs) and LibreOffice (to render the preview).

```
python scripts/draw_figures.py     # svg/*.svg
python scripts/make_assets.py      # assets/: fetches and crops the photos, renders the drawings, makes the QR code
                                   #   (or name steps: photos, powder, logos, qr, drawings)
python scripts/build_poster.py     # HIYER_poster_Vertical_Cloud_Lab.pptx
scripts/render.sh                  # HIYER_poster_Vertical_Cloud_Lab.pdf and preview.png
```

The text, sizes and positions are all in [`scripts/build_poster.py`](scripts/build_poster.py). Edits made in
PowerPoint are lost if the script is run again, so pick one way to edit and stay with it.
