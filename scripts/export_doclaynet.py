"""DocLayNet v1.2 test (parquet, as downloaded from ModelScope docling-project/DocLayNet-v1.2) -> page files + COCO
ground truth, so every model's adapter reads the same files and pycocotools scores against one json.

    score_venv/bin/python -I export_doclaynet.py SRC_DIR OUT_DIR

OUT_DIR/pages/NNNNN.<ext>   the image bytes exactly as stored in the parquet (no re-encoding)
OUT_DIR/coco_gt.json        images (id = index, file_name, width, height, doc_category), annotations (bbox x, y, w, h
                            as stored, category_id 1..11), categories in DocLayNet's order
"""
import json
import sys
from pathlib import Path

import pyarrow.parquet as pq
from PIL import Image
import io

DLN = ["Caption", "Footnote", "Formula", "List-item", "Page-footer", "Page-header", "Picture", "Section-header",
       "Table", "Text", "Title"]  # DocLayNet COCO ids 1..11

src, out = Path(sys.argv[1]), Path(sys.argv[2])
(out / "pages").mkdir(parents=True, exist_ok=True)
images, anns = [], []
for f in sorted(src.glob("test-*.parquet")):
    t = pq.read_table(f, columns=["image", "bboxes", "category_id", "metadata"])
    for row in t.to_pylist():
        i = len(images)
        data = row["image"]["bytes"]
        im = Image.open(io.BytesIO(data))
        ext = {"PNG": "png", "JPEG": "jpg"}.get(im.format, "png")
        name = f"{i:05d}.{ext}"
        p = out / "pages" / name
        if not p.exists():
            p.write_bytes(data)
        meta = row["metadata"] or {}
        images.append({"id": i, "file_name": name, "width": im.width, "height": im.height,
                       "doc_category": meta.get("doc_category"), "original_filename": meta.get("original_filename")})
        for c, (x, y, w, h) in zip(row["category_id"], row["bboxes"]):
            anns.append({"id": len(anns) + 1, "image_id": i, "category_id": int(c), "bbox": [float(x), float(y), float(w), float(h)],
                         "area": float(w) * float(h), "iscrowd": 0})
json.dump({"images": images, "annotations": anns, "categories": [{"id": k + 1, "name": n} for k, n in enumerate(DLN)]},
          open(out / "coco_gt.json", "w"))
print(len(images), "pages", len(anns), "boxes", "formats", sorted({im["file_name"].rsplit(".", 1)[1] for im in images}),
      "sizes", sorted({(im["width"], im["height"]) for im in images})[:3])
