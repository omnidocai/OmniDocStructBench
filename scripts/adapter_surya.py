"""Surya's layout model under protocol v1. Surya 0.24 (newest) has no layout model of its own any more: layout goes
through its general VLM (surya-ocr-2.5) behind a vLLM or llama.cpp server, which does not run on the V100 (sm_70)
without building llama.cpp. So this is surya-ocr 0.16.7, the last release line with the dedicated layout model
(SuryaLayoutModel, 768 x 768, at most 100 boxes, reading order "position"). Its own checkpoint (s3://layout/2025_02_18
on models.datalab.to) is unreachable from the build box; the weights are ModelScope's datalab-to/surya_layout
(CC BY-NC-SA 4.0), loaded through LAYOUT_MODEL_CHECKPOINT. Scores are the label's top-k probability ("confidence",
mostly 1.0), so its AP is close to a single precision / recall point. Batch 1.

    surya016/venv/bin/python -I adapter_surya.py accuracy|speed --weights DIR --out X.json
    (with /data/erase-v100/tools/mixed/coexist_env.sh sourced: triton needs its CPATH for Python's headers)
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board_common  # noqa: E402

ap = argparse.ArgumentParser()
board_common.add_args(ap)
ap.add_argument("--weights", required=True)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()
os.environ["LAYOUT_MODEL_CHECKPOINT"] = args.weights

import torch  # noqa: E402
import transformers  # noqa: E402
from PIL import Image  # noqa: E402
from surya.layout import LayoutPredictor  # noqa: E402
from surya.layout.model.config import ID_TO_LABEL  # noqa: E402
from surya.settings import settings  # noqa: E402

lp = LayoutPredictor()
record = {"model": "Surya layout (surya-ocr 0.16.7)", "framework": f"surya-ocr 0.16.7, transformers {transformers.__version__}, torch {torch.__version__}",
          "weights": "ModelScope datalab-to/surya_layout", "weights_sha256": board_common.sha256(os.path.join(args.weights, "model.safetensors")),
          "labels": [ID_TO_LABEL[k] for k in sorted(ID_TO_LABEL)], "input": f"{settings.LAYOUT_IMAGE_SIZE}, max boxes {settings.LAYOUT_MAX_BOXES}",
          "low_threshold": None, "f1_threshold": 0.5, "f1_threshold_source": "no threshold in surya; 0.5 on its confidence",
          "code_licence": "GPL-3.0-or-later", "weights_licence": "cc-by-nc-sa-4.0 (ModelScope card)",
          "note": "own checkpoint s3://layout/2025_02_18 unreachable; ModelScope mirror used, identity with it not verified",
          "precision": "FP32 (surya defaults)"}


def predict(path):
    img = Image.open(path).convert("RGB")
    r = lp([img])[0]
    return [(b.label, float(b.confidence if b.confidence is not None else 1.0), *[float(v) for v in b.bbox], int(b.position))
            for b in r.bboxes]


board_common.run(args, predict, record, 0.5)
