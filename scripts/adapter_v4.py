"""PP-DocLayoutV4 under protocol v1. No released PaddleX has V4 bindings (3.7.2 is the newest on PyPI: "No engine
bindings registered for model 'PP-DocLayoutV4'"), so the model runs on Paddle Inference with the decode of the PaddleX
pull request that adds V4 (PR 5244, Apache-2.0), as ported in v4_compare.py: inputs 800 x 800 cubic, score threshold,
reading order over the boxes >= 0.5, rectangle layout NMS. No business rules, no +0.5 px shift (our deployed engine
adds both; not used here).

    svc_venv/bin/python -I adapter_v4.py accuracy|speed --model-dir DIR --out X.json
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get("V4_COMPARE_DIR", "/data/erase-v100/tools/v100_bench"))
import board_common  # noqa: E402

ap = argparse.ArgumentParser()
board_common.add_args(ap)
ap.add_argument("--model-dir", required=True)
ap.add_argument("--low-threshold", type=float, default=0.001)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import paddle  # noqa: E402
import yaml  # noqa: E402
from v4_compare import LABELS, predictor, run, split_v4  # noqa: E402

cfg = yaml.safe_load(open(os.path.join(args.model_dir, "inference.yml")))
f1_thr = float(cfg.get("draw_threshold", 0.5))
pred = predictor(args.model_dir, "gpu", False)
if args.mode == "speed":  # protocol v1: speed at the recommended threshold
    args.low_threshold = f1_thr
record = {"model": "PP-DocLayoutV4", "framework": f"paddle {paddle.__version__} Inference (FP32) + v4_compare.py port of PaddleX PR 5244 decode",
          "model_dir": args.model_dir,
          "weights_sha256": {"inference.pdiparams": board_common.sha256(os.path.join(args.model_dir, "inference.pdiparams"))},
          "labels": cfg.get("label_list"), "input": "800x800 INTER_CUBIC, RGB /255", "low_threshold": args.low_threshold,
          "f1_threshold": f1_thr, "f1_threshold_source": "inference.yml draw_threshold",
          "postprocess": "rectangle layout NMS; reading order (PR 5244) over boxes >= 0.5", "precision": "FP32"}


def predict(path):
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    outs, sizes = run(pred, [img])
    r = split_v4(outs, sizes, args.low_threshold)[0]
    return [(LABELS[c], float(s), *[float(v) for v in b], int(o)) for c, s, b, o in zip(r["cls"], r["score"], r["box"], r["order"])]


board_common.run(args, predict, record, f1_thr)
