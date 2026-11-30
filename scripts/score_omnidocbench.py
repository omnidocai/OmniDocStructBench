"""OmniDocBench layout detection under protocol v1, with the official evaluation code (opendatalab/OmniDocBench, v1_5
branch: pdf_validation.py, task detection_eval, dataset "detection_dataset", metric COCODet = mmeval COCODetection).

    score_venv/bin/python -I score_omnidocbench.py pages OUT_PAGES_JSON         page list for the adapters (--gt)
    score_venv/bin/python -I score_omnidocbench.py score PRED_JSON MAPPING_JSON OUT_JSON

score: the adapter's predictions -> OmniDocBench's own format (page_info.image_path + layout_dets with category_type,
poly, score; the 670 PNG pages match by image_path, which the "simple format" would miss), a config equal to the
official layout_detection.yaml except the two data paths, then odb_venv runs pdf_validation.py and its detect_matrix
is parsed. Pages and annotations stay on the build box; only numbers leave it.
"""
import ast
import json
import os
import re
import subprocess
import sys

B = "/data/erase-v100/board"
ODB = "/data/erase-v100/data/eval_layout/omnidocbench"
CODE = f"{B}/omnidocbench_code/OmniDocBench-1_5"
EVAL_CATS = ["title", "text", "abandon", "figure", "figure_caption", "table", "table_caption", "table_footnote",
             "isolate_formula", "formula_caption"]

if sys.argv[1] == "pages":
    gt = json.load(open(f"{ODB}/OmniDocBench.json"))
    json.dump({"images": [{"id": k, "file_name": os.path.join("images", s["page_info"]["image_path"]),
                           "image_path": s["page_info"]["image_path"]} for k, s in enumerate(gt)]}, open(sys.argv[2], "w"))
    print(len(gt), "pages")
    raise SystemExit

pred_path, map_path, out_path = sys.argv[2:5]
# optional 6th argument: drop the pages whose image_path starts with this prefix, from the ground truth and the
# predictions alike (e.g. "docstructbench_": 170 OmniDocBench pages share their origin with DocStructBench, the
# training set of DocLayout-YOLO's weights)
exclude = sys.argv[5] if len(sys.argv) > 5 else ""
pred = json.load(open(pred_path))
mapping = json.load(open(map_path))
gt_all = json.load(open(f"{ODB}/OmniDocBench.json"))
gt = gt_all
by_id = {k: s["page_info"]["image_path"] for k, s in enumerate(gt_all)}
gt_path = f"{ODB}/OmniDocBench.json"
if exclude:
    gt = [x for x in gt_all if not x["page_info"]["image_path"].startswith(exclude)]
    gt_path = f"{B}/tmp/OmniDocBench_without_{exclude.rstrip('_')}.json"
    json.dump(gt, open(gt_path, "w"))
unknown = sorted({d[0] for p in pred["pages"] for d in p["dets"]} - set(mapping))
if unknown:
    raise SystemExit(f"labels missing from the mapping: {unknown}")
native = []
for p in pred["pages"]:
    dets = []
    for label, score, x0, y0, x1, y1, *_ in p["dets"]:
        c = mapping[label]
        if c:
            dets.append({"category_type": c, "poly": [x0, y0, x1, y0, x1, y1, x0, y1], "score": max(float(score), 1e-6)})
    if exclude and by_id[int(p["id"])].startswith(exclude):
        continue
    native.append({"page_info": {"image_path": by_id[int(p["id"])], "page_no": gt_all[int(p["id"])]["page_info"].get("page_no", 0)},
                   "layout_dets": dets})
tag = os.path.splitext(os.path.basename(out_path))[0]
native_path = f"{B}/tmp/{tag}_odb_native.json"
json.dump(native, open(native_path, "w"))

official = open(f"{CODE}/configs/layout_detection.yaml").read()
cfg = official.replace("dataset_name: detection_dataset_simple_format", "dataset_name: detection_dataset")
cfg = cfg.replace("./demo_data/omnidocbench_demo/OmniDocBench_demo.json", gt_path)
cfg = cfg.replace("./demo_data/detection/detection_prediction.json", native_path)
cfg = re.sub(r"pred_cat_mapping:.*", "pred_cat_mapping:\n" + "".join(f"      {c}: {c}\n" for c in EVAL_CATS), cfg, flags=re.S)
cfg_path = f"{B}/tmp/{tag}_layout_detection.yaml"
open(cfg_path, "w").write(cfg)
r = subprocess.run([f"{B}/odb_venv/bin/python", "pdf_validation.py", "--config", cfg_path], cwd=CODE,
                   capture_output=True, text=True)
line = next((ln for ln in r.stdout.splitlines() if ln.startswith("detect_matrix")), None)
if line is None:
    raise SystemExit("no detect_matrix:\n" + r.stdout[-2000:] + r.stderr[-3000:])
raw = line[len("detect_matrix"):].strip()
if raw.startswith("OrderedDict(") and raw.endswith(")"):
    raw = raw[len("OrderedDict("):-1]
raw = raw.replace("np.float64(", "(").replace("np.float32(", "(")
m = dict(ast.literal_eval(raw))
out = {"model": pred.get("model"), "dataset": "OmniDocBench (layout, official COCODet, v1_5 code)"
       + (f", without the pages named {exclude}*" if exclude else ""), "excluded_prefix": exclude or None,
       "pages": len(gt), "pages_predicted": len(native), "mAP": round(100 * float(m.get("bbox_mAP", 0)), 2),
       "AP50": round(100 * float(m.get("bbox_mAP_50", 0)), 2), "AP75": round(100 * float(m.get("bbox_mAP_75", 0)), 2),
       "classwise": {k[len("bbox_"):-len("_precision")]: round(100 * float(v), 2) for k, v in m.items()
                     if k.startswith("bbox_") and k.endswith("_precision")},
       "raw": {k: (float(v) if isinstance(v, (int, float)) else str(v)) for k, v in m.items()},
       "mapping": mapping, "config_changes": "dataset_name detection_dataset (native format), data paths, pred_cat_mapping identity",
       "record": pred.get("record", {})}
json.dump(out, open(out_path, "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("model", "mAP", "AP50", "AP75", "pages_predicted")}))
