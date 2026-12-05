# The powder-doser #betterposter, as HTML and as a one-slide PPTX

A copy of slide 1 of `powder-doser-betterposter.pptx` (Sterling's SharePoint, 54 × 36 in), the
landscape version of the lab's first powder-doser poster. The portrait version is already public at
[`docs/static/powder-doser-poster.pdf`](../../../static/powder-doser-poster.pdf).

| File | What it is |
|---|---|
| [`poster.html`](poster.html) | The digital copy. Every shape keeps its PowerPoint position in inches and every word is real text, so it can be edited, diffed and printed from a browser (54 × 36 in page) |
| [`poster.pptx`](poster.pptx) | The same slide alone (9.7 MB instead of 42 MB: slides 2–29 were working slides and the #betterposter guide) |
| [`preview.jpg`](preview.jpg) | `poster.html` rendered by Chrome |
| [`pptx_to_html.py`](pptx_to_html.py) | Makes both from the deck |
| [`assets/`](assets) | The slide's pictures, uncropped (the crops are in the HTML) |

```bash
pip install python-pptx lxml
python pptx_to_html.py powder-doser-betterposter.pptx --slide 1 --out .
```

The fonts are Segoe UI on Windows, where the poster was made, and PosterSans (Lato, in
[`../fonts/`](../fonts)) everywhere else, so on Linux and macOS some lines break in different places.
78 ink dots of 0.02 in left on the slide by a pen are skipped.
