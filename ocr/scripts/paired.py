"""Paired comparison of two systems on the same crops: mean difference, 95 % bootstrap interval, wins / ties / losses.

usage: python paired.py manifest.jsonl gt.jsonl A=out.jsonl[:field] B=out.jsonl[:field] [--latex]
"""
import json
import random
import sys

import score_ocr as s


def load(spec):
    name, path = spec.split("=", 1)
    field = "out"
    if ":" in path[2:]:
        path, field = path.rsplit(":", 1)
    return name, {r["id"]: r.get(field) for r in map(json.loads, open(path, encoding="utf-8"))}


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--latex" in sys.argv:
        s.L2U = s.formulas_plain
    man = [json.loads(l) for l in open(args[0], encoding="utf-8")]
    gt = {r["id"]: r["gt"] for r in map(json.loads, open(args[1], encoding="utf-8"))}
    (na, a), (nb, b) = load(args[2]), load(args[3])
    d = [s.acc(a.get(m["id"]) or "", gt[m["id"]]) - s.acc(b.get(m["id"]) or "", gt[m["id"]]) for m in man]
    rng = random.Random(1)
    boots = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(2000))
    win = sum(x > 1e-9 for x in d)
    loss = sum(x < -1e-9 for x in d)
    print("%s - %s: mean %+.2f points, 95%% CI [%+.2f, %+.2f]; %s better on %d, %s better on %d, equal %d" % (
        na, nb, 100 * sum(d) / len(d), 100 * boots[50], 100 * boots[1949], na, win, nb, loss, len(d) - win - loss))


if __name__ == "__main__":
    main()
