"""Shared by every model adapter (protocol v1): the page lists, the prediction file, speed with peak VRAM.

An adapter supplies predict(path) -> [(label, score, x0, y0, x1, y1, order), ...] for one page file (batch 1, the
page decoded inside the call), plus a record dict; run(...) does the rest:

    accuracy:  every page of coco_gt.json -> PRED_JSON (the scorer's input)
    speed:     the parity pages, 20 warm-up pages, then each page once, timed; peak VRAM of this process from
               nvidia-smi every 0.5 s -> SPEED_JSON
"""
import glob
import hashlib
import json
import os
import platform
import subprocess
import threading
import time


def sha256(path, limit=None):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class VramPeak:
    """Largest used_memory nvidia-smi reports for this process, sampled every 0.5 s."""

    def __init__(self):
        self.peak = 0
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        pid = str(os.getpid())
        while not self._stop.is_set():
            try:
                out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
                                     capture_output=True, text=True, timeout=5).stdout
                for row in out.splitlines():
                    p, m = [x.strip() for x in row.split(",")]
                    if p == pid:
                        self.peak = max(self.peak, int(m))
            except Exception:
                pass
            self._stop.wait(0.5)

    def __enter__(self):
        self._t.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        self._t.join(2)


def run(args, predict, record, threshold):
    """args: parsed namespace with mode ('accuracy'|'speed'), gt, pages, out, parity, warm."""
    record = dict(record, host=platform.node(), python=platform.python_version(), fetched_at=time.strftime("%F %T"))
    if args.mode == "accuracy":
        if os.path.exists(args.out) and not os.environ.get("BOARD_FORCE"):
            print(f"{args.out} exists, accuracy run skipped (BOARD_FORCE=1 reruns)", flush=True)
            return
        gt = json.load(open(args.gt))
        if getattr(args, "limit", 0):
            gt["images"] = gt["images"][:args.limit]
        pages = []
        t0 = time.time()
        with VramPeak() as vram:
            for k, im in enumerate(gt["images"]):
                dets = predict(os.path.join(args.pages, im["file_name"]))
                pages.append({"id": im["id"], "dets": [[str(l), float(s), float(a), float(b), float(c), float(d), int(o)]
                                                       for l, s, a, b, c, d, o in dets]})
                if k % 500 == 0:
                    print(f"{k}/{len(gt['images'])} pages, {time.time() - t0:.0f} s", flush=True)
        record.update(accuracy_seconds=round(time.time() - t0, 1), accuracy_peak_vram_mib=vram.peak)
        json.dump({"model": record.get("model"), "threshold": threshold, "record": record, "pages": pages}, open(args.out, "w"))
        print(f"wrote {args.out}: {len(pages)} pages in {time.time() - t0:.0f} s, peak {vram.peak} MiB", flush=True)
    else:
        files = sorted(glob.glob(os.path.join(args.parity, "*.png")))
        for f in files[:args.warm]:
            predict(f)
        with VramPeak() as vram:
            t0 = time.perf_counter()
            for f in files:
                predict(f)
            secs = time.perf_counter() - t0
        out = {"model": record.get("model"), "pages": len(files), "seconds": round(secs, 2),
               "pages_per_s": round(len(files) / secs, 2), "peak_vram_mib": vram.peak, "batch": 1, "record": record}
        prev = json.load(open(args.out)) if os.path.exists(args.out) else {"rounds": []}
        prev.setdefault("rounds", []).append(out)
        json.dump(prev, open(args.out, "w"), indent=1)
        print(json.dumps({k: out[k] for k in ("model", "pages_per_s", "peak_vram_mib")}), flush=True)


def add_args(ap):
    ap.add_argument("mode", choices=("accuracy", "speed"))
    ap.add_argument("--gt", default="/data/erase-v100/board/data/doclaynet_test/coco_gt.json")
    ap.add_argument("--pages", default="/data/erase-v100/board/data/doclaynet_test/pages")
    ap.add_argument("--parity", default="/data/erase-v100/data/layout_parity_v1/pages")
    ap.add_argument("--warm", type=int, default=20)
    ap.add_argument("--out", required=True)
