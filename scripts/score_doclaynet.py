"""Score one model's DocLayNet test predictions under protocol v1 (PROTOCOL.md).

    score_venv/bin/python -I score_doclaynet.py GT_COCO_JSON PRED_JSON MAPPING_JSON OUT_JSON

PRED_JSON (written by the model's adapter):
    {"model": ..., "threshold": <the project's recommended confidence threshold, for F1>, "record": {...},
     "pages": [{"id": <image id in coco_gt.json>, "dets": [[label, score, x0, y0, x1, y1, order], ...]}, ...]}
    every detection the model returns at its lowest usable score; order is -1 when the model gives none
MAPPING_JSON: {"<model label>": "<DocLayNet class>" | null}; null = no DocLayNet counterpart, dropped before scoring
    (special value "PAGE_NUMBER": Page-header in the top half of the page, Page-footer in the bottom half)

Reported: pycocotools COCOeval bbox (maxDets 100, area all) AP@[.5:.95] and AP50 over the 11 classes and per class (a
class the model never predicts scores 0); P / R / F1 at IoU 0.5 for detections >= threshold, classes pooled,
class-aware greedy one-to-one matching; and the project's own 101-point AP (layout_accuracy.py's method) as a
cross-check, not used for ranking.
"""
import contextlib
import io
import json
import sys

import numpy as np
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

gt_path, pred_path, map_path, out_path = sys.argv[1:5]
with contextlib.redirect_stdout(io.StringIO()):
    gt = COCO(gt_path)
pred = json.load(open(pred_path))
mapping = json.load(open(map_path))
cats = {c["name"]: c["id"] for c in gt.loadCats(gt.getCatIds())}
names = {v: k for k, v in cats.items()}
heights = {im["id"]: im["height"] for im in gt.dataset["images"]}

unknown = set()
results = []
per_page = {}
for p in pred["pages"]:
    i = int(p["id"])
    kept = []
    for label, score, x0, y0, x1, y1, *_ in p["dets"]:
        if label not in mapping:
            unknown.add(label)
            continue
        m = mapping[label]
        if m == "PAGE_NUMBER":
            m = "Page-header" if (y0 + y1) / 2 < heights[i] / 2 else "Page-footer"
        if not m:
            continue
        kept.append((cats[m], float(score), [float(x0), float(y0), float(x1), float(y1)]))
    per_page[i] = kept
    for c, s, (x0, y0, x1, y1) in kept:
        results.append({"image_id": i, "category_id": c, "bbox": [x0, y0, x1 - x0, y1 - y0], "score": s})
if unknown:
    raise SystemExit(f"labels missing from the mapping: {sorted(unknown)}")
missing_pages = sorted(set(heights) - set(per_page))

with contextlib.redirect_stdout(io.StringIO()):
    dt = gt.loadRes(results) if results else COCO()
    ev = COCOeval(gt, dt, "bbox")
    ev.params.imgIds = sorted(heights)
    ev.evaluate()
    ev.accumulate()
    ev.summarize()
prec = ev.eval["precision"]  # T, R, K, A, M
per_class = {}
for k, cid in enumerate(ev.params.catIds):
    p_all = prec[:, :, k, 0, -1]
    p50 = prec[0, :, k, 0, -1]
    per_class[names[cid]] = {"AP": round(100 * float(np.mean(p_all[p_all > -1])) if (p_all > -1).any() else 0.0, 2),
                             "AP50": round(100 * float(np.mean(p50[p50 > -1])) if (p50 > -1).any() else 0.0, 2),
                             "n_gt": len(gt.getAnnIds(catIds=[cid]))}


def iou(a, b):
    a, b = np.asarray(a, np.float64).reshape(-1, 4), np.asarray(b, np.float64).reshape(-1, 4)
    if not len(a) or not len(b):
        return np.zeros((len(a), len(b)))
    x0 = np.maximum(a[:, None, 0], b[None, :, 0]); y0 = np.maximum(a[:, None, 1], b[None, :, 1])
    x1 = np.minimum(a[:, None, 2], b[None, :, 2]); y1 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x1 - x0, 0, None) * np.clip(y1 - y0, 0, None)
    area = lambda r: (r[:, 2] - r[:, 0]) * (r[:, 3] - r[:, 1])
    return inter / np.maximum(area(a)[:, None] + area(b)[None, :] - inter, 1e-9)


gt_boxes = {}
for a in gt.dataset["annotations"]:
    x, y, w, h = a["bbox"]
    gt_boxes.setdefault(a["image_id"], []).append((a["category_id"], [x, y, x + w, y + h]))

# F1 at IoU 0.5 for detections at or above the project's threshold
thr = float(pred.get("threshold", 0.5))
tp = npred = ngt = 0
for i in heights:
    g = gt_boxes.get(i, [])
    d = [(c, b) for c, s, b in per_page.get(i, []) if s >= thr]
    ngt += len(g)
    npred += len(d)
    for c in cats.values():
        gb = [b for k, b in g if k == c]
        db = [b for k, b in d if k == c]
        m = iou(db, gb)
        used_d, used_g = set(), set()
        for a_, b_ in sorted(zip(*np.nonzero(m >= 0.5)), key=lambda t: -m[t]):
            if a_ not in used_d and b_ not in used_g:
                used_d.add(a_); used_g.add(b_); tp += 1
P, R = tp / max(1, npred), tp / max(1, ngt)

# the project's own 101-point AP at IoU .50:.95 (layout_accuracy.ap_per_class), cross-check only
own = {}
for c, cid in cats.items():
    dets = sorted(((i, s, b) for i, v in per_page.items() for k, s, b in v if k == cid), key=lambda t: -t[1])
    g = {i: np.array([b for k, b in gt_boxes.get(i, []) if k == cid]).reshape(-1, 4) for i in heights}
    npos = sum(len(v) for v in g.values())
    if not npos:
        continue
    aps = []
    for t in np.arange(0.5, 0.96, 0.05):
        used = {i: np.zeros(len(v), bool) for i, v in g.items()}
        hit = np.zeros(len(dets))
        for n, (i, s, b) in enumerate(dets):
            if len(g[i]):
                o = iou([b], g[i])[0]
                o[used[i]] = -1
                j = int(np.argmax(o))
                if o[j] >= t:
                    used[i][j] = True
                    hit[n] = 1
        ctp, cfp = np.cumsum(hit), np.cumsum(1 - hit)
        rec, pr = ctp / npos, ctp / np.maximum(ctp + cfp, 1e-9)
        pr = np.maximum.accumulate(pr[::-1])[::-1] if len(pr) else pr
        aps.append(np.mean([pr[k] if (k := np.searchsorted(rec, r, side="left")) < len(rec) else 0.0
                            for r in np.linspace(0, 1, 101)]))
    own[c] = round(100 * float(np.mean(aps)), 2)

out = {"model": pred.get("model"), "dataset": "DocLayNet v1.2 test", "pages": len(heights),
       "pages_without_predictions": len(missing_pages), "predictions_scored": len(results),
       "mAP": round(100 * ev.stats[0], 2), "AP50": round(100 * ev.stats[1], 2), "AP75": round(100 * ev.stats[2], 2),
       "per_class": per_class, "f1_threshold": thr,
       "P": round(100 * P, 2), "R": round(100 * R, 2), "F1": round(200 * P * R / max(1e-9, P + R), 2),
       "own_AP_mean": round(float(np.mean(list(own.values()))), 2) if own else None, "own_AP_per_class": own,
       "classes_never_predicted": sorted(c for c, v in per_class.items() if v["AP"] == 0.0 and v["n_gt"]),
       "mapping": mapping, "record": pred.get("record", {})}
json.dump(out, open(out_path, "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("model", "mAP", "AP50", "P", "R", "F1", "own_AP_mean", "pages_without_predictions")}))
