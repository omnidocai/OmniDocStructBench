"""MinerU's layout model under protocol v1: MinerU 4.0.12's pipeline runs PP-DocLayoutV2 (transformers backend,
mineru/model/layout/pp_doclayoutv2.py, weights from OpenDataLab/PDF-Extract-Kit-1.0 models/Layout/PP-DocLayoutV2)
with its own post-processing (PaddleX-style filter boxes on, MinerU's layout post-process, reading order from the
model's order head). The module is imported from the extracted MinerU wheel (MINERU_SRC); nothing else of MinerU runs.

Two accuracy runs, because MinerU filters by per-class thresholds (config.class_thresholds) before its
post-processing:
    --variant low       class thresholds 0.001 (protocol v1's "lowest usable score")  -> mAP / AP50
    --variant default   MinerU's own thresholds, its output as shipped                 -> F1 (threshold 0)

    mineru/venv/bin/python -I adapter_mineru.py accuracy|speed --weights DIR --variant low|default --out X.json
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("MINERU_SRC", "/data/erase-v100/board/mineru/src"))
import board_common  # noqa: E402

ap = argparse.ArgumentParser()
board_common.add_args(ap)
ap.add_argument("--weights", required=True)
ap.add_argument("--variant", choices=("low", "default"), default="low")
ap.add_argument("--low-threshold", type=float, default=0.001)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

import torch  # noqa: E402
import transformers  # noqa: E402
from PIL import Image  # noqa: E402
from mineru.model.layout.pp_doclayoutv2 import PPDocLayoutV2LayoutModel  # noqa: E402

model = PPDocLayoutV2LayoutModel(weight=args.weights, device="cuda")
default_thresholds = list(model.config.class_thresholds)
if args.variant == "low":
    model.config.class_thresholds = [args.low_threshold] * len(default_thresholds)
record = {"model": "MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline)",
          "framework": f"mineru 4.0.12 layout module, transformers {transformers.__version__}, torch {torch.__version__}",
          "weights": "PDF-Extract-Kit-1.0/models/Layout/PP-DocLayoutV2",
          "weights_sha256": board_common.sha256(os.path.join(args.weights, "model.safetensors")),
          "variant": args.variant, "class_thresholds_default": default_thresholds,
          "class_thresholds_used": list(model.config.class_thresholds),
          "postprocess": "MinerU defaults: use_paddlex_filter_boxes=True, _apply_layout_post_process, reading order head",
          "precision": "FP32", "code_licence": "MinerU Open Source License (LicenseRef, mineru 4.0.12 METADATA)"}


def predict(path):
    img = Image.open(path).convert("RGB")
    return [(r["label"], float(r["score"]), *[float(v) for v in r["bbox"]], int(r.get("index", -1)))
            for r in model.predict(img)]


board_common.run(args, predict, record, 0.0 if args.variant == "default" else 0.5)
