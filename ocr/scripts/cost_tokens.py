"""Token profile of the OCR crops: image tokens (Claude: ceil(w/28)*ceil(h/28); Qwen3-VL style: ceil(w/32)*ceil(h/32),
min 4) and answer tokens (Qwen3 tokenizer on the ground truth), per set. Run in the directory that holds the sets.

usage: python cost_tokens.py tokenizer.json"""
import glob
import json
import math
import os

from PIL import Image
from tokenizers import Tokenizer

import sys
tok = Tokenizer.from_file(sys.argv[1])  # any Qwen3 tokenizer.json, e.g. OXR-1.0's
out = {}
for d in ("wiki", "wiki_mixed", "lines", "formula"):
    gt = {r["id"]: r["gt"] for r in map(json.loads, open(d + "/gt.jsonl", encoding="utf-8"))}
    c28 = c32 = n = ot = 0
    for i, g in gt.items():
        p = os.path.join(d, "crops", i + ".png")
        if not os.path.exists(p):
            continue
        w, h = Image.open(p).size
        c28 += math.ceil(w / 28) * math.ceil(h / 28)
        c32 += max(4, math.ceil(w / 32) * math.ceil(h / 32))
        ot += len(tok.encode(g).ids)
        n += 1
    out[d] = {"n": n, "img_tok_claude": round(c28 / n, 1), "img_tok_qwen32": round(c32 / n, 1), "answer_tok": round(ot / n, 1)}
    print(d, out[d])
json.dump(out, open("cost_tokens.json", "w"), indent=1)
