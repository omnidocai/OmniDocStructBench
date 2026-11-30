"""Translation-track audit pages (PROTOCOL_translation.md v1, "Audit, model by model"): for every model, dataset and
failure type of the ready-page test, up to 3 flagged pages drawn with seed 20261130, with the ground truth and the
model's operating boxes on the page; the flagged items are filled.

    score_venv/bin/python -I audit_render.py results/translation OUT_DIR [TYPES]

Colours: ground truth outlines green (TEXT), blue (KEEP), grey (PERI / NUM); predictions outlines red (TEXT),
orange (PERI), purple (KEEP); flagged ground truth filled yellow, flagged predictions filled magenta.
OUT_DIR/index.json lists every drawn page with its flags. OmniDocBench pages stay off any public place.
"""
import json
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_translation as st  # noqa: E402

src, out = sys.argv[1:3]
TYPES = ["missed", "text_as_keep", "keep_as_text", "cross_column_merge", "duplicate"]
if len(sys.argv) > 3:  # e.g. "missed,cross_column_merge": only the types a later version changed
    TYPES = sys.argv[3].split(",")
MODELS = ["pp_doclayout_s", "pp_doclayout_m", "pp_doclayout_l", "pp_doclayout_plus_l", "pp_doclayoutv3",
          "pp_doclayoutv4", "doclayout_yolo", "docling_heron", "mineru", "surya"]
PAGE_DIR = {"dln": "/data/erase-v100/board/data/doclaynet_test/pages",
            "odb": "/data/erase-v100/data/eval_layout/omnidocbench/images"}
GT_COL = {"TEXT": (0, 160, 0), "KEEP": (0, 90, 255), "PERI": (128, 128, 128), "NUM": (128, 128, 128)}
PR_COL = {"TEXT": (230, 0, 0), "PERI": (255, 140, 0), "KEEP": (150, 0, 200)}
index = []
for ds in ("dln", "odb"):
    gt = {pid: (path, items) for pid, w, h, path, items, ign in st.load_gt(ds)}
    for m in MODELS:
        fail = json.load(open(f"{src}/tr_{m}_{ds}.json"))["failing_pages"]
        for typ in TYPES:
            pages = [p for p in fail if typ in p["flags"]]
            pick = random.Random(20261130).sample(pages, min(3, len(pages)))
            for k, p in enumerate(pick):
                path, items = gt[p["page"]]
                im = Image.open(os.path.join(PAGE_DIR[ds], os.path.basename(path))).convert("RGB")
                over = Image.new("RGBA", im.size, (0, 0, 0, 0))
                d = ImageDraw.Draw(over)
                flagged = p["flags"][typ]
                if typ in ("missed", "text_as_keep", "keep_as_text"):
                    for i in flagged:
                        d.rectangle(items[i][1], fill=(255, 230, 0, 110))
                elif typ == "cross_column_merge":
                    for j in flagged:
                        d.rectangle(p["preds"][j][1:], fill=(255, 0, 255, 70))
                else:
                    for a, b in flagged:
                        for j in (a, b):
                            d.rectangle(p["preds"][j][1:], fill=(255, 0, 255, 60))
                im = Image.alpha_composite(im.convert("RGBA"), over).convert("RGB")
                d = ImageDraw.Draw(im)
                lw = max(2, im.width // 600)
                for role, b, *_ in items:
                    d.rectangle(b, outline=GT_COL[role], width=lw)
                for role, *b in p["preds"]:
                    x0, y0, x1, y1 = b
                    d.rectangle((x0 + lw, y0 + lw, x1 - lw, y1 - lw), outline=PR_COL[role], width=lw)
                s = 1400 / max(im.size)
                if s < 1:
                    im = im.resize((round(im.width * s), round(im.height * s)), Image.Resampling.LANCZOS)
                name = f"{ds}/{m}/{typ}_{k}_p{p['page']}.jpg"
                os.makedirs(os.path.dirname(os.path.join(out, name)), exist_ok=True)
                im.save(os.path.join(out, name), quality=85)
                index.append({"file": name, "dataset": ds, "model": m, "type": typ, "page": p["page"],
                              "n_flagged": len(flagged), "flags_on_page": {t: len(v) for t, v in p["flags"].items()}})
json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=1)
print(len(index), "pages drawn")
