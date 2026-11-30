"""OmniDocStructBench translation-track tables (protocol v1) from results/translation/tr_*.json.

    score_venv/bin/python -I make_translation_board.py results/translation OUT_PREFIX [AUDIT_JSON]
"""
import json
import os
import sys

src, out = sys.argv[1:3]
audit = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
M = ["pp_doclayout_s", "pp_doclayout_m", "pp_doclayout_l", "pp_doclayout_plus_l", "pp_doclayoutv3", "pp_doclayoutv4",
     "doclayout_yolo", "docling_heron", "mineru", "surya"]
NAME = {"pp_doclayout_s": "PP-DocLayout-S", "pp_doclayout_m": "PP-DocLayout-M", "pp_doclayout_l": "PP-DocLayout-L",
        "pp_doclayout_plus_l": "PP-DocLayout_plus-L", "pp_doclayoutv3": "PP-DocLayoutV3", "pp_doclayoutv4": "PP-DocLayoutV4",
        "doclayout_yolo": "DocLayout-YOLO", "docling_heron": "Docling heron", "mineru": "MinerU (PP-DocLayoutV2)",
        "surya": "Surya 0.16.7", "pp_doclayoutv4svc": "PP-DocLayoutV4, our service"}
THR = {"pp_doclayout_s": "0.5", "pp_doclayout_m": "0.5", "pp_doclayout_l": "0.5", "pp_doclayout_plus_l": "0.5",
       "pp_doclayoutv3": "0.5", "pp_doclayoutv4": "0.5", "doclayout_yolo": "0.2", "docling_heron": "0.6",
       "mineru": "MinerU's per-class", "surya": "none", "pp_doclayoutv4svc": "0.5"}
TITLE = {"dln": "DocLayNet v1.2 test (4,999 pages; text lost by area)",
         "odb": "OmniDocBench (1,651 pages; text lost in characters; numbers only)",
         "odb_nodsb": "OmniDocBench without the 170 docstructbench_* pages (1,481 pages)"}
COLS = [("translation_ready_pct", "ready pages %"), ("text_lost_pct", "text lost %"), ("missed_pct", "missed %"),
        ("text_as_keep_pct", "text as picture/table %"), ("keep_as_text_pct", "table/formula/picture as text %"),
        ("cross_column_merge_per_100_pages", "cross-column merges /100 p"), ("duplicate_per_100_pages", "duplicates /100 p"),
        ("clipped_pct", "clipped %"), ("split_pct", "split %"), ("vertical_merge_per_100_pages", "paragraphs merged /100 p"),
        ("body_as_peripheral_pct", "body as header/footer %"), ("keep_missed_pct", "table/figure missed %")]
VER = os.path.basename(os.path.normpath(src))
LABEL = {"v2": "v2: v1 plus one common de-duplication for every model, decided after the v1 results",
         "v3": "v3: v2 plus the audit's two fixes (ink coverage of text blocks; cross-column merge of column blocks)"}
data, lines = {}, [f"# OmniDocStructBench translation track ({LABEL.get(VER, 'protocol v1')}) - draft, not for publication before the owner's review", ""]
for ds in ("dln", "odb", "odb_nodsb"):
    rows = []
    for m in M:
        path = f"{src}/tr_{m}_{ds}.json"
        if os.path.exists(path):
            rows.append((m, json.load(open(path))["board"]))
    rows.sort(key=lambda r: -r[1]["translation_ready_pct"])
    data[ds] = {m: b for m, b in rows}
    head = ["model", "threshold"] + [c[1] for c in COLS] + (["reading order: disagreeing pairs / pages in order %"] if ds != "dln" else [])
    lines += [f"## {TITLE[ds]}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    def row(m, b):
        cells = [NAME[m], THR[m]] + [f"{b[k]:.2f}" for k, _ in COLS]
        if ds != "dln":
            ro = b["reading_order"]
            cells.append("n/a" if ro == "n/a" else f"{ro['mean_disagreeing_pair_share']:.3f} / {ro['pages_in_order_pct']:.1f}")
        return "| " + " | ".join(cells) + " |"
    for m, b in rows:
        lines.append(row(m, b))
    svc = f"{src}/tr_pp_doclayoutv4svc_{ds}.json"
    if os.path.exists(svc):
        b = json.load(open(svc))["board"]
        data[ds]["pp_doclayoutv4svc (service, not ranked)"] = b
        lines += ["", "Service row, not ranked with the bare models above (our V4 with the service's own post-processing,",
                  "apply_v4_service_post.py; the other projects' pipeline post-processing was not run):", "",
                  "| " + " | ".join(head) + " |", "|" + "---|" * len(head), row("pp_doclayoutv4svc", b)]
    lines.append("")
if audit:
    lines += ["## Audit (pages looked at by hand; share of flags that are real translation problems)", "",
              "| model | dataset | type | flags looked at | real | annotation error | measure artefact |", "|---|---|---|---|---|---|---|"]
    for r in (audit if isinstance(audit, list) else audit.get("rows", [])):
        lines.append(f"| {NAME.get(r['model'], r['model'])} | {r['dataset']} | {r['type']} | {r['n']} | {r['real']} | "
                     f"{r['annotation']} | {r['artefact']} |")
    lines.append("")
lines += ["Ready page: no missed text block, no text taken as a picture/table/formula, no table/formula/picture taken as text,",
          "no cross-column merge, no duplicate text box (PROTOCOL_translation.md). Ground truth scored as a model: DocLayNet",
          "99.92 %, OmniDocBench 99.27 % ready (the rest are the annotation's own overlapping boxes)."]
json.dump(data, open(out + ".json", "w"), indent=1)
open(out + ".md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
