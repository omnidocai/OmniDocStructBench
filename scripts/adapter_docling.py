"""Docling's default layout model "heron" (docling-project/docling-layout-heron, RT-DETRv2) under protocol v1, run as
its model card shows: transformers RTDetrV2ForObjectDetection + RTDetrImageProcessor (640 x 640), post_process_
object_detection. Accuracy at threshold 0.001; F1 at the card's threshold 0.6. Batch 1.

    docling/venv/bin/python -I adapter_docling.py accuracy|speed --weights DIR --out X.json
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board_common  # noqa: E402

ap = argparse.ArgumentParser()
board_common.add_args(ap)
ap.add_argument("--weights", required=True)
ap.add_argument("--low-threshold", type=float, default=0.001)
ap.add_argument("--f1-threshold", type=float, default=0.6)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

import torch  # noqa: E402
import transformers  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import RTDetrImageProcessor, RTDetrV2ForObjectDetection  # noqa: E402

# the model card's classes_map (config.json's id2label in snake case)
CLASSES = ["Caption", "Footnote", "Formula", "List-item", "Page-footer", "Page-header", "Picture", "Section-header",
           "Table", "Text", "Title", "Document Index", "Code", "Checkbox-Selected", "Checkbox-Unselected", "Form",
           "Key-Value Region"]
if args.mode == "speed":  # protocol v1: speed at the recommended threshold (card 0.6)
    args.low_threshold = args.f1_threshold
proc = RTDetrImageProcessor.from_pretrained(args.weights)
model = RTDetrV2ForObjectDetection.from_pretrained(args.weights).to("cuda").eval()
record = {"model": "Docling layout heron", "framework": f"transformers {transformers.__version__}, torch {torch.__version__}",
          "weights": os.path.basename(args.weights.rstrip("/")),
          "weights_sha256": board_common.sha256(os.path.join(args.weights, "model.safetensors")),
          "labels": CLASSES, "input": "RTDetrImageProcessor 640x640", "low_threshold": args.low_threshold,
          "f1_threshold": args.f1_threshold, "f1_threshold_source": "model card example threshold = 0.6",
          "precision": "FP32", "weights_licence": "apache-2.0 (model card)"}


def predict(path):
    image = Image.open(path).convert("RGB")
    inputs = proc(images=[image], return_tensors="pt").to("cuda")
    with torch.no_grad():
        outputs = model(**inputs)
    r = proc.post_process_object_detection(outputs, target_sizes=torch.tensor([image.size[::-1]]),
                                           threshold=args.low_threshold)[0]
    return [(CLASSES[int(l)], float(s), *[float(v) for v in b], -1)
            for s, l, b in zip(r["scores"].tolist(), r["labels"].tolist(), r["boxes"].tolist())]


board_common.run(args, predict, record, args.f1_threshold)
