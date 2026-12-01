"""Draw the ground-truth boxes of a generated set on its pages, for the audit.

    python -I overlay.py SET_DIR OUT_DIR [--names a.png,b.png | --sample N --seed S]
"""
import argparse
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

COL = {"Caption": (230, 120, 0), "Footnote": (120, 60, 200), "Formula": (0, 160, 160), "List-item": (0, 120, 255),
       "Page-footer": (120, 120, 120), "Page-header": (120, 120, 120), "Picture": (220, 0, 180),
       "Section-header": (200, 0, 0), "Table": (0, 170, 0), "Text": (30, 30, 220), "Title": (160, 0, 0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--names", default="")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--gt", default="coco_gt.json")
    ap.add_argument("--numbered", action="store_true", help="label each box 'k Class' and write OUT/boxes.jsonl (audit)")
    ap.add_argument("--max-side", type=int, default=0, help="shrink the saved image so its long side is at most this")
    a = ap.parse_args()
    d, out = Path(a.set_dir), Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    gt = json.load(open(d / a.gt, encoding="utf-8"))
    cats = {c["id"]: c["name"] for c in gt["categories"]}
    by = {}
    for an in gt["annotations"]:
        by.setdefault(an["image_id"], []).append(an)
    ims = gt["images"]
    if a.names:
        want = set(a.names.split(","))
        ims = [im for im in ims if im["file_name"] in want]
    elif a.sample:
        ims = random.Random(a.seed).sample(ims, min(a.sample, len(ims)))
    try:
        font = ImageFont.truetype("arial.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
    listing = open(out / "boxes.jsonl", "w", encoding="utf-8") if a.numbered else None
    for im in ims:
        img = Image.open(d / "pages" / im["file_name"]).convert("RGB")
        dr = ImageDraw.Draw(img)
        boxes = by.get(im["id"], [])
        for k, an in enumerate(boxes):
            x, y, w, h = an["bbox"]
            c = COL[cats[an["category_id"]]]
            dr.rectangle([x, y, x + w, y + h], outline=c, width=2)
            label = f"{k} {cats[an['category_id']]}" if a.numbered else cats[an["category_id"]]
            dr.text((x + 2, y - 15 if y > 15 else y + 2), label, fill=c, font=font)
        if a.max_side and max(img.size) > a.max_side:
            img.thumbnail((a.max_side, a.max_side))
        name = im["file_name"].rsplit(".", 1)[0] + ".jpg"
        img.save(out / name, quality=85)
        if listing:
            listing.write(json.dumps({"page": name, "boxes": [[k, cats[an["category_id"]]] for k, an in enumerate(boxes)]},
                                     ensure_ascii=False) + "\n")
        print(out / name)


if __name__ == "__main__":
    main()
