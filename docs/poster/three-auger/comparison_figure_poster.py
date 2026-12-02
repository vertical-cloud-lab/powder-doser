"""Figure 1 for the poster: the Quantos, today's 1-auger dispenser and the new 3-auger model, sized for one column.

This runs #204's `comparison_figure.py` (at 8575d60, on claude/issue-204-20261201-0628) with four changes for
the poster, and changes nothing else in it:

  * today's dispenser is Sam Charles's 11 Sep photo (`today_1auger_closeup.jpg`, the crop of the photo in the
    first draft's Figure 1) instead of a frame from the 30 Sep video, so it prints sharp;
  * the new model is take four's 24-degree render (`tristar_render.png`), the view in Figure 3;
  * the images are smaller and the small text bigger, so the figure reads at the width of one poster column;
  * the footnote moves into the poster's caption, where it can be set at caption size.

    python comparison_figure_poster.py /path/to/checkout-of-8575d60

writes figures/fig1_comparison.png and figures/fig1_comparison.json.  No CAD and no Onshape calls.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"


def main(checkout):
    src = Path(checkout) / "design" / "multi-auger-fixed-base" / "comparison_figure.py"
    spec = importlib.util.spec_from_file_location("comparison_figure", src)
    cf = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(src.parent))
    spec.loader.exec_module(cf)

    cf.POSTER = FIG                                   # cost.json and tristar_render.png are copied here
    cf.OUT = FIG / "fig1_comparison.png"
    cf.PHOTO_TODAY = FIG / "today_1auger_closeup.jpg"
    cf.RENDER_NEW = FIG / "tristar_render.png"
    cf.LAST_POSTER = HERE.parents[2] / "docs" / "poster" / "powder-doser-poster.pdf"
    cf.IMG_H, cf.IMG_MAXW = 2.7, 2.8
    cf.GAP_PAD = 0.18
    cf.NAME_PT, cf.COST_PT, cf.SUB_PT, cf.LOADED_PT = 20, 34, 15, 17
    cf.HEAD_PT, cf.DETAIL_PT, cf.TAG_PT, cf.FOOT_PT = 24, 17, 11, 1

    base_wording = cf.wording

    def wording(cost, n):
        cols, arrows, foot = base_wording(cost, n)
        cols[1]["tag"] = "photo: 11 Sep 2026"
        return cols, arrows, ""
    cf.wording = wording

    today = Image.open(cf.PHOTO_TODAY).convert("RGB")
    q, (err, xref) = cf.quantos_photo()
    res = cf.figure([q, today, cf.render_new()], json.loads((FIG / "cost.json").read_text()))

    # trim the white border (the footnote's empty line leaves some at the bottom), keep a small margin
    im = Image.open(cf.OUT).convert("RGB")
    a = np.asarray(im)
    ys, xs = np.nonzero((a < 250).any(axis=2))
    pad = 45
    box = tuple(int(v) for v in (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width),
                                 min(ys.max() + pad, im.height)))
    im.crop(box).save(cf.OUT, dpi=(300, 300))
    res.update(file=cf.OUT.name, trimmed_to_px=[box[2] - box[0], box[3] - box[1]],
               from_script=f"{src.relative_to(Path(checkout))} at 8575d60", images=dict(
                   quantos=dict(source="docs/poster/powder-doser-poster.pdf", pdf_xref=xref, size_px=list(q.size)),
                   today=dict(source="today_1auger_closeup.jpg (Sam Charles, 11 Sep 2026, #156)", size_px=list(today.size)),
                   new=dict(source="tristar_render.png (take four, 24 deg)")))
    (FIG / "fig1_comparison.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(res["layout_check"], indent=1), res["size_in"], res["trimmed_to_px"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/wt204"))
