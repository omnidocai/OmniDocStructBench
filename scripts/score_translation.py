"""OmniDocStructBench translation track, protocol v1 (PROTOCOL_translation.md): roles instead of classes, each model's
operating output, the layout failures that hurt translation, translation-ready pages, text lost, reading order.

    score_venv/bin/python -I score_translation.py dln|odb|coco TAG PRED_JSON OUT_JSON [EXCLUDE_PREFIX]

coco: any set labelled with DocLayNet's 11 classes in COCO form (the generated sets, wikigen/), read from the paths
in TR_GT (coco_gt.json) and TR_PAGES (page directory); scored exactly like DocLayNet.

OUT_JSON holds the totals and, for the audit, every page that fails the ready-page test with its flags (indexes into
the page's ground truth and operating predictions). OmniDocBench pages and annotations stay on the build box.
"""
import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROLES = json.load(open(os.path.join(HERE, "mappings", "roles.json")))
DLN_GT = "/data/erase-v100/board/data/doclaynet_test/coco_gt.json"
ODB_GT = "/data/erase-v100/data/eval_layout/omnidocbench/OmniDocBench.json"
LOCATED, CLIPPED, SPLIT_IN, HOLD_IN, DUP_IN, IGNORE_IN = 0.5, 0.85, 0.2, 0.5, 0.7, 0.5
READY_MIN_AREA = 0.0005  # TEXT blocks under 0.05 % of the page are left out of the ready-page test only
# v2 (decided after the v1 results, run for every model): TR_DEDUPE=1 drops a text box (TEXT or PERI) when 70 % or more
# of its area lies inside another, larger text box. One rule for all, in place of each project's own overlap handling
# (MinerU's runs inside its module, the others' pipelines were not run).
DEDUPE = os.environ.get("TR_DEDUPE", "0") == "1"
# v3 (the audit's two fixes, 2026-11-30 ~22:40; run with TR_DEDUPE=1 for every model):
#  - a TEXT block's coverage is measured on its ink (dark-or-light minority pixels by Otsu inside the block), not its
#    area: tight per-line boxes cover all the text of a block whose annotated box holds line gaps and margins, which
#    area coverage scored 0.40-0.48 (audit: 27 of 256 "missed" flags; V4 6 of 9);
#  - a cross-column merge needs two side-by-side blocks that are each at least 2.5 % of the page tall and 15 % of
#    its width (two-line paragraphs of a column): the audit found 73 of 96 flags harmless (a label and its value on
#    one line, run-in headings, vertical text lines, rotated pages, form fields).
V3 = os.environ.get("TR_V3", "0") == "1"
PAGE_DIR = {"dln": "/data/erase-v100/board/data/doclaynet_test/pages",
            "odb": "/data/erase-v100/data/eval_layout/omnidocbench/images",
            "coco": os.environ.get("TR_PAGES", "")}


def ink_mask(crop):
    """Text pixels of a block: Otsu split of its grey levels, the minority side (dark text or light text)."""
    if crop.size < 16 or crop.std() < 6:
        return None
    hist = np.bincount(crop.ravel(), minlength=256).astype(np.float64)
    p = hist / hist.sum()
    omega, mu = np.cumsum(p), np.cumsum(p * np.arange(256))
    between = (mu[-1] * omega - mu) ** 2 / np.maximum(omega * (1 - omega), 1e-12)
    t = int(np.argmax(between))
    dark = crop <= t
    return dark if dark.mean() <= 0.5 else ~dark


def ink_cov(g, boxes, gray):
    """Share of g's ink inside the union of boxes; area coverage when the block shows no ink split."""
    ink = ink_mask(gray[g[1]:g[3], g[0]:g[2]])
    if ink is None or ink.sum() < 12:
        return cov(g, boxes)
    m = np.zeros(ink.shape, bool)
    for b in boxes:
        if inter(g, b):
            m[max(b[1], g[1]) - g[1]:min(b[3], g[3]) - g[1], max(b[0], g[0]) - g[0]:min(b[2], g[2]) - g[0]] = True
    return float((ink & m).sum()) / float(ink.sum())


def column_block(b, w, h):
    return (b[3] - b[1]) >= 0.025 * h and (b[2] - b[0]) >= 0.15 * w


def dedupe(preds):
    t = sorted((k for k, p in enumerate(preds) if p[0] in ("TEXT", "PERI")), key=lambda k: -area(preds[k][1]))
    drop = set()
    for a, i in enumerate(t):
        if i in drop:
            continue
        for j in t[a + 1:]:
            if j not in drop and inter(preds[i][1], preds[j][1]) >= DUP_IN * area(preds[j][1]):
                drop.add(j)
    return [p for k, p in enumerate(preds) if k not in drop]


def model_roles(tag):
    for group in ROLES.values():
        if isinstance(group, dict) and tag in group.get("_models", []):
            return {k: v for k, v in group.items() if not k.startswith("_")}
    raise SystemExit(f"no roles for {tag}")


def ibox(x0, y0, x1, y1, w, h):
    x0, y0 = max(0, int(math.floor(x0))), max(0, int(math.floor(y0)))
    x1, y1 = min(w, int(math.ceil(x1))), min(h, int(math.ceil(y1)))
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def area(b):
    return (b[2] - b[0]) * (b[3] - b[1])


def inter(a, b):
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0


def cov(g, boxes):
    """Share of g's area covered by the union of boxes (exact, integer pixels)."""
    hits = [b for b in boxes if inter(g, b)]
    if not hits:
        return 0.0
    if len(hits) == 1:
        return inter(g, hits[0]) / area(g)
    m = np.zeros((g[3] - g[1], g[2] - g[0]), bool)
    for b in hits:
        m[max(b[1], g[1]) - g[1]:min(b[3], g[3]) - g[1], max(b[0], g[0]) - g[0]:min(b[2], g[2]) - g[0]] = True
    return float(m.sum()) / area(g)


def side_by_side(a, b):
    v = min(a[3], b[3]) - max(a[1], b[1])
    return v >= 0.5 * min(a[3] - a[1], b[3] - b[1]) and min(a[2], b[2]) - max(a[0], b[0]) <= 0


def load_gt(dataset):
    """[(page id, width, height, image_path, [(role, box, weight, order)], [ignore boxes])]"""
    roles = ROLES["gt_omnidocbench" if dataset == "odb" else "gt_doclaynet"]
    pages = []
    if dataset in ("dln", "coco"):
        gt = json.load(open(DLN_GT if dataset == "dln" else os.environ["TR_GT"], encoding="utf-8"))
        cats = {c["id"]: c["name"] for c in gt["categories"]}
        by = {}
        for a in gt["annotations"]:
            by.setdefault(a["image_id"], []).append(a)
        for im in gt["images"]:
            w, h = im["width"], im["height"]
            items = []
            for a in by.get(im["id"], []):
                x, y, bw, bh = a["bbox"]
                b = ibox(x, y, x + bw, y + bh, w, h)
                if b:
                    items.append((roles[cats[a["category_id"]]], b, area(b), None))
            pages.append((im["id"], w, h, im["file_name"], items, []))
    else:
        for k, s in enumerate(json.load(open(ODB_GT))):
            w, h = s["page_info"]["width"], s["page_info"]["height"]
            items, ignore = [], []
            for d in s["layout_dets"]:
                p = d["poly"]
                b = ibox(min(p[0::2]), min(p[1::2]), max(p[0::2]), max(p[1::2]), w, h)
                role = roles.get(d["category_type"], "IGNORE")
                if not b or role == "GROUP":  # a second box over annotated boxes: not scored, removes nothing
                    continue
                if role == "IGNORE":
                    ignore.append(b)
                    continue
                chars = sum(1 for c in (d.get("text") or "") if not c.isspace())
                order = d.get("order")
                items.append((role, b, chars, int(order) if order is not None and str(order).strip() != "" else None))
            # ground-truth boxes inside a masked / discarded region are left out, like predictions there
            items = [g for g in items if not ignore or cov(g[1], ignore) < IGNORE_IN]
            pages.append((k, w, h, s["page_info"]["image_path"], items, ignore))
    return pages


def score_page(w, h, gt, ignore, preds, with_order, gray=None):
    tcov = (lambda b, boxes: ink_cov(b, boxes, gray)) if gray is not None else cov
    text = [(i, g) for i, g in enumerate(gt) if g[0] == "TEXT"]
    keep = [(i, g) for i, g in enumerate(gt) if g[0] == "KEEP"]
    if ignore:
        preds = [p for p in preds if cov(p[1], ignore) < IGNORE_IN]
    T = [(j, p) for j, p in enumerate(preds) if p[0] in ("TEXT", "PERI")]
    TT = [p[1] for p in preds if p[0] == "TEXT"]
    Tb, Kb = [p[1] for _, p in T], [p[1] for p in preds if p[0] == "KEEP"]
    f = {k: [] for k in ("missed", "text_as_keep", "clipped", "split", "body_as_peripheral", "keep_as_text",
                         "keep_missed", "cross_column_merge", "vertical_merge", "duplicate")}
    lost_w = 0.0
    ready_text = set()
    for i, g in text:
        b = g[1]
        ct, ck = tcov(b, Tb), tcov(b, Kb)
        if area(b) >= READY_MIN_AREA * w * h:
            ready_text.add(i)
        if ct < LOCATED:
            f["text_as_keep" if ck >= LOCATED else "missed"].append(i)
            lost_w += g[2]
            continue
        if ct < CLIPPED:
            f["clipped"].append(i)
        if sum(1 for p in Tb if inter(b, p) >= SPLIT_IN * area(b)) >= 2:
            f["split"].append(i)
        if tcov(b, TT) < LOCATED:
            f["body_as_peripheral"].append(i)
    for i, g in keep:
        b = g[1]
        ct, ck = cov(b, Tb), cov(b, Kb)
        if ct >= LOCATED and ck < LOCATED:
            f["keep_as_text"].append(i)
        if cov(b, Tb + Kb) < LOCATED:
            f["keep_missed"].append(i)
    for j, p in T:
        held = [g[1] for _, g in text if inter(g[1], p[1]) >= HOLD_IN * area(g[1])]
        if len(held) >= 2:
            if any(side_by_side(a, c) and (not V3 or (column_block(a, w, h) and column_block(c, w, h)))
                   for a, c in itertools.combinations(held, 2)):
                f["cross_column_merge"].append(j)
            else:
                f["vertical_merge"].append(j)
    for (j, p), (k, q) in itertools.combinations(T, 2):
        if inter(p[1], q[1]) >= DUP_IN * min(area(p[1]), area(q[1])):
            f["duplicate"].append([j, k])
    ready = not (any(i in ready_text for i in f["missed"] + f["text_as_keep"]) or f["keep_as_text"]
                 or f["cross_column_merge"] or f["duplicate"])
    f["_preds"] = preds  # the boxes the prediction indexes refer to (after the mask filter), for the audit pages
    order = None
    if with_order:
        matched = []
        for i, g in text:
            if g[3] is None:
                continue
            best, bj = 0.0, None
            for j, p in T:
                s = inter(g[1], p[1]) / area(g[1])
                if s > best:
                    best, bj = s, j
            if bj is not None and best >= LOCATED and preds[bj][2] >= 0:
                matched.append((g[3], preds[bj][2], bj))
        pairs = bad = 0
        for (go1, po1, j1), (go2, po2, j2) in itertools.combinations(matched, 2):
            if j1 == j2 or go1 == go2:
                continue
            pairs += 1
            bad += (go1 < go2) != (po1 < po2)
        order = (pairs, bad) if pairs else None
    return f, ready, lost_w, order


def main():
    dataset, tag, pred_path, out_path = sys.argv[1:5]
    exclude = sys.argv[5] if len(sys.argv) > 5 else ""
    gt_pages = load_gt(dataset)
    if tag == "gt_self":  # self-test: the ground truth as the prediction (PRED_JSON ignored)
        roles = {r: r for r in ("TEXT", "PERI", "KEEP", "NUM")}
        thr = None
        pred = {pid: [[g[0], 1.0, *g[1], g[3] if g[3] is not None else -1] for g in gt]
                for pid, _, _, _, gt, _ in gt_pages}
    else:
        roles = model_roles(tag)
        thr = ROLES["thresholds"][tag]
        pred = {int(p["id"]): p["dets"] for p in json.load(open(pred_path))["pages"]}
    with_order = dataset == "odb" and any(d[6] >= 0 for dets in list(pred.values())[:200] for d in dets)
    tot = {k: 0 for k in ("pages", "ready", "text_blocks", "keep_regions", "text_weight", "lost_weight", "missed",
                          "text_as_keep", "clipped", "split", "body_as_peripheral", "keep_as_text", "keep_missed",
                          "cross_column_merge", "vertical_merge", "duplicate", "unknown_labels")}
    order_pages = order_perfect = 0
    order_share = []
    failing = []
    for pid, w, h, path, gt, ignore in gt_pages:
        if exclude and os.path.basename(path).startswith(exclude):
            continue
        preds = []
        for d in pred.get(pid, []):
            if thr is not None and d[1] < thr:
                continue
            role = roles.get(d[0])
            if role is None:
                tot["unknown_labels"] += 1
                continue
            if role not in ("TEXT", "PERI", "KEEP"):
                continue
            b = ibox(d[2], d[3], d[4], d[5], w, h)
            if b:
                preds.append((role, b, int(d[6])))
        if DEDUPE:
            preds = dedupe(preds)
        gray = None
        if V3:
            from PIL import Image
            gray = np.asarray(Image.open(os.path.join(PAGE_DIR[dataset], os.path.basename(path))).convert("L"))
            if gray.shape != (h, w):  # the annotation's page size rules; the scan is brought to it
                gray = np.asarray(Image.fromarray(gray).resize((w, h)))
        f, ready, lost_w, order = score_page(w, h, gt, ignore, preds, with_order, gray)
        preds = f.pop("_preds")  # 11-30 fix: the audit list must be the filtered one the indexes point into
        tot["pages"] += 1
        tot["ready"] += ready
        tot["text_blocks"] += sum(1 for g in gt if g[0] == "TEXT")
        tot["keep_regions"] += sum(1 for g in gt if g[0] == "KEEP")
        tot["text_weight"] += sum(g[2] for g in gt if g[0] == "TEXT")
        tot["lost_weight"] += lost_w
        for k, v in f.items():
            tot[k] += len(v)
        if order:
            order_pages += 1
            order_perfect += order[1] == 0
            order_share.append(order[1] / order[0])
        if not ready:
            failing.append({"page": pid, "image": path, "flags": {k: v for k, v in f.items() if v},
                            "preds": [[p[0], *p[1]] for p in preds]})
    tb, kr, pg = max(1, tot["text_blocks"]), max(1, tot["keep_regions"]), max(1, tot["pages"])
    board = {
        "translation_ready_pct": round(100 * tot["ready"] / pg, 2),
        "text_lost_pct": round(100 * tot["lost_weight"] / max(1, tot["text_weight"]), 2),
        "text_lost_unit": "non-space characters" if dataset == "odb" else "area",
        "missed_pct": round(100 * tot["missed"] / tb, 2), "text_as_keep_pct": round(100 * tot["text_as_keep"] / tb, 2),
        "keep_as_text_pct": round(100 * tot["keep_as_text"] / kr, 2),
        "cross_column_merge_per_100_pages": round(100 * tot["cross_column_merge"] / pg, 2),
        "duplicate_per_100_pages": round(100 * tot["duplicate"] / pg, 2),
        "clipped_pct": round(100 * tot["clipped"] / tb, 2), "split_pct": round(100 * tot["split"] / tb, 2),
        "vertical_merge_per_100_pages": round(100 * tot["vertical_merge"] / pg, 2),
        "body_as_peripheral_pct": round(100 * tot["body_as_peripheral"] / tb, 2),
        "keep_missed_pct": round(100 * tot["keep_missed"] / kr, 2),
        "reading_order": ({"pages": order_pages, "mean_disagreeing_pair_share": round(float(np.mean(order_share)), 4),
                           "pages_in_order_pct": round(100 * order_perfect / order_pages, 2)}
                          if order_pages else "n/a"),
    }
    json.dump({"protocol": ("translation v3 (audit fixes + common de-duplication)" if V3 and DEDUPE else
                            "translation v3 (audit fixes)" if V3 else
                            "translation v2 (common de-duplication)" if DEDUPE else "translation v1"),
               "dataset": dataset, "model": tag, "threshold": thr,
               "exclude_prefix": exclude or None, "totals": tot, "board": board, "failing_pages": failing},
              open(out_path, "w"))
    print(json.dumps({"model": tag, "dataset": dataset + ("_nodsb" if exclude else ""), **board}))


if __name__ == "__main__":
    main()
