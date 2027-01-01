#!/usr/bin/env python3
"""Compare regenerated figure PDFs with the committed ones.

For each pair: page count, page size, extracted text (pypdf) and a pixel diff of
every page rasterised at 100 dpi (PyMuPDF; pip install pymupdf).  A pixel counts
as different if any channel differs by more than 16/255.

Usage: python compare_pdfs.py REAL_REPO STAGE1_PAPER STAGE2_EXPORT > pdf_compare.csv
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pymupdf
from pypdf import PdfReader

REAL, STAGE1, EXPORT = (Path(p) for p in sys.argv[1:4])

# (path under paper/, stage that regenerated it)
ITEMS = [
    ("v2/figures/doser_a_photo.pdf", 2), ("v2/figures/doser_b_exploded.pdf", 2),
    ("v2/figures/doser_c_auger.pdf", 2), ("v2/figures/doser_d_cam.pdf", 2),
    ("v2/figures/timeline_a.pdf", 1), ("v2/figures/timeline_b_band.pdf", 1),
    ("v2/figures/redesign_a_tapcollar.pdf", 1), ("v2/figures/redesign_b_auger.pdf", 1),
    ("v2/figures/redesign_c_bracket.pdf", 1), ("v2/figures/dosing.pdf", 2),
    ("v2/figures/use_a_fill.pdf", 2), ("v2/figures/use_b_fit.pdf", 2),
    ("v2/figures/use_c_ready.pdf", 2), ("v2/figures/use_d_augers.pdf", 2),
    ("v2/figures/openloop_a_rev.pdf", 1), ("v2/figures/openloop_b_tap.pdf", 1),
    ("v2/figures/openloop_c_time.pdf", 1), ("v2/figures/closedloop.pdf", 1),
    ("v2/figures/figS_assembly_exploded.pdf", 1), ("figures/figS_assembly_steps.pdf", 1),
    ("figures/figS1_nozzles.pdf", 1), ("figures/figS_workflow.pdf", 1),
    ("v2/figures/figS_cad_comparison.pdf", 1), ("v2/figures/figS_rev_variation.pdf", 1),
    ("figures/figS2_bench.pdf", 1), ("figures/figS_noise_after_actuation.pdf", 2),
    ("figures/figS_dose_traces.pdf", 2), ("v2/figures/figS_dose_time.pdf", 1),
    ("figures/figS3_ai_usage.pdf", 1),
]


def text(path):
    return [" ".join((p.extract_text() or "").split()) for p in PdfReader(path).pages]


def raster(path):
    doc = pymupdf.open(path)
    out = []
    for page in doc:
        pix = page.get_pixmap(dpi=100)
        out.append(np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3])
    return out, [tuple(round(v, 2) for v in p.rect[2:]) for p in doc]


w = csv.writer(sys.stdout)
w.writerow(["item", "stage", "pages", "page_size_same", "text_same", "text_diff",
            "pixels_differing_pct", "max_channel_diff"])
for rel, stage in ITEMS:
    new = (STAGE1 / rel) if stage == 1 else (EXPORT / "paper" / rel)
    old = REAL / "paper" / rel
    if not new.exists():
        w.writerow([rel, stage, "", "", "", "not regenerated", "", ""])
        continue
    tn, to = text(new), text(old)
    tdiff = ""
    if tn != to:
        a, b = " ".join(tn).split(), " ".join(to).split()
        sa, sb = set(a), set(b)
        tdiff = f"new-only: {sorted(sa - sb)[:12]}; committed-only: {sorted(sb - sa)[:12]}"
    (rn, sn), (ro, so) = raster(new), raster(old)
    if sn != so or len(rn) != len(ro):
        w.writerow([rel, stage, f"{len(rn)}/{len(ro)}", f"{sn} vs {so}", tn == to, tdiff, "", ""])
        continue
    diffpix = total = 0
    mx = 0
    for a, b in zip(rn, ro):
        d = np.abs(a.astype(int) - b.astype(int)).max(axis=2)
        diffpix += int((d > 16).sum())
        total += d.size
        mx = max(mx, int(d.max()))
    w.writerow([rel, stage, len(rn), True, tn == to, tdiff,
                f"{100 * diffpix / total:.4f}", mx])
