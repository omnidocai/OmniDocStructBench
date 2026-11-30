"""DocLayout-YOLO (opendatalab, DocStructBench weights) under protocol v1.

    doclayout_yolo/venv/bin/python -I adapter_doclayout_yolo.py accuracy|speed --weights W.pt --out X.json [--imgsz 1024]

The project's README example: YOLOv10(weights).predict(image, imgsz=1024, conf=0.2, device="cuda:0"). Accuracy runs
take every box at conf 0.001 (protocol v1); F1 uses the README's conf 0.2. Batch 1, one page per call.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board_common  # noqa: E402

ap = argparse.ArgumentParser()
board_common.add_args(ap)
ap.add_argument("--weights", required=True)
ap.add_argument("--imgsz", type=int, default=1024)
ap.add_argument("--low-threshold", type=float, default=0.001)
ap.add_argument("--f1-threshold", type=float, default=0.2)
ap.add_argument("--name", default="DocLayout-YOLO (DocStructBench)")
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

import doclayout_yolo  # noqa: E402
import torch  # noqa: E402
from doclayout_yolo import YOLOv10  # noqa: E402

model = YOLOv10(args.weights)
if args.mode == "speed":  # protocol v1: speed at the recommended threshold (README conf 0.2)
    args.low_threshold = args.f1_threshold
names = dict(model.names)  # class names from the model itself
record = {"model": args.name, "framework": f"doclayout-yolo {getattr(doclayout_yolo, '__version__', '?')}, torch {torch.__version__}",
          "weights": os.path.basename(args.weights), "weights_sha256": board_common.sha256(args.weights),
          "imgsz": args.imgsz, "low_threshold": args.low_threshold, "f1_threshold": args.f1_threshold,
          "f1_threshold_source": "README example conf=0.2", "precision": "FP32", "device": "cuda:0"}


def predict(path):
    global names
    r = model.predict(path, imgsz=args.imgsz, conf=args.low_threshold, device="cuda:0", verbose=False)[0]
    names = r.names
    b = r.boxes
    xyxy = b.xyxy.cpu().numpy().tolist()
    conf = b.conf.cpu().numpy().tolist()
    cls = b.cls.cpu().numpy().astype(int).tolist()
    return [(names[c], s, *box, -1) for c, s, box in zip(cls, conf, xyxy)]


record["labels"] = [names[k] for k in sorted(names)] if names else []
board_common.run(args, predict, record, args.f1_threshold)
