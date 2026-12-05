"""Remove the 16 callouts from #204's labelled render of the tri-star over the balance.

poster_balance_module.py (issue #204, branch claude/issue-204-20261201-0628) drew each callout as a 4 px grey
leader with an 11 px white halo, from a dot at the part (anchor) to an elbow 10 px outside the render, then
across to the name in the side margin. balance_module.json records every anchor and label height, so the
leaders can be masked exactly and inpainted, and the margins cropped off. Re-rendering instead would need
Onshape STL exports, and the Onshape API is out of calls (HTTP 402).

Each leader is a thin band (17 px), so every masked pixel is filled by interpolating across the band between the
render on its two sides, along the direction in which those two sides match best: an edge that crosses the band
carries straight on through it (fill_across). Two general-purpose inpaintings came first and both left marks at
print size: cv2.inpaint (Telea) smeared each crossed edge sideways into a pale smudge, and OpenCV's
frequency-selective reconstruction (cv2.xphoto FSR_BEST) left dark blotches where a leader ran over the base's
holes and a pale trace on auger B's cap (Edison rubber duck 7 saw the trace).

    python clean_render.py   ->  assets/tristar_balance_clean.jpg (+ assets/tristar_balance_clean.json), about 10 s
"""
import json
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "three-auger" / "figures" / "tristar_labeled_balance.png"
META = HERE / "assets" / "balance_module_labels.json"   # copied from the #204 branch

MARGIN, W_RENDER, NAME_PX = 820, 2200, 84               # poster_figures.LABEL_MARGIN, render width, NAME_PX


def fill_across(img, mask, cols, n_dir=72, max_len=70, lam=1.0, win=9, skip=2, temp=10.0):
    """Fill the masked pixels whose column is in cols = (start, stop).

    For each of n_dir directions, a ray from the pixel each way to where it leaves the mask (at most max_len px)
    finds the render on both sides, sampled skip px further out, past the halo's anti-aliased fringe. The fill for
    that direction is the two colours interpolated by distance; its cost is how much they differ (sum of |dRGB|)
    plus lam per px of ray, which prefers short crossings in flat areas. Costs are averaged over a win x win window
    so neighbouring pixels agree on a direction, and the directions are blended with weights exp(-(cost - best) /
    temp) instead of taking only the best, which would leave speckle where two directions score alike. A 3 x 3 median
    over the filled pixels takes out what speckle is left."""
    H, W = mask.shape
    m = mask > 0
    sel = m.copy()
    sel[:, :cols[0]] = False
    sel[:, cols[1]:] = False
    ys, xs = np.nonzero(sel)
    f = img.astype(np.float32)
    costs = np.full((n_dir, len(ys)), np.inf, np.float32)
    vals = np.zeros((n_dir, len(ys), 3), np.float32)

    def windowed(v):                         # sum of v over the win x win window round each selected pixel
        g = np.zeros((H, W), np.float32)
        g[ys, xs] = v
        return cv2.boxFilter(g, -1, (win, win), normalize=False, borderType=cv2.BORDER_CONSTANT)[ys, xs]

    for k in range(n_dir):
        dx, dy = np.cos(np.pi * k / n_dir), np.sin(np.pi * k / n_dir)
        sides = []
        for sgn in (1, -1):
            d = np.full(len(ys), -1, np.int32)                # distance to the first pixel outside the mask
            for step in range(1, max_len + 1):
                todo = np.nonzero(d < 0)[0]
                if not len(todo):
                    break
                yy = np.rint(ys[todo] + sgn * step * dy).astype(np.int64)
                xx = np.rint(xs[todo] + sgn * step * dx).astype(np.int64)
                inside = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
                left = ~inside
                left[inside] = ~m[yy[inside], xx[inside]]
                d[todo[left]] = step

            def at(dist):
                return (np.clip(np.rint(ys + sgn * dist * dy), 0, H - 1).astype(np.int64),
                        np.clip(np.rint(xs + sgn * dist * dx), 0, W - 1).astype(np.int64))
            (y1, x1), (y0, x0) = at(d + skip), at(d)
            fringe_masked = m[y1, x1]                         # another leader just beyond: take the edge pixel
            sides.append((d, f[np.where(fringe_masked, y0, y1), np.where(fringe_masked, x0, x1)]))
        (d1, c1), (d2, c2) = sides
        ok = (d1 > 0) & (d2 > 0)
        cost = np.where(ok, np.abs(c1 - c2).sum(1) + lam * (d1 + d2), 0)
        c = windowed(cost) / np.maximum(windowed(ok.astype(np.float32)), 1)
        costs[k] = np.where(ok, c, np.inf)
        t = (d1 / np.maximum(d1 + d2, 1))[:, None]            # 0 at side 1, 1 at side 2
        vals[k] = c1 * (1 - t) + c2 * t
    best = costs.min(0)
    assert np.isfinite(best).all(), "a masked pixel with no crossing: widen max_len"
    w = np.exp(-(costs - best) / temp)
    fill = (w[..., None] * vals).sum(0) / w.sum(0)[:, None]
    out = img.copy()
    out[ys, xs] = np.clip(np.rint(fill), 0, 255).astype(np.uint8)
    out[ys, xs] = cv2.medianBlur(out, 3)[ys, xs]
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
    x0, x1 = MARGIN + 6, MARGIN + W_RENDER - 6
    out = fill_across(img, mask, (x0 - 4, x1 + 4))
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
