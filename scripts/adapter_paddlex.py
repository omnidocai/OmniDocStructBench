"""PaddleX layout models under protocol v1: PP-DocLayout-L/M/S, PP-DocLayout_plus-L (downloaded by PaddleX from its
official source), PP-DocLayoutV3 / V4 (local model directories).

    PADDLE_PDX_CACHE_HOME=/data/erase-v100/board/paddlex_home PADDLE_PDX_MODEL_SOURCE=bos \
    svc_venv/bin/python -I adapter_paddlex.py accuracy|speed --model PP-DocLayout-L [--model-dir DIR] --out X.json

Accuracy: every box PaddleX returns at threshold 0.001 (its own NMS and post-processing at their defaults); the F1
threshold is the model's own draw_threshold from inference.yml (0.5 if it has none). One page per call (batch 1).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board_common  # noqa: E402

ap = argparse.ArgumentParser()
board_common.add_args(ap)
ap.add_argument("--model", required=True)
ap.add_argument("--model-dir", default=None)
ap.add_argument("--low-threshold", type=float, default=0.001)
ap.add_argument("--device", default="gpu:0")
ap.add_argument("--retry-threshold", type=float, default=0.05)
ap.add_argument("--limit", type=int, default=0, help="first N pages only (a probe)")
args = ap.parse_args()

import paddle  # noqa: E402
import paddlex  # noqa: E402
import yaml  # noqa: E402
from paddlex import create_model  # noqa: E402

kw = {}
if args.device.startswith("cpu"):  # Paddle 3.3's oneDNN path fails on these models (PIR attribute); plain CPU kernels
    from paddlex.inference import PaddlePredictorOption
    kw["pp_option"] = PaddlePredictorOption(run_mode="paddle", device_type="cpu")
model = create_model(model_name=args.model, model_dir=args.model_dir, device=args.device, **kw)
mdir = str(getattr(model, "model_dir", None) or args.model_dir or "")
cfg = {}
for name in ("inference.yml", "inference.yaml"):
    p = os.path.join(mdir, name)
    if os.path.exists(p):
        cfg = yaml.safe_load(open(p))
        break
draw = cfg.get("draw_threshold")
f1_thr = float(draw) if isinstance(draw, (int, float)) else 0.5
weights = [f for f in os.listdir(mdir) if f.endswith((".pdiparams", ".pdmodel", ".json"))] if mdir else []
record = {"model": args.model, "framework": f"paddlex {paddlex.__version__}, paddle {paddle.__version__}",
          "model_dir": mdir, "weights_sha256": {f: board_common.sha256(os.path.join(mdir, f)) for f in sorted(weights)
                                                 if f.endswith(".pdiparams")},
          "labels": (cfg.get("label_list") or []), "input": str(cfg.get("Preprocess", ""))[:300],
          "low_threshold": args.low_threshold, "retry_threshold": args.retry_threshold, "f1_threshold": f1_thr, "f1_threshold_source": "inference.yml draw_threshold" if draw is not None else "default 0.5",
          "postprocess": "PaddleX defaults (layout NMS / unclip / merge as the model's pipeline sets them)", "precision": "FP32 (Paddle Inference)"}
print({k: record[k] for k in ("model", "framework", "model_dir", "f1_threshold")}, flush=True)
if args.mode == "speed":  # protocol v1: speed at the recommended threshold
    args.low_threshold = f1_thr
    record["speed_threshold"] = f1_thr


RETRIED = []


def predict(path):
    try:
        return _predict(path, args.low_threshold)
    except ZeroDivisionError:
        # PaddleX's own overlap filter divides by a box area; at threshold 0.001 PP-DocLayoutV3 can return a box of
        # zero area on some pages. Such a page alone is run again at --retry-threshold, and counted in the record.
        RETRIED.append(os.path.basename(path))
        record["pages_retried_at_retry_threshold"] = len(RETRIED)
        record["retried_pages"] = RETRIED[:50]
        return _predict(path, args.retry_threshold)


def _predict(path, thr):
    out = []
    for res in model.predict(path, batch_size=1, threshold=thr):
        for k, b in enumerate(res["boxes"]):
            x0, y0, x1, y1 = b["coordinate"]
            out.append((b["label"], b["score"], x0, y0, x1, y1, int(b.get("order", -1) if b.get("order") is not None else -1)))
    return out


board_common.run(args, predict, record, f1_thr)
