"""Scan-like and photo-like copies of a generated set, with the boxes moved by the same geometry.

    python -I degrade.py SET_DIR OUT_DIR --mode scan|photo [--seed 20261201]

scan:  slight rotation (|angle| <= 1 deg), paper tone, grey or faded colour, blur, sensor noise, JPEG 40-75; one page
       in eight thresholded like a fax.
photo: perspective (corners moved up to 3 % of the page), page on a desk-coloured background, uneven light, a soft
       shadow, colour cast, blur, noise, JPEG 55-85.
A box is the axis-aligned box around its four transformed corners (clipped to the image); the transformed corners are
kept as the annotation's polygon ("segmentation"). Skew is kept small (about 1-2 degrees) because an axis-aligned box
around a skewed full-width line grows by width x sin(angle): at 7 % corner shifts the paragraph boxes of a page
overlapped (tried on 12 pages, 12-01), at 3 % a full-width line gains about 20 px. This is the only approximation in
the labels.
"""
import argparse
import json
import random
from pathlib import Path

import cv2
import numpy as np


def corners(b):
    x, y, w, h = b
    return np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], np.float64)


def apply_h(H, pts):
    p = np.hstack([pts, np.ones((len(pts), 1))]) @ H.T
    return p[:, :2] / p[:, 2:3]


def scan(img, rng):
    h, w = img.shape[:2]
    ang = rng.uniform(-1.0, 1.0)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    H = np.vstack([M, [0, 0, 1]])
    out = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    f = out.astype(np.float32)
    if rng.random() < 0.6:
        g = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY).astype(np.float32)
        f = np.repeat(g[:, :, None], 3, axis=2)
    else:
        f = f * rng.uniform(0.75, 0.95) + 255 * (1 - rng.uniform(0.75, 0.95)) * 0.5
    tone = np.array([rng.uniform(0.9, 1.0), rng.uniform(0.92, 1.0), rng.uniform(0.94, 1.0)], np.float32)
    f = f * tone
    f = cv2.GaussianBlur(f, (0, 0), rng.uniform(0.4, 1.0))
    f += np.random.default_rng(rng.randint(0, 2 ** 31)).normal(0, rng.uniform(3, 9), f.shape).astype(np.float32)
    f = np.clip(f, 0, 255).astype(np.uint8)
    if rng.random() < 0.125:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        _, b = cv2.threshold(g, rng.randint(150, 190), 255, cv2.THRESH_BINARY)
        f = cv2.cvtColor(b, cv2.COLOR_GRAY2BGR)
    q = rng.randint(40, 75)
    ok, enc = cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, q])
    return cv2.imdecode(enc, cv2.IMREAD_COLOR), H, {"angle": round(ang, 2), "jpeg": q}


def photo(img, rng):
    h, w = img.shape[:2]
    pad = int(0.08 * max(w, h))
    W, Hh = w + 2 * pad, h + 2 * pad
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    d = 0.03
    dst = np.float32([[pad + rng.uniform(-d, d) * w, pad + rng.uniform(-d, d) * h],
                      [pad + w + rng.uniform(-d, d) * w, pad + rng.uniform(-d, d) * h],
                      [pad + w + rng.uniform(-d, d) * w, pad + h + rng.uniform(-d, d) * h],
                      [pad + rng.uniform(-d, d) * w, pad + h + rng.uniform(-d, d) * h]])
    H = cv2.getPerspectiveTransform(src, dst)
    desk = tuple(int(c) for c in rng.choice([(60, 80, 110), (40, 40, 40), (150, 160, 170), (90, 110, 130), (200, 200, 195)]))
    out = cv2.warpPerspective(img, H, (W, Hh), flags=cv2.INTER_LINEAR, borderValue=desk)
    f = out.astype(np.float32)
    yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32)
    cx, cy = rng.uniform(0, W), rng.uniform(0, Hh)
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(W, Hh)
    light = 1.05 - rng.uniform(0.2, 0.45) * r
    if rng.random() < 0.5:  # soft shadow band
        a, b, c = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.3)
        s = (a * (xx / W - 0.5) + b * (yy / Hh - 0.5) + c)
        light *= 1 - rng.uniform(0.15, 0.35) * (1 / (1 + np.exp(-s * 25)))
    f *= light[:, :, None]
    cast = np.array([rng.uniform(0.85, 1.0), rng.uniform(0.9, 1.0), rng.uniform(0.9, 1.05)], np.float32)
    f *= cast
    f = cv2.GaussianBlur(f, (0, 0), rng.uniform(0.5, 1.4))
    f += np.random.default_rng(rng.randint(0, 2 ** 31)).normal(0, rng.uniform(2, 7), f.shape).astype(np.float32)
    f = np.clip(f, 0, 255).astype(np.uint8)
    q = rng.randint(55, 85)
    ok, enc = cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, q])
    return cv2.imdecode(enc, cv2.IMREAD_COLOR), H, {"jpeg": q, "pad": pad}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--mode", choices=("scan", "photo"), required=True)
    ap.add_argument("--seed", type=int, default=20261201)
    a = ap.parse_args()
    d, out = Path(a.set_dir), Path(a.out_dir)
    (out / "pages").mkdir(parents=True, exist_ok=True)
    gt = json.load(open(d / "coco_gt.json", encoding="utf-8"))
    by = {}
    for an in gt["annotations"]:
        by.setdefault(an["image_id"], []).append(an)
    images, anns = [], []
    for im in gt["images"]:
        rng = random.Random(f"{a.seed}-{a.mode}-{im['file_name']}")
        img = cv2.imread(str(d / "pages" / im["file_name"]), cv2.IMREAD_COLOR)
        res, H, info = (scan if a.mode == "scan" else photo)(img, rng)
        name = im["file_name"].rsplit(".", 1)[0] + ".jpg"
        cv2.imwrite(str(out / "pages" / name), res, [cv2.IMWRITE_JPEG_QUALITY, 95])
        hh, ww = res.shape[:2]
        images.append(dict(im, file_name=name, width=ww, height=hh, degrade=dict(info, mode=a.mode)))
        for an in by.get(im["id"], []):
            p = apply_h(H, corners(an["bbox"]))
            x0, y0 = max(0.0, p[:, 0].min()), max(0.0, p[:, 1].min())
            x1, y1 = min(ww, p[:, 0].max()), min(hh, p[:, 1].max())
            if x1 - x0 < 2 or y1 - y0 < 2:
                continue
            anns.append(dict(an, id=len(anns) + 1, bbox=[round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)],
                             area=round((x1 - x0) * (y1 - y0), 1), segmentation=[[round(float(v), 1) for v in p.reshape(-1)]]))
    json.dump({"images": images, "annotations": anns, "categories": gt["categories"]},
              open(out / "coco_gt.json", "w", encoding="utf-8"))
    print(a.mode, len(images), "pages", len(anns), "boxes")


if __name__ == "__main__":
    main()
