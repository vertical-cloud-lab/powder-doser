# HIYER poster, December 2026: the three-auger doser (#225)

Ethan Webster's poster on the three-auger ("tri-star") design from
[#204](https://github.com/vertical-cloud-lab/powder-doser/issues/204), on the HIYER 2026/2027 template.

| File | What it is |
|---|---|
| [`three-auger-poster-draft1.pptx`](three-auger-poster-draft1.pptx) | Ethan's first draft, as attached on [#225](https://github.com/vertical-cloud-lab/powder-doser/issues/225#issuecomment-7331802117) (sha256 `c869e6d8…`) |
| [`three-auger-poster-draft2.pptx`](three-auger-poster-draft2.pptx) | **Second draft**: the first draft with the changes below |
| [`three-auger-poster-draft2.pdf`](three-auger-poster-draft2.pdf), [`.jpg`](three-auger-poster-draft2.jpg) | Previews of draft 2, rendered by LibreOffice (see "Check before printing") |
| [`build_poster.py`](build_poster.py) | Makes draft 2 from draft 1. Every wording change is in its `TEXT` table |
| [`module_figure.py`](module_figure.py) | Makes Figure 4 from #204's 300 dpi render |
| [`comparison_figure_poster.py`](comparison_figure_poster.py) | Makes Figure 1 by running #204's `comparison_figure.py` with poster settings |
| [`figures/`](figures) | The figures on the poster, and their inputs from #204 |

## What draft 2 changes

The template, the three columns, the section order, the authors and the acknowledgement are Ethan's. Draft 2 only
changes the following.

| Where | Draft 1 | Draft 2 | Why |
|---|---|---|---|
| Title | "…for Self-driving Labs", with "Labs" alone on line 2 | "Programmable Multi-Auger Powder Dispenser / for Self-Driving Labs" | The template asks for Title Case and line breaks that make the title fit nicely |
| Section sentences | 25–42 words (Introduction 33, Method 42), naming "Claude Fable AI" | 23–27 words, naming Claude | The template asks for one short sentence per section. The #204 runs used Claude **Opus** (`--model opus` in their run logs), not Fable |
| Figure 1 | Photo of today's doser, plus the sentence "The current design requires frequent manual auger-swapping…" | #204's comparison: Quantos → today's 1-auger dispenser → new 3-auger model, with prices and what each step improves | The template says "default to using visuals rather than words". It makes the swapping point and the cost point in one figure, and it uses the same photo |
| Figure 2 | Unchanged images; caption 41 words | Caption 30 words | Shorter, same meaning |
| Figure 3 | `tristar_labeled_balance.png` at 7.9 in | Same image, full column width | — |
| Figure 4 | A 1086 × 1448 px portrait copy of the module figure, 5.1 in wide | `fig4_module_functions.png` (3080 × 2260 px), made from the 300 dpi render, full column width | Sharper: the copy prints at about 140 dpi at 40 × 30 in, this one at about 240 dpi, with the same model, arrows and wording |
| QR code | "QR code to animation of the dispenser working will go here" | #204's QR tile, "Scan to watch it dose" | It is the code for the dosing animation |
| Future Work | 2 bullets | "Build and test the prototype" first, then the 2 bullets, shortened | The design is ready for prototyping, so that is the next step |
| Acknowledgements | 2 items | A 3rd item: the repository's address | The template's heading is "Acknowledgements and References" |

## Check before printing

1. **The QR code leads to a 404 until this branch is merged into `main`.** It points at
   `https://vertical-cloud-lab.github.io/powder-doser/static/videos/tristar_dosing.mp4`. The project page
   deploys only from `main`, so the video goes live once this branch (which carries
   `claude/issue-204-20261201-0529`, the branch that adds it) is merged. Then wait a few minutes for
   *Deploy project page* to run, and scan the printed code with a phone.
2. **The model's name.** Draft 2 says "Claude, Anthropic's AI agent". If some of the work was done with Fable outside
   these GitHub runs, put that back.
3. **The Quantos price.** $75,000 is the last poster's figure. `paper/background/01` estimates a standalone Quantos
   at $30,000–50,000, which would make "1/44 the price" 1/18 to 1/29.
4. **Names.** The author line has "William Mulberry"; the paper, README and last poster have "Will Mulberry".
5. **Acknowledgements.** The template says to ask your professor what else should be acknowledged (funding, for
   example).
6. **Print size.** The template's notes say the columns are 13.33 in wide, so the 26.7 × 20 in slide prints at
   150 %, as 40 × 30 in. At that size the section text is 50 pt, the captions 32 pt, Figure 4's callouts 27 pt
   (titles) and 18 pt (text), and Figure 1's small text 15 pt (its photo credits 11 pt). The QR code prints
   8 cm wide, which #204's scan test puts at readable from about 1 m.
7. **Open it in PowerPoint once.** The previews come from LibreOffice, with Liberation Serif standing in for Times
   New Roman. The two fonts have the same widths, so the line breaks should match, but check that no section
   sentence has grown by a line.

## Where the figures come from

All from the #204 branch `claude/issue-204-20261201-0628` at
[`8575d60`](https://github.com/vertical-cloud-lab/powder-doser/tree/8575d60/design/multi-auger-fixed-base/poster),
which has every earlier #204 branch in it.

| Poster | File | Made by |
|---|---|---|
| Figure 1 | `figures/fig1_comparison.png` (3835 × 1486 px) | `comparison_figure_poster.py`: #204's `comparison_figure.py`, unchanged, with Sam Charles's 11 Sep photo of today's doser (the crop of draft 1's Figure 1) in place of a video frame, take four's 24° render (the view in Figure 3), smaller images and bigger small text. Its footnote is in the caption instead |
| Figure 2 | Ethan's two images | Unchanged |
| Figure 3 | `figures/tristar_labeled_balance.png` | Unchanged (#204's `poster_balance_module.py`) |
| Figure 4 | `figures/fig4_module_functions.png` (3080 × 2260 px) | `module_figure.py`: #204's `tristar_module_functions.png`, cropped to the model and not rescaled. The rotate and tap leaders stay on their own pixels; the tilt leader is painted out across the leg and redrawn to the same anchor. Same wording, Carlito font, bigger |
| QR code | `figures/qr_tile.png` | Unchanged (#204's `qr_code.py`); it decodes to the address above |

## Rebuild

```bash
pip install python-pptx pillow numpy matplotlib pymupdf
git worktree add /tmp/wt204 8575d60
python comparison_figure_poster.py /tmp/wt204   # figures/fig1_comparison.png
python module_figure.py                         # figures/fig4_module_functions.png
python build_poster.py                          # three-auger-poster-draft2.pptx
soffice --headless --convert-to pdf three-auger-poster-draft2.pptx
```

None of this uses CAD, Onshape or any API.
