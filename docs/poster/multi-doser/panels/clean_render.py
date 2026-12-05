"""Remove the 16 callouts from #204's labelled render of the tri-star over the balance.

poster_balance_module.py (issue #204, branch claude/issue-204-20261201-0628) drew each callout as a 4 px grey
leader with an 11 px white halo, from a dot at the part (anchor) to an elbow 10 px outside the render, then
across to the name in the side margin. balance_module.json records every anchor and label height, so the
leaders can be masked exactly and inpainted, and the margins cropped off. Re-rendering instead would need
Onshape STL exports, and the Onshape API is out of calls (HTTP 402).

The inpainting is OpenCV's frequency-selective reconstruction (cv2.xphoto, FSR_BEST, about 2.5 min), which rebuilds
the edges a leader crossed. Plain cv2.inpaint (Telea) smeared each of those edges sideways into a pale smudge,
visible on the proof tiles; it is the fallback when opencv-contrib isn't installed.

    pip install opencv-contrib-python-headless      # for cv2.xphoto
    python clean_render.py   ->  assets/tristar_balance_clean.jpg (+ assets/tristar_balance_clean.json)
"""
import json
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "three-auger" / "figures" / "tristar_labeled_balance.png"
META = HERE / "assets" / "balance_module_labels.json"   # copied from the #204 branch

MARGIN, W_RENDER, NAME_PX = 820, 2200, 84               # poster_figures.LABEL_MARGIN, render width, NAME_PX


def inpaint(img, mask):
    """Fill the masked pixels: FSR on the mask's bounding box (the rest of the render is left as it is)."""
    if not hasattr(cv2, "xphoto"):
        print("cv2.xphoto missing (pip install opencv-contrib-python-headless): falling back to Telea, which smears")
        return cv2.inpaint(img, mask, 9, cv2.INPAINT_TELEA)
    ys, xs = np.nonzero(mask)
    y0, y1 = max(ys.min() - 64, 0), min(ys.max() + 64, img.shape[0])
    x0, x1 = max(xs.min() - 64, 0), min(xs.max() + 64, img.shape[1])
    sub, known = img[y0:y1, x0:x1].copy(), cv2.bitwise_not(mask[y0:y1, x0:x1])   # FSR wants 0 where missing
    dst = np.zeros_like(sub)
    cv2.xphoto.inpaint(sub, known, dst, cv2.xphoto.INPAINT_FSR_BEST)
    out = img.copy()
    out[y0:y1, x0:x1] = dst
    return out


def main():
    img = cv2.imread(str(SRC), cv2.IMREAD_COLOR)
    labels = json.loads(META.read_text())["labels"]
    mask = np.zeros(img.shape[:2], np.uint8)
    for lab in labels:
        ax, ay = lab["anchor"]
        ly = lab["label_y"] + NAME_PX * 0.55 - NAME_PX * 1.05 / 2      # where the leader meets the name
        ex = MARGIN - 10 if lab["side"] == "L" else W_RENDER + MARGIN + 10
        cv2.line(mask, (int(ax), int(ay)), (int(ex), int(round(ly))), 255, 17, cv2.LINE_AA)
        cv2.circle(mask, (int(ax), int(ay)), 15, 255, -1, cv2.LINE_AA)
    mask = (mask > 0).astype(np.uint8) * 255
    out = inpaint(img, mask)
    x0, x1 = MARGIN + 6, MARGIN + W_RENDER - 6
    crop = out[:, x0:x1]
    cv2.imwrite(str(HERE / "assets" / "tristar_balance_clean.jpg"), crop, [cv2.IMWRITE_JPEG_QUALITY, 92])
    (HERE / "assets" / "tristar_balance_clean.json").write_text(json.dumps({
        "source": "docs/poster/three-auger/figures/tristar_labeled_balance.png (#204, 1 Dec 2026)",
        "crop_x": [x0, x1], "size": [crop.shape[1], crop.shape[0]],
        "anchors_in_crop": {l["key"]: [l["anchor"][0] - x0, l["anchor"][1]] for l in labels},
        "beaker_rim_in_crop": [1838 - x0, 830],
    }, indent=1) + "\n")
    print("wrote", crop.shape)


if __name__ == "__main__":
    main()
