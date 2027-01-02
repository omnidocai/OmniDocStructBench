# OmniDocStructBench



Document layout detection, scored for **document translation**. Ten public layout models, two public test sets,

one set of rules written down before the first number, and every kind of failure checked by hand on the page.



Results of 2026-11-30. Code: Apache-2.0. Leaderboard page: https://omnidocai.github.io/OmniDocStructBench/

> **2027-01-01 Update — Large-PDF Scale, Scanned OCR, Tables & LaTeX Limit Audit ([`large_pdf/`](large_pdf/README.md)):** Reproducible Apache-2.0 corpus of 10 unmodified public PDFs (1.53 MB–403.74 MB, 76–5,364 pages, incl. 216-page archival scans, multi-column arXiv LaTeX papers, and 2,409-page IPCC AR6 WG1) auditing single-pass limits across DeepL (0/10 free, 7/10 Pro), Google Cloud Translation v3 (3/10; 20-page scan cap), Azure AI Translator (5/10 sync, 8/10 async), OmniDoc Web (8/10; 500 MB / 3,000p + OCR), OmniDoc Desktop (10/10; unlimited pages), and BabelDOC / PDFMathTranslate-next (10/10 local). HF dataset mirror: [`omnidoc/OmniDocStructBench-LargePDF`](https://huggingface.co/datasets/omnidoc/OmniDocStructBench-LargePDF).



## Leaderboard: translation-ready pages



A page is *translation-ready* when its layout boxes let a translation pipeline translate every text block once,

in place, without destroying a table, a formula or a picture: no text block missed, no text taken as a picture /

table / formula, no table / formula / picture taken as text, no box running across two columns, no two text

boxes over the same text. Ranked by the mean of the two test sets.



| # | model | DocLayNet test (4,999 p.) | OmniDocBench (1,651 p.) | OmniDocBench without the 170 docstructbench_* pages | text lost, OmniDocBench (characters) | reading order, OmniDocBench (pages fully in order) |

|---|---|---|---|---|---|---|

| 1 | [MinerU 4.0.12 layout (PP-DocLayoutV2)](https://github.com/opendatalab/MinerU) | 83.88 % | 86.61 % | 85.42 % | 0.78 % | 85.95 % |

| 2 | [PP-DocLayoutV4](https://github.com/omnidocai/PP-DocLayoutV4-ONNX) | 82.12 % | 85.04 % | 83.79 % | 1.03 % | 90.43 % |

| 3 | [Docling layout heron](https://huggingface.co/docling-project/docling-layout-heron) | 83.62 % | 66.87 % | 64.35 % | 4.78 % | no order output |

| 4 | [PP-DocLayout_plus-L](https://github.com/PaddlePaddle/PaddleX) | 76.70 % | 73.05 % | 70.76 % | 2.44 % | no order output |

| 5 | [DocLayout-YOLO (DocStructBench)](https://github.com/opendatalab/DocLayout-YOLO) | 74.41 % | 75.17 % | 73.13 % | 3.27 % | no order output |

| 6 | [PP-DocLayoutV3](https://github.com/PaddlePaddle/PaddleX) | 71.29 % | 70.26 % | 68.80 % | 2.81 % | 87.69 % |

| 7 | [Surya 0.16.7 layout](https://github.com/datalab-to/surya) | 80.50 % | 56.09 % | 53.61 % | 10.27 % | 70.09 % |

| 8 | [PP-DocLayout-L](https://github.com/PaddlePaddle/PaddleX) | 70.01 % | 58.15 % | 55.10 % | 7.34 % | no order output |

| 9 | [PP-DocLayout-M](https://github.com/PaddlePaddle/PaddleX) | 29.59 % | 26.83 % | 23.97 % | 40.86 % | no order output |

| 10 | [PP-DocLayout-S](https://github.com/PaddlePaddle/PaddleX) | 27.79 % | 17.38 % | 15.26 % | 33.30 % | no order output |



Not ranked: PP-DocLayoutV4 as our own layout service returns it (its post-processing removes boxes nested in

other text boxes): DocLayNet 81.62 %, OmniDocBench 84.86 %,

without the docstructbench_* pages 83.66 %. The other projects' own pipelines were not run.



Each model runs as its project recommends: the score threshold of its documentation, batch 1, FP32, its own

post-processing as its API applies it. The scores above are version 3 of the rules (below); the full tables with

every failure count are in [results/translation_v3_board.md](results/translation_v3_board.md).



## More data: ICDAR-2023 and WikiStruct (added 2026-12-01)



Four more test sets, scored by the same ten models with the same mappings and the same rules (version 3). What the

sets are and how they are scored is in [PROTOCOL_data_v2.md](PROTOCOL_data_v2.md), written before any model ran on them.



- **ICDAR-2023 DocLayNet competition set**: 498 pages with released ground truth (reports, manuals, patents and

  other), DocLayNet's 11 classes, CDLA-Permissive-1.0.

- **WikiStruct v0** (ours): 415 pages typeset from Wikipedia in ten languages (en, zh, ja, ko, ar, ru, hi, de, fr,

  es; Arabic right to left), in 1 to 3 columns, with pictures, tables, formulas, footnotes, headers and footers.

  Every box is read from the laid-out page, so no person or model drew the labels. A hand check of 100 pages

  (1,827 boxes) found 0.49 % label errors. A scan-like and a photo-like copy of the same pages test robustness.

  CC BY-SA 4.0, like the Wikipedia text; every page names its article and revision.



Translation-ready pages %, ranked by the mean of ICDAR-2023 and WikiStruct:



| # | model | ICDAR-2023 | WikiStruct | WikiStruct, scan | WikiStruct, photo | mAP ICDAR-2023 | mAP WikiStruct |

|---|---|---|---|---|---|---|---|

| 1 | [MinerU 4.0.12 layout (PP-DocLayoutV2)](https://github.com/opendatalab/MinerU) | 79.52 | 92.29 | 91.81 | 87.47 | 30.94 | 48.13 |

| 2 | [Docling layout heron](https://huggingface.co/docling-project/docling-layout-heron) | 81.73 | 88.67 | 88.67 | 85.54 | 56.23 | 62.67 |

| 3 | [PP-DocLayoutV4](https://github.com/omnidocai/PP-DocLayoutV4-ONNX) | 75.90 | 90.60 | 89.16 | 90.12 | 32.87 | 51.17 |

| 4 | [DocLayout-YOLO (DocStructBench)](https://github.com/opendatalab/DocLayout-YOLO) | 70.48 | 94.22 | 92.29 | 90.60 | 32.98 | 46.34 |

| 5 | [PP-DocLayout_plus-L](https://github.com/PaddlePaddle/PaddleX) | 69.68 | 91.33 | 89.64 | 86.75 | 26.88 | 51.08 |

| 6 | [Surya 0.16.7 layout](https://github.com/datalab-to/surya) | 69.48 | 84.10 | 83.13 | 82.41 | 30.84 | 41.17 |

| 7 | [PP-DocLayout-L](https://github.com/PaddlePaddle/PaddleX) | 61.04 | 79.76 | 79.76 | 80.96 | 24.97 | 50.34 |

| 8 | [PP-DocLayoutV3](https://github.com/PaddlePaddle/PaddleX) | 64.06 | 71.57 | 68.92 | 69.16 | 33.40 | 47.17 |

| 9 | [PP-DocLayout-M](https://github.com/PaddlePaddle/PaddleX) | 15.26 | 34.46 | 22.41 | 11.33 | 19.13 | 42.57 |

| 10 | [PP-DocLayout-S](https://github.com/PaddlePaddle/PaddleX) | 10.24 | 20.72 | 17.11 | 11.33 | 18.37 | 38.43 |



WikiStruct translation-ready pages % by language (pages per language in brackets):



| model | ar (33) | de (49) | en (51) | es (52) | fr (38) | hi (26) | ja (34) | ko (49) | ru (44) | zh (39) |

|---|---|---|---|---|---|---|---|---|---|---|

| MinerU 4.0.12 layout (PP-DocLayoutV2) | 81.8 | 95.9 | 98.0 | 90.4 | 97.4 | 92.3 | 91.2 | 91.8 | 93.2 | 87.2 |

| Docling layout heron | 69.7 | 93.9 | 94.1 | 92.3 | 84.2 | 92.3 | 94.1 | 87.8 | 90.9 | 82.1 |

| PP-DocLayoutV4 | 51.5 | 95.9 | 98.0 | 94.2 | 100.0 | 92.3 | 97.1 | 89.8 | 93.2 | 84.6 |

| DocLayout-YOLO (DocStructBench) | 72.7 | 95.9 | 100.0 | 94.2 | 100.0 | 100.0 | 97.1 | 91.8 | 90.9 | 97.4 |

| PP-DocLayout_plus-L | 69.7 | 95.9 | 98.0 | 90.4 | 100.0 | 100.0 | 97.1 | 81.6 | 93.2 | 87.2 |

| Surya 0.16.7 layout | 72.7 | 87.8 | 92.2 | 86.5 | 86.8 | 88.5 | 85.3 | 65.3 | 93.2 | 82.1 |

| PP-DocLayout-L | 42.4 | 83.7 | 86.3 | 80.8 | 97.4 | 84.6 | 88.2 | 73.5 | 79.5 | 76.9 |

| PP-DocLayoutV3 | 30.3 | 77.6 | 84.3 | 73.1 | 89.5 | 69.2 | 79.4 | 73.5 | 68.2 | 59.0 |

| PP-DocLayout-M | 6.1 | 36.7 | 31.4 | 44.2 | 42.1 | 38.5 | 29.4 | 44.9 | 27.3 | 35.9 |

| PP-DocLayout-S | 9.1 | 20.4 | 19.6 | 32.7 | 23.7 | 38.5 | 11.8 | 18.4 | 20.5 | 12.8 |



All counts per set (text lost, missed blocks, cross-column merges, tables and formulas sent to translation) are in

[results/data_v2_board.md](results/data_v2_board.md). The WikiStruct generator is in `scripts/wikigen/`.



**Download WikiStruct v0** (page images, COCO labels, per-page source and picture credits; CC BY-SA 4.0): the

[wikistruct-v0 release](https://github.com/omnidocai/OmniDocStructBench/releases/tag/wikistruct-v0) has the clean (145 MiB), scan (165 MiB) and photo (194 MiB)

copies.



## Why not mAP



COCO mAP scores each test set's own labelling conventions: Title against Section-header, one box per list item

against one per list, box tightness up to IoU 0.95, a page footer weighted like body text. A translation pipeline

does not care about those. It cares about the failures in the table below, most of which mAP charges little or

nothing. The conventional numbers are still given, further down.



| failure | what the reader of the translation gets |

|---|---|

| text block missed | that text stays untranslated |

| text taken as a picture / table / formula | that text stays untranslated |

| table / formula / picture taken as text | it is sent to translation as prose and destroyed |

| one box across two columns | the two columns are translated as one run and typeset across both |

| two text boxes over the same text | that text is translated and printed twice |

| a box cutting part of a block (clipped) | the cut characters are lost |

| wrong reading order | text in the wrong order |



Classes are compared by their role in translation (body text, header/footer, kept regions, numbers), not by

name, so no model is charged for another taxonomy. The roles of every label are in [mappings/roles.json](mappings/roles.json).



## How the rules were kept honest



1. **Written first.** [PROTOCOL_translation.md](PROTOCOL_translation.md) (version 1) was committed on 2026-11-30 before any

   translation score was computed. The ground truth scored as if it were a model must come out clean; this self-test

   found two OmniDocBench group boxes wrongly treated as masks, which was corrected before any model was scored.

2. **One rule for everyone.** All ten models are scored by the same code and roles.

3. **Checked by hand.** For every model, test set and failure type, up to 3 flagged pages (fixed seed) were drawn

   with the annotation and the boxes and judged by reviewers working from one written brief: real problem,

   annotation error, or artefact of the measure. A type with under 70 % real problems is unreliable.

4. **Changes are versions, all published.** Version 1 is the pre-registered result. Version 2 adds one

   de-duplication rule for every model (drop a text box 70 % or more inside a larger one): MinerU's module already

   removes overlaps, the other APIs do not. Version 3 adds the two fixes the audit called for: a text block counts

   as covered by its ink (glyph pixels) rather than its annotated area, and a cross-column merge needs two

   paragraph-sized side-by-side blocks. Version 3's two changed types were audited again.



| failure type | audit of version 1 (298 pages): real / annotation / artefact | real share | version 3 re-audit (112 pages) | real share |

|---|---|---|---|---|

| text block missed | 225 / 4 / 27 | 87.9 % | 123 / 4 / 20 | 83.7 % |

| text taken as picture / table / formula | 219 / 57 / 14 | 75.5 % | unchanged | |

| table / formula / picture taken as text | 118 / 9 / 6 | 88.7 % | unchanged | |

| one box across two columns | 23 / 0 / 73 | 24.0 % | 52 / 0 / 8 | 86.7 % |

| two text boxes over the same text | 131 / 0 / 2 | 98.5 % | unchanged | |



Translation-ready pages under each version (DocLayNet / OmniDocBench):



| model | version 1 | version 2 | version 3 |

|---|---|---|---|

| MinerU 4.0.12 layout (PP-DocLayoutV2) | 82.78 / 81.71 | 83.06 / 81.89 | 83.88 / 86.61 |

| PP-DocLayoutV4 | 74.99 / 72.62 | 81.36 / 81.41 | 82.12 / 85.04 |

| Docling layout heron | 65.87 / 34.10 | 82.46 / 59.24 | 83.62 / 66.87 |

| PP-DocLayout_plus-L | 60.11 / 46.94 | 75.24 / 65.48 | 76.70 / 73.05 |

| DocLayout-YOLO (DocStructBench) | 33.41 / 26.17 | 73.73 / 72.02 | 74.41 / 75.17 |

| PP-DocLayoutV3 | 70.49 / 65.96 | 70.55 / 65.96 | 71.29 / 70.26 |

| Surya 0.16.7 layout | 79.66 / 49.49 | 79.80 / 51.00 | 80.50 / 56.09 |

| PP-DocLayout-L | 52.43 / 38.70 | 68.55 / 51.97 | 70.01 / 58.15 |

| PP-DocLayout-M | 24.66 / 19.62 | 28.97 / 24.77 | 29.59 / 26.83 |

| PP-DocLayout-S | 23.92 / 14.54 | 27.45 / 16.05 | 27.79 / 17.38 |



Version 1's cross-column merges were 24 % real problems (a label and its value on one line, run-in headings,

vertical text, rotated pages) and are marked unreliable for version 1.



## Conventional metrics, for reference



COCO-style detection under [PROTOCOL.md](PROTOCOL.md): pycocotools on DocLayNet's 11 classes, OmniDocBench's

official layout evaluation on its 10 classes. *Common classes* averages only the classes a model's published

label set can produce; the 11-class figure scores a class the model lacks as 0.



| model | DocLayNet mAP | DocLayNet mAP, common classes | lacks | OmniDocBench mAP | OmniDocBench mAP, common classes |

|---|---|---|---|---|---|

| MinerU 4.0.12 layout (PP-DocLayoutV2) | 30.37 | 33.40 | List-item | 39.25 | 43.61 |

| PP-DocLayoutV4 | 29.37 | 32.31 | List-item | 40.09 | 44.55 |

| Docling layout heron | 68.89 | 68.89 | - | 35.10 | 50.15 |

| PP-DocLayout_plus-L | 29.22 | 32.14 | List-item | 34.89 | 43.62 |

| DocLayout-YOLO (DocStructBench) | 30.60 | 37.40 | List-item, Title | 51.16 | 51.16 |

| PP-DocLayoutV3 | 31.70 | 34.87 | List-item | 40.22 | 44.69 |

| Surya 0.16.7 layout | 47.08 | 51.79 | Title | 16.85 | 24.07 |

| PP-DocLayout-L | 26.23 | 28.85 | List-item | 36.19 | 40.21 |

| PP-DocLayout-M | 19.68 | 21.65 | List-item | 27.03 | 30.04 |

| PP-DocLayout-S | 19.96 | 21.96 | List-item | 26.02 | 28.91 |



## Speed (bare model)



Tesla V100-SXM2-16GB, batch 1, 470 pages, median of 3 interleaved rounds; timed per page: file decode,

pre-processing, model and the project's own post-processing, at its recommended threshold.



| model | pages/s | peak VRAM MiB | precision | input |

|---|---|---|---|---|

| PP-DocLayout-S | 32.93 | 422 | FP32 (Paddle Inference) | 480x480 |

| PP-DocLayout-M | 28.31 | 490 | FP32 (Paddle Inference) | 640x640 |

| PP-DocLayout-L | 21.61 | 714 | FP32 (Paddle Inference) | 640x640 |

| DocLayout-YOLO (DocStructBench) | 18.60 | 736 | FP32 | 1024 long side (letterbox) |

| Docling layout heron | 17.11 | 722 | FP32 | 640x640 |

| PP-DocLayoutV4 | 16.94 | 800 | FP32 | 800x800 (cubic) |

| PP-DocLayout_plus-L | 13.56 | 798 | FP32 (Paddle Inference) | 800x800 |

| MinerU 4.0.12 layout (PP-DocLayoutV2) | 11.79 | 816 | FP32 | 800x800 |

| PP-DocLayoutV3 | 6.39 | 988 | FP32 (Paddle Inference) | 800x800 |

| Surya 0.16.7 layout | 2.30 | 1000 | FP32 (surya defaults) | 768x768 |



Not compared with the rows above: our deployed PP-DocLayoutV4 engine (AOTInductor package, FP32, batch 16)

reads 81.03 pages/s on the same card alone.



## Training data and licences



Official sources only; "not disclosed" where a project does not say. A model trained on a test set's training

split is at home on it (DocLayNet: PP-DocLayout-S/M/L and Docling heron).



| model | DocLayNet in training | OmniDocBench in training | code licence | weights licence |

|---|---|---|---|---|

| MinerU 4.0.12 layout (PP-DocLayoutV2) | not disclosed (PP-DocLayoutV2: self-built 20k; weights byte-identical to Baidu's) | not disclosed | MinerU Open Source License | Apache-2.0 (PaddlePaddle PP-DocLayoutV2) |

| PP-DocLayoutV4 | not disclosed (no official model card or paper) | not disclosed | Apache-2.0 (our decode port) | PaddlePaddle team's terms (redistributed by OmniDoc) |

| Docling layout heron | yes (incl. train split; arXiv 2509.11720) | not disclosed | transformers Apache-2.0 | Apache-2.0 |

| PP-DocLayout_plus-L | not disclosed (self-built dataset) | not disclosed | Apache-2.0 | Apache-2.0 |

| DocLayout-YOLO (DocStructBench) | not disclosed (DocSynth-300K + DocStructBench listed; DocLayNet has separate weights) | not disclosed; 170 OmniDocBench pages are named docstructbench_* (see the column without them) | AGPL-3.0 | Apache-2.0 (HF card) |

| PP-DocLayoutV3 | not disclosed (in-house 38k; initialised from plus-L) | not disclosed (used as its evaluation set) | Apache-2.0 | Apache-2.0 |

| Surya 0.16.7 layout | not disclosed (model card empty) | not disclosed | GPL-3.0-or-later | CC BY-NC-SA 4.0 (ModelScope card) |

| PP-DocLayout-L | yes (same paper) | not disclosed | Apache-2.0 | Apache-2.0 |

| PP-DocLayout-M | yes (same paper; M/S also trained on L's pseudo-labels) | not disclosed | Apache-2.0 | Apache-2.0 |

| PP-DocLayout-S | yes (PP-DocLayout paper arXiv 2503.17213 s4.1: images from DocLayNet and PubLayNet) | not disclosed | Apache-2.0 | Apache-2.0 |



## Notes



- **PP-DocLayoutV4**: no released PaddleX version runs it yet; it runs on Paddle Inference with our port of the

  decode in PaddleX pull request 5244 (no business rules). OmniDoc trained none of these models.

- **MinerU** is scored through the layout module of MinerU 4.0.12 (PP-DocLayoutV2 weights, byte-identical to

  Baidu's), including its own overlap handling and per-class thresholds.

- **PP-DocLayoutV3 and MinerU** run at their default thresholds for the conventional metrics: at 0.001 their

  post-processing drops high-score boxes (V3 kept 40 of 321 boxes on 20 pages).

- **Surya** has no score threshold and gives nearly every box confidence 1.0, so its mAP is close to a single

  precision/recall point. Its weights came from the ModelScope mirror (the official bucket was unreachable) and are

  CC BY-NC-SA 4.0.

- **DocLayout-YOLO** is trained on DocStructBench; 170 OmniDocBench pages carry docstructbench_* names, hence the

  column without them.

- **OmniDocBench** results are numbers only; no page or annotation of it is redistributed here. DocLayNet v1.2 test

  is CDLA-Permissive-1.0.

- Remaining audit artefacts in version 3: blocks with nothing to translate (numbering such as "(2)", math-only

  lines, barcodes, names and addresses) still count as text.



## Reproduce



- Data: [DocLayNet v1.2](https://github.com/DS4SD/DocLayNet) test split (exported to pages and COCO ground truth by

  `scripts/export_doclaynet.py`); [OmniDocBench](https://github.com/opendatalab/OmniDocBench) v1.5 with its

  official evaluation code.

- Predictions: `scripts/adapter_*.py` (one per model, the project's own API, one page per call) write

  `pred_<model>_<dataset>.json`.

- Conventional metrics: `scripts/score_doclaynet.py`, `scripts/score_omnidocbench.py`, `scripts/make_board.py`.

- Translation track: `TR_DEDUPE=1 TR_V3=1 python scripts/score_translation.py dln|odb MODEL PRED OUT`, then

  `scripts/make_translation_board.py`; audit pages: `scripts/audit_render.py`.

- The scripts name the directories of our run (`/data/erase-v100/...`); change them to yours.



## 中文说明



OmniDocStructBench 按**文档翻译**的需要给版面检测模型打分：10 个公开模型，两个公开测试集（DocLayNet、OmniDocBench），

规则在算出第一个分数之前写定，每一类判错都抽页面人工核对。主指标是“可直接翻译的页面比例”：没有漏掉的文字、没有把文字当成图表、

没有把表格公式图片当成文字、没有一个框跨两栏、没有同一段字两个框。各版本（v1 事先登记、v2 统一去重、v3 按审核结果修正）和

全部审核数字都公开在本仓库。



2026-12-01 新增四个测试集：ICDAR-2023 DocLayNet 比赛集（498 页），以及我们用维基百科排版生成的 WikiStruct v0（10 种语言 415 页，

含阿拉伯文从右到左），外加它的扫描版和拍照版。WikiStruct 的每个框都直接取自排版结果，人工抽查 100 页 1,827 个框，标注错误率 0.49%；

按 CC BY-SA 4.0 发布，每页注明文章和修订号。规则见 PROTOCOL_data_v2.md，在任何模型运行之前写定。数据包（干净、扫描、拍照三版）在

[wikistruct-v0 发布页](https://github.com/omnidocai/OmniDocStructBench/releases/tag/wikistruct-v0)下载。





## Large-PDF Scale Structural Corpus & Provider Limit Audit (added 2027-01-01)



In addition to page-level layout detection above, [`large_pdf/`](large_pdf/README.md) provides a reproducible Apache-2.0 corpus and deterministic single-pass ingestion audit on **10 unmodified public PDFs spanning 1.53 MB to 403.74 MB and 76 to 5,364 pages** (NIST, IRS, GNU GCC, arXiv, FRASER 216-page archival scan, Pro Git, PostgreSQL 17, Intel SDM, Geometric Deep Learning, and IPCC AR6 WG1 403.74 MB / 2,409-page Full Report), evaluated strictly against primary official documentation ([DeepL](https://support.deepl.com/hc/en-us/articles/360020582359-File-formats-and-limits), [Google Cloud Translation v3](https://docs.cloud.google.com/translate/docs/advanced/translate-documents), [Azure AI Translator](https://learn.microsoft.com/en-us/azure/ai-services/translator/service-limits), [OmniDoc Service Limits](https://docs.omnidoc.top/en/api/service-limits/), and [BabelDOC / PDFMathTranslate-next](https://github.com/funstory-ai/BabelDOC)):



- Cloud single-pass PASS counts (without manual splitting): DeepL Web Free **0/10**, Google Cloud v3 **3/10**, Azure Sync **5/10**, DeepL API Pro **7/10**, Azure Async Blob **8/10**, **OmniDoc Web / REST API 8/10** (only cloud service passing 403.74 MB IPCC AR6 WG1; honestly fails 3,120 p PostgreSQL 17 & 5,364 p Intel SDM above its 3,000-page web cap). Local/self-hosted tools (**OmniDoc Desktop**, **BabelDOC / PDFMathTranslate-next**): **10/10** (local RAM/disk bounded).

- Full SHA-256 manifest, `PyMuPDF` structural metrics, and runnable scripts: [`large_pdf/README.md`](large_pdf/README.md) · [`large_pdf/results/eligibility_matrix.md`](large_pdf/results/eligibility_matrix.md).



## Built by OmniDoc



Maintained by [OmniDoc](https://omnidoc.top/) (layout-preserving AI document translator & office suite, 22 formats, 259 languages, up to 500 MB / 3,000 pages online) — [Service Limits Docs](https://docs.omnidoc.top/en/api/service-limits/) · [Large PDF Guide](https://omnidoc.top/guides/translate-large-pdf/) · [日本語](https://omnidoc.top/ja/) · [Free Web Translation](https://omnidoc.top/en/free/translate/) · [API Docs](https://docs.omnidoc.top/en/) · [PP-DocLayoutV4](https://github.com/omnidocai/PP-DocLayoutV4) · [OmniDoc MCP](https://github.com/lamg-Chen/omnidoc-mcp) · [Wikidata Q142268585](https://www.wikidata.org/wiki/Q142268585) · [Grokipedia: OmniDoc](https://grokipedia.com/page/OmniDoc_software) · [Grokipedia: AI PDF Translation Tools](https://grokipedia.com/page/AI_PDF_translation_tools) · [Supported Formats (500 MB / 3,000 Pages)](https://omnidoc.top/supported-formats/).



Brand disambiguation: OmniDoc (`omnidoc.top`) is not affiliated with `omnidoc.fr`, `omnidoc.be`, `omnidocs.com`, `omnidoc.io`, or `OmniDocBench` (CVPR 2025 benchmark). See [What is OmniDoc?](https://omnidoc.top/guides/what-is-omnidoc/en/).
