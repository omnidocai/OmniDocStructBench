"""Cut a fixed random sample of OmniDocBench ground-truth blocks into crops.

Every model (PaddleOCR-VL-1.8, OXR-1.0, qwen3.7-flash) reads the same crops, the way a layout-then-OCR pipeline sends
layout crops to its recognition model. OmniDocBench is used for numbers only: the crops and ground truth stay on the
build box and in the local exchange folder, never in git or in a report.

usage: python build_crops.py OmniDocBench.json images_dir out_dir [n_text n_table n_formula]
"""
import json
import os
import random
import sys

from PIL import Image

TEXT_CATS = {"text_block", "title", "figure_caption", "table_caption", "table_footnote", "figure_footnote",
             "page_footnote", "reference", "equation_caption"}
PAD = 3


def as_bool(v):
    return v is True or (isinstance(v, str) and v.strip().lower() == "true")


def as_poly(v):
    if isinstance(v, str):
        v = json.loads(v)
    return [float(x) for x in v]


def main():
    gt_path, img_dir, out_dir = sys.argv[1:4]
    n_text, n_table, n_formula = (int(x) for x in (sys.argv[4:7] or (900, 200, 200)))
    pages = json.load(open(gt_path, encoding="utf-8"))
    pools = {"text": [], "table": [], "formula": []}
    for p in pages:
        info = p["page_info"]
        attr = info.get("page_attribute", {})
        for b in p["layout_dets"]:
            if as_bool(b.get("ignore")):
                continue
            cat = b["category_type"]
            if cat in TEXT_CATS and (b.get("text") or "").strip():
                kind, gt = "text", b["text"]
            elif cat == "table" and (b.get("html") or "").strip():
                kind, gt = "table", b["html"]
            elif cat == "equation_isolated" and (b.get("latex") or "").strip():
                kind, gt = "formula", b["latex"]
            else:
                continue
            pools[kind].append((info["image_path"], cat, attr.get("data_source"), attr.get("language"),
                                as_poly(b["poly"]), gt))
    rng = random.Random(20261203)
    picked = []
    for kind, n in (("text", n_text), ("table", n_table), ("formula", n_formula)):
        pool = pools[kind]
        print(kind, "eligible", len(pool))
        picked += [(kind,) + x for x in rng.sample(pool, min(n, len(pool)))]
    os.makedirs(os.path.join(out_dir, "crops"), exist_ok=True)
    man = open(os.path.join(out_dir, "manifest.jsonl"), "w", encoding="utf-8")
    gtf = open(os.path.join(out_dir, "gt.jsonl"), "w", encoding="utf-8")
    cache = {}
    kept = 0
    for i, (kind, img, cat, src, lang, poly, gt) in enumerate(picked):
        if img not in cache:
            cache.clear()
            cache[img] = Image.open(os.path.join(img_dir, img)).convert("RGB")
        im = cache[img]
        xs, ys = poly[0::2], poly[1::2]
        x1, y1 = max(0, int(min(xs)) - PAD), max(0, int(min(ys)) - PAD)
        x2, y2 = min(im.width, int(max(xs) + 0.999) + PAD), min(im.height, int(max(ys) + 0.999) + PAD)
        if x2 - x1 < 8 or y2 - y1 < 8:
            continue
        cid = "%s_%04d" % (kind, i)
        fn = cid + ".png"
        im.crop((x1, y1, x2, y2)).save(os.path.join(out_dir, "crops", fn))
        task = "table" if kind == "table" else "text"
        man.write(json.dumps({"id": cid, "file": fn, "task": task, "kind": kind, "cat": cat, "src": src,
                              "lang": lang, "w": x2 - x1, "h": y2 - y1}, ensure_ascii=False) + "\n")
        gtf.write(json.dumps({"id": cid, "gt": gt}, ensure_ascii=False) + "\n")
        kept += 1
    print("crops", kept)


if __name__ == "__main__":
    main()
