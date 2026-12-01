"""Data v2 tables (PROTOCOL_data_v2.md) from the score and translation files of run_wiki.sh.

    python -I make_board_v2.py RESULTS_DIR DATA_DIR OUT_PREFIX [SET ...]

For each set: the DocLayNet metrics (mAP, AP50 over the 11 classes, F1 at the model's threshold) and the translation
track v3 (translation-ready pages, text lost, missed text blocks, cross-column merges, tables / formulas / pictures
sent to translation). For the WikiStruct sets also translation-ready pages per language (from the failing-page list,
languages from the set's coco_gt.json), and for the scan / photo copies the change from the clean pages.
Writes OUT_PREFIX.md and OUT_PREFIX.json.
"""
import json
import os
import sys

MODELS = ["pp_doclayout_s", "pp_doclayout_m", "pp_doclayout_l", "pp_doclayout_plus_l", "pp_doclayoutv3",
          "pp_doclayoutv4", "doclayout_yolo", "docling_heron", "mineru", "surya"]
TITLE = {
    "icdar23": "ICDAR-2023 DocLayNet competition set (498 pages; CDLA-Permissive-1.0)",
    "wiki_v0": "WikiStruct v0, clean (Wikipedia in 10 languages, exact labels)",
    "wiki_v0_scan": "WikiStruct v0, scan copy",
    "wiki_v0_photo": "WikiStruct v0, photo copy",
}


def load(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


def main():
    res, data, out = sys.argv[1:4]
    sets = sys.argv[4:] or list(TITLE)
    table, md = {}, []
    for s in sets:
        gt = load(os.path.join(data, s, "coco_gt.json"))
        lang_of = {im["file_name"]: im.get("lang") for im in gt["images"]} if gt else {}
        langs = sorted({v for v in lang_of.values() if v})
        pages_by_lang = {l: sum(1 for v in lang_of.values() if v == l) for l in langs}
        rows = {}
        for m in MODELS:
            sc = load(os.path.join(res, f"score_{m}_{s}.json"))
            tr = load(os.path.join(res, f"tr_{m}_{s}.json"))
            if not sc and not tr:
                continue
            r = {"name": (sc or {}).get("model", m)}
            if sc:
                r.update(mAP=sc["mAP"], AP50=sc["AP50"], F1=sc["F1"], f1_threshold=sc.get("f1_threshold"))
            if tr:
                b = tr["board"]
                r.update(ready=b["translation_ready_pct"], lost=b["text_lost_pct"], missed=b["missed_pct"],
                         xcol=b["cross_column_merge_per_100_pages"], keep_as_text=b["keep_as_text_pct"],
                         text_as_keep=b["text_as_keep_pct"])
                if langs:
                    fail = {}
                    for f in tr.get("failing_pages", []):
                        l = lang_of.get(os.path.basename(f["image"]))
                        fail[l] = fail.get(l, 0) + 1
                    r["ready_by_lang"] = {l: round(100 * (1 - fail.get(l, 0) / pages_by_lang[l]), 1) for l in langs}
            rows[m] = r
        table[s] = {"title": TITLE.get(s, s), "pages": len(lang_of), "pages_by_lang": pages_by_lang, "rows": rows}
        md.append(f"### {TITLE.get(s, s)}\n")
        md.append(f"{len(lang_of)} pages.\n")
        md.append("| model | mAP | AP50 | F1 | translation-ready % | text lost % | missed % | cross-column merges / 100 pages | tables, formulas, pictures sent to translation % |")
        md.append("|---|---|---|---|---|---|---|---|---|")
        order = sorted(rows, key=lambda m: -(rows[m].get("ready") or 0))
        for m in order:
            r = rows[m]
            md.append(f"| {r['name']} | {r.get('mAP', '')} | {r.get('AP50', '')} | {r.get('F1', '')} | {r.get('ready', '')} | "
                      f"{r.get('lost', '')} | {r.get('missed', '')} | {r.get('xcol', '')} | {r.get('keep_as_text', '')} |")
        md.append("")
        if langs and any("ready_by_lang" in r for r in rows.values()):
            md.append("Translation-ready pages by language (%):\n")
            md.append("| model | " + " | ".join(f"{l} ({pages_by_lang[l]})" for l in langs) + " |")
            md.append("|---|" + "---|" * len(langs))
            for m in order:
                rl = rows[m].get("ready_by_lang", {})
                md.append(f"| {rows[m]['name']} | " + " | ".join(str(rl.get(l, "")) for l in langs) + " |")
            md.append("")
    if "wiki_v0" in table:
        clean = table["wiki_v0"]["rows"]
        for s in ("wiki_v0_scan", "wiki_v0_photo"):
            if s not in table:
                continue
            md.append(f"Change from the clean pages, {s.split('_')[-1]} copy (points):\n")
            md.append("| model | mAP | translation-ready |")
            md.append("|---|---|---|")
            for m, r in table[s]["rows"].items():
                c = clean.get(m, {})
                if "mAP" in r and "mAP" in c:
                    md.append(f"| {r['name']} | {round(r['mAP'] - c['mAP'], 2):+} | {round(r.get('ready', 0) - c.get('ready', 0), 2):+} |")
            md.append("")
    open(out + ".md", "w", encoding="utf-8").write("\n".join(md))
    json.dump(table, open(out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
