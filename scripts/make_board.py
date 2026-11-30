"""OmniDocStructBench tables from the score and speed files (protocol v1).

    score_venv/bin/python -I make_board.py RESULTS_DIR MAPPINGS_DIR OUT_PREFIX

Columns, the same for every model (no double standard):
  DocLayNet       mAP / AP50 over all 11 classes; "common classes": mean AP / AP50 over the DocLayNet classes the model's
                  published mapping can produce (a class no label maps to is left out here, scored 0 in the 11-class
                  column); F1 at the model's recommended threshold; classes the model lacks
  OmniDocBench    mAP / AP50 / AP75 over the official 10 classes; common-classes mAP over the classes its mapping covers
  speed           median of 3 rounds, pages/s, batch 1, decode + pre-processing + model + the project's own
                  post-processing timed, at the recommended threshold; peak VRAM
"""
import glob
import json
import os
import statistics
import sys

res_dir, map_dir, out = sys.argv[1:4]
MAP = {"pp_doclayout_s": "pp_doclayout_lms", "pp_doclayout_m": "pp_doclayout_lms", "pp_doclayout_l": "pp_doclayout_lms",
       "pp_doclayout_plus_l": "pp_doclayout_plus", "pp_doclayoutv3": "pp_doclayout_v3_v4", "pp_doclayoutv4": "pp_doclayout_v3_v4",
       "doclayout_yolo": "doclayout_yolo_docstructbench", "docling_heron": "docling_heron", "mineru": "pp_doclayout_v3_v4",
       "surya": "surya_layout"}
ORDER = list(MAP)
INPUT = {"pp_doclayout_s": "480x480", "pp_doclayout_m": "640x640", "pp_doclayout_l": "640x640",
         "pp_doclayout_plus_l": "800x800", "pp_doclayoutv3": "800x800", "pp_doclayoutv4": "800x800 (cubic)",
         "doclayout_yolo": "1024 long side (letterbox)", "docling_heron": "640x640", "mineru": "800x800",
         "surya": "768x768"}

# Training-data disclosure (official sources only; "not disclosed" unless a source says yes or no) and licences, the
# same rule for every model (agent research 11-30, sources in the board notes)
META = {
 "pp_doclayout_s": ("yes (PP-DocLayout paper arXiv 2503.17213 s4.1: images from DocLayNet and PubLayNet)", "not disclosed", "Apache-2.0", "Apache-2.0"),
 "pp_doclayout_m": ("yes (same paper; M/S also trained on L's pseudo-labels)", "not disclosed", "Apache-2.0", "Apache-2.0"),
 "pp_doclayout_l": ("yes (same paper)", "not disclosed", "Apache-2.0", "Apache-2.0"),
 "pp_doclayout_plus_l": ("not disclosed (self-built dataset)", "not disclosed", "Apache-2.0", "Apache-2.0"),
 "pp_doclayoutv3": ("not disclosed (in-house 38k; initialised from plus-L)", "not disclosed (used as its evaluation set)", "Apache-2.0", "Apache-2.0"),
 "pp_doclayoutv4": ("not disclosed (no official model card or paper)", "not disclosed", "Apache-2.0 (our decode port)", "PaddlePaddle team's terms (redistributed by OmniDoc, N340)"),
 "doclayout_yolo": ("not disclosed (DocSynth-300K + DocStructBench listed; DocLayNet has separate weights)", "not disclosed; 170 OmniDocBench pages are named docstructbench_* (see the column without them)", "AGPL-3.0", "Apache-2.0 (HF card)"),
 "docling_heron": ("yes (incl. train split; arXiv 2509.11720)", "not disclosed", "transformers Apache-2.0", "Apache-2.0"),
 "mineru": ("not disclosed (PP-DocLayoutV2: self-built 20k; weights byte-identical to Baidu's)", "not disclosed", "MinerU Open Source License", "Apache-2.0 (PaddlePaddle PP-DocLayoutV2)"),
 "surya": ("not disclosed (model card empty)", "not disclosed", "GPL-3.0-or-later", "CC BY-NC-SA 4.0 (ModelScope card)"),
}
THR_LABEL = {"mineru": "MinerU's per-class defaults", "pp_doclayoutv3": "0.5 (default; lowest usable)",
             "surya": "0.5 on its confidence (surya has no threshold)"}
SPEED_THR_LABEL = {"surya": "none (surya applies none)"}
DLN = ["Caption", "Footnote", "Formula", "List-item", "Page-footer", "Page-header", "Picture", "Section-header", "Table",
       "Text", "Title"]


def load(path):
    return json.load(open(path)) if os.path.exists(path) else None


def covered(mapping):
    out = set()
    for v in mapping.values():
        if v == "PAGE_NUMBER":
            out |= {"Page-header", "Page-footer"}
        elif v:
            out.add(v)
    return out


rows = []
for t in ORDER:
    d = load(f"{res_dir}/score_{t}_dln.json")
    o = load(f"{res_dir}/score_{t}_odb.json")
    o2 = load(f"{res_dir}/score_{t}_odb_nodsb.json")
    sp = load(f"{res_dir}/speed_{t}.json")
    dm = json.load(open(f"{map_dir}/dln_{MAP[t]}.json"))
    om = json.load(open(f"{map_dir}/odb_{MAP[t]}.json"))
    row = {"tag": t}
    if d:
        cov = [c for c in DLN if c in covered(dm)]
        row["dln"] = {"model": d["model"], "mAP": d["mAP"], "AP50": d["AP50"], "F1": d["F1"], "P": d["P"], "R": d["R"],
                      "f1_threshold": d["f1_threshold"],
                      "common_mAP": round(statistics.mean(d["per_class"][c]["AP"] for c in cov), 2),
                      "common_AP50": round(statistics.mean(d["per_class"][c]["AP50"] for c in cov), 2),
                      "common_classes": cov, "lacks": [c for c in DLN if c not in cov],
                      "per_class_AP": {c: d["per_class"][c]["AP"] for c in DLN}, "own_AP": d.get("own_AP_mean")}
        row["record"] = d.get("record", {})
    if o:
        ocov = sorted({v for v in om.values() if v})
        cw = o.get("classwise", {})
        row["odb"] = {"mAP": o["mAP"], "AP50": o["AP50"], "AP75": o["AP75"],
                      "common_mAP": round(statistics.mean(cw[c] for c in ocov if c in cw), 2) if cw else None,
                      "common_classes": ocov, "classwise": cw,
                      "without_docstructbench_pages": {k: o2[k] for k in ("mAP", "AP50", "AP75", "pages_predicted")} if o2 else None}
    row["training_data"] = {"DocLayNet": META[t][0], "OmniDocBench": META[t][1]}
    row["licence"] = {"code": META[t][2], "weights": META[t][3]}
    if sp and sp.get("rounds"):
        r = sp["rounds"]
        row["speed"] = {"pages_per_s_median": round(statistics.median(x["pages_per_s"] for x in r), 2),
                        "rounds": [x["pages_per_s"] for x in r], "peak_vram_mib": max(x["peak_vram_mib"] for x in r),
                        "batch": 1, "timed": "file decode + pre-processing + model + the project's post-processing",
                        "threshold": r[-1]["record"].get("speed_threshold", r[-1]["record"].get("low_threshold")),
                        "precision": r[-1]["record"].get("precision"), "input": INPUT[t]}
    rows.append(row)
json.dump(rows, open(out + ".json", "w"), indent=1, ensure_ascii=False)


def f(x):
    return "-" if x is None else f"{x:.2f}" if isinstance(x, float) else str(x)


lines = ["# OmniDocStructBench (protocol v1) - draft, not for publication before the owner's review", "",
         "## DocLayNet v1.2 test (4,999 pages)", "",
         "| model | mAP (11 classes) | AP50 (11) | mAP (common classes) | AP50 (common) | F1 @ thr | thr | lacks |",
         "|---|---|---|---|---|---|---|---|"]
for r in rows:
    d = r.get("dln")
    if d:
        lines.append(f"| {d['model']} | {f(d['mAP'])} | {f(d['AP50'])} | {f(d['common_mAP'])} | {f(d['common_AP50'])} | "
                     f"{f(d['F1'])} | {THR_LABEL.get(r['tag'], d['f1_threshold'])} | {', '.join(d['lacks']) or '-'} |")
lines += ["", "## OmniDocBench layout (1,651 pages, official evaluation code, numbers only)", "",
          "| model | mAP (10 classes) | AP50 | AP75 | mAP (common classes) | mAP without the 170 docstructbench_* pages |",
          "|---|---|---|---|---|---|"]
for r in rows:
    o = r.get("odb")
    if o:
        w = o.get("without_docstructbench_pages") or {}
        lines.append(f"| {r.get('dln', {}).get('model', r['tag'])} | {f(o['mAP'])} | {f(o['AP50'])} | {f(o['AP75'])} | "
                     f"{f(o['common_mAP'])} | {f(w.get('mAP'))} |")
lines += ["", "## Speed, bare model (build-box V100-SXM2-16GB, batch 1, 470 parity pages, median of 3 interleaved rounds)", "",
          "| model | pages/s | rounds | peak VRAM MiB | precision | input | threshold |", "|---|---|---|---|---|---|---|"]
for r in rows:
    s = r.get("speed")
    if s:
        lines.append(f"| {r.get('dln', {}).get('model', r['tag'])} | {f(s['pages_per_s_median'])} | {s['rounds']} | "
                     f"{s['peak_vram_mib']} | {s['precision']} | {str(s['input'])[:40]} | "
                     f"{SPEED_THR_LABEL.get(r['tag'], THR_LABEL.get(r['tag'], s['threshold']))} |")
lines += ["", "Timed per page: file decode + pre-processing + model + the project's own post-processing.", "",
          "Service column, V4 only, not compared with the bare-model rows: our deployed engine (v4_fp32_ncid AOTI package,",
          "FP32, batch 16 through /predict, 2 streams, decode + pre + post + business rules) on the same build-box V100 alone:",
          "81.03 pages/s median of 3 interleaved rounds (81.20 / 80.96 / 81.03), 2860 MiB (layout_v4/README.md, 11-27). On 222",
          "it shares the card with five services under MPS (cap 3584 MiB) and was load-tested at a 50 pages/s target, not to its",
          "maximum.", "",
          "## Training data and licences (official sources only; the same rule for every model)", "",
          "| model | DocLayNet in training | OmniDocBench in training | code licence | weights licence |",
          "|---|---|---|---|---|"]
for r in rows:
    if r.get("training_data"):
        lines.append(f"| {r.get('dln', {}).get('model', r['tag'])} | {r['training_data']['DocLayNet']} | "
                     f"{r['training_data']['OmniDocBench']} | {r['licence']['code']} | {r['licence']['weights']} |")
open(out + ".md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
