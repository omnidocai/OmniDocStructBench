"""Attach the re-laid-out text to WikiStruct v0 boxes and cut the OCR test crops (clean, scan, photo).

A re-laid-out box takes a published box's id when the page name and class agree and IoU >= 0.9 (one to one). Scan and
photo copies keep the clean set's annotation ids, so one sample of boxes is cut from all three sets: the same text,
three image conditions. Boxes holding inline MathML are left out (their glyphs are not a plain string).

usage: python match_text.py wiki_text_boxes.jsonl sets_dir out_dir [--per-lang 50]
"""
import argparse
import collections
import json
import os
import random
import re
import unicodedata

from PIL import Image

KEEP = {"Text", "List-item", "Section-header", "Title", "Caption", "Footnote"}
PAD = 4


def iou(a, b):
    ax1, ay1, ax2, ay2 = a[0], a[1], a[0] + a[2], a[1] + a[3]
    bx1, by1, bx2, by2 = b[0], b[1], b[0] + b[2], b[1] + b[3]
    iw, ih = max(0, min(ax2, bx2) - max(ax1, bx1)), max(0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    return inter / (a[2] * a[3] + b[2] * b[3] - inter + 1e-9)


def load_coco(path):
    g = json.load(open(path, encoding="utf-8"))
    cats = {int(c["id"]): c["name"] for c in g["categories"]}
    imgs = {int(i["id"]): i for i in g["images"]}
    by_stem = {}
    for a in g["annotations"]:
        im = imgs[int(a["image_id"])]
        bbox = json.loads(a["bbox"]) if isinstance(a["bbox"], str) else a["bbox"]
        stem = os.path.splitext(im["file_name"])[0]
        by_stem.setdefault(stem, []).append({"id": int(a["id"]), "cls": cats[int(a["category_id"])],
                                             "bbox": [float(x) for x in bbox], "file": im["file_name"],
                                             "lang": im.get("lang")})
    return by_stem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text_boxes")
    ap.add_argument("sets_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--per-lang", type=int, default=50)
    ap.add_argument("--mixed", action="store_true", help="only text boxes holding inline formulas ($LaTeX$ in the text)")
    ap.add_argument("--formula", action="store_true", help="display formula boxes; ground truth is their LaTeX source")
    a = ap.parse_args()
    keep = {"Formula"} if a.formula else KEEP
    sets = {c: load_coco(os.path.join(a.sets_dir, s, "coco_gt.json"))
            for c, s in (("clean", "wiki_v0"), ("scan", "wiki_v0_scan"), ("photo", "wiki_v0_photo"))}
    matched = {}  # ann id -> (lang, cls, text)
    n_boxes = n_match = 0
    for l in open(a.text_boxes, encoding="utf-8"):
        p = json.loads(l)
        stem = os.path.splitext(p["file_name"])[0]
        gts = sets["clean"].get(stem, [])
        used = set()
        for b in p["boxes"]:
            if b["cls"] not in keep:
                continue
            n_boxes += 1
            best, bi = 0.0, None
            for g in gts:
                if g["cls"] == b["cls"] and g["id"] not in used:
                    v = iou(b["bbox"], g["bbox"])
                    if v > best:
                        best, bi = v, g
            if bi is not None and best >= 0.9:
                used.add(bi["id"])
                n_match += 1
                text = unicodedata.normalize("NFC", re.sub(r"\s+", " ", b["text"] or "").strip())
                if a.formula:
                    m = re.fullmatch(r"\$\$(.+)\$\$", text.strip(), flags=re.S)
                    text = m.group(1).strip() if m else ""
                    ok = bool(text)
                elif a.mixed:
                    ok = text and b.get("hasMath") and not re.search(r"\$\s*\$", text)
                else:
                    ok = text and not b.get("hasMath")
                if ok:
                    matched[bi["id"]] = (p["lang"], b["cls"], text)
    print("text boxes", n_boxes, "matched", n_match, "usable", len(matched))
    by_lang = collections.defaultdict(list)
    for aid, (lang, cls, text) in sorted(matched.items()):
        by_lang[lang].append(aid)
    rng = random.Random(20261203)
    pick = []
    for lang in sorted(by_lang):
        ids = by_lang[lang]
        pick += rng.sample(ids, min(a.per_lang, len(ids)))
        print(lang, len(ids), "->", min(a.per_lang, len(ids)))
    index = {c: {g["id"]: g for gs in sets[c].values() for g in gs} for c in sets}
    os.makedirs(os.path.join(a.out_dir, "crops"), exist_ok=True)
    man = open(os.path.join(a.out_dir, "manifest.jsonl"), "w", encoding="utf-8")
    gtf = open(os.path.join(a.out_dir, "gt.jsonl"), "w", encoding="utf-8")
    n = 0
    for cond, sdir in (("clean", "wiki_v0"), ("scan", "wiki_v0_scan"), ("photo", "wiki_v0_photo")):
        cache = {}
        for aid in pick:
            g = index[cond][aid]
            lang, cls, text = matched[aid]
            path = os.path.join(a.sets_dir, sdir, "pages", g["file"])
            if path not in cache:
                cache.clear()
                cache[path] = Image.open(path).convert("RGB")
            im = cache[path]
            x, y, w, h = g["bbox"]
            box = (max(0, int(x) - PAD), max(0, int(y) - PAD), min(im.width, int(x + w + 0.999) + PAD),
                   min(im.height, int(y + h + 0.999) + PAD))
            cid = f"{cond}_{lang}_{aid}"
            fn = cid + ".png"
            im.crop(box).save(os.path.join(a.out_dir, "crops", fn))
            man.write(json.dumps({"id": cid, "file": fn, "task": "text", "kind": "formula" if a.formula else "text", "cat": cls, "lang": lang,
                                  "cond": cond, "ann": aid, "w": box[2] - box[0], "h": box[3] - box[1]},
                                 ensure_ascii=False) + "\n")
            gtf.write(json.dumps({"id": cid, "gt": text}, ensure_ascii=False) + "\n")
            n += 1
    print("crops", n)


if __name__ == "__main__":
    main()
