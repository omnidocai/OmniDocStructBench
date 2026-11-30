# OmniDocStructBench (protocol v1) - draft, not for publication before the owner's review

## DocLayNet v1.2 test (4,999 pages)

| model | mAP (11 classes) | AP50 (11) | mAP (common classes) | AP50 (common) | F1 @ thr | thr | lacks |
|---|---|---|---|---|---|---|---|
| PP-DocLayout-S | 19.96 | 39.08 | 21.96 | 42.99 | 50.84 | 0.5 | List-item |
| PP-DocLayout-M | 19.68 | 37.80 | 21.65 | 41.58 | 49.86 | 0.5 | List-item |
| PP-DocLayout-L | 26.23 | 47.86 | 28.85 | 52.65 | 57.35 | 0.5 | List-item |
| PP-DocLayout_plus-L | 29.22 | 52.47 | 32.14 | 57.72 | 59.01 | 0.5 | List-item |
| PP-DocLayoutV3 | 31.70 | 50.32 | 34.87 | 55.36 | 65.14 | 0.5 (default; lowest usable) | List-item |
| PP-DocLayoutV4 | 29.37 | 51.38 | 32.31 | 56.52 | 64.28 | 0.5 | List-item |
| DocLayout-YOLO (DocStructBench) | 30.60 | 48.59 | 37.40 | 59.38 | 65.76 | 0.2 | List-item, Title |
| Docling layout heron | 68.89 | 86.19 | 68.89 | 86.19 | 85.98 | 0.6 | - |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 30.37 | 50.83 | 33.40 | 55.91 | 63.19 | MinerU's per-class defaults | List-item |
| Surya layout (surya-ocr 0.16.7) | 47.08 | 69.06 | 51.79 | 75.96 | 86.27 | 0.5 on its confidence (surya has no threshold) | Title |

## OmniDocBench layout (1,651 pages, official evaluation code, numbers only)

| model | mAP (10 classes) | AP50 | AP75 | mAP (common classes) | mAP without the 170 docstructbench_* pages |
|---|---|---|---|---|---|
| PP-DocLayout-S | 26.02 | 41.21 | 25.26 | 28.91 | 24.80 |
| PP-DocLayout-M | 27.03 | 41.67 | 26.35 | 30.04 | 25.64 |
| PP-DocLayout-L | 36.19 | 54.15 | 34.94 | 40.21 | 35.48 |
| PP-DocLayout_plus-L | 34.89 | 49.29 | 34.45 | 43.62 | 33.90 |
| PP-DocLayoutV3 | 40.22 | 49.76 | 43.61 | 44.69 | 39.11 |
| PP-DocLayoutV4 | 40.09 | 51.96 | 43.25 | 44.55 | 38.72 |
| DocLayout-YOLO (DocStructBench) | 51.16 | 61.92 | 54.95 | 51.16 | 49.38 |
| Docling layout heron | 35.10 | 46.96 | 36.47 | 50.15 | 34.22 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 39.25 | 48.71 | 42.32 | 43.61 | 37.79 |
| Surya layout (surya-ocr 0.16.7) | 16.85 | 24.62 | 17.64 | 24.07 | 15.82 |

## Speed, bare model (build-box V100-SXM2-16GB, batch 1, 470 parity pages, median of 3 interleaved rounds)

| model | pages/s | rounds | peak VRAM MiB | precision | input | threshold |
|---|---|---|---|---|---|---|
| PP-DocLayout-S | 32.93 | [23.52, 36.32, 32.93] | 422 | FP32 (Paddle Inference) | 480x480 | 0.5 |
| PP-DocLayout-M | 28.31 | [20.32, 31.97, 28.31] | 490 | FP32 (Paddle Inference) | 640x640 | 0.5 |
| PP-DocLayout-L | 21.61 | [18.62, 22.93, 21.61] | 714 | FP32 (Paddle Inference) | 640x640 | 0.5 |
| PP-DocLayout_plus-L | 13.56 | [10.16, 13.56, 16.68] | 798 | FP32 (Paddle Inference) | 800x800 | 0.5 |
| PP-DocLayoutV3 | 6.39 | [6.39, 5.56, 8.16] | 988 | FP32 (Paddle Inference) | 800x800 | 0.5 (default; lowest usable) |
| PP-DocLayoutV4 | 16.94 | [17.6, 16.2, 16.94] | 800 | FP32 | 800x800 (cubic) | 0.5 |
| DocLayout-YOLO (DocStructBench) | 18.60 | [18.6, 18.45, 18.78] | 736 | FP32 | 1024 long side (letterbox) | 0.2 |
| Docling layout heron | 17.11 | [17.08, 17.53, 17.11] | 722 | FP32 | 640x640 | 0.6 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 11.79 | [11.79, 11.87, 10.53] | 816 | FP32 | 800x800 | MinerU's per-class defaults |
| Surya layout (surya-ocr 0.16.7) | 2.30 | [2.3, 1.99, 2.38] | 1000 | FP32 (surya defaults) | 768x768 | none (surya applies none) |

Timed per page: file decode + pre-processing + model + the project's own post-processing.

Service column, V4 only, not compared with the bare-model rows: our deployed engine (v4_fp32_ncid AOTI package,
FP32, batch 16 through /predict, 2 streams, decode + pre + post + business rules) on the same build-box V100 alone:
81.03 pages/s median of 3 interleaved rounds (81.20 / 80.96 / 81.03), 2860 MiB (layout_v4/README.md, 11-27). On 222
it shares the card with five services under MPS (cap 3584 MiB) and was load-tested at a 50 pages/s target, not to its
maximum.

## Training data and licences (official sources only; the same rule for every model)

| model | DocLayNet in training | OmniDocBench in training | code licence | weights licence |
|---|---|---|---|---|
| PP-DocLayout-S | yes (PP-DocLayout paper arXiv 2503.17213 s4.1: images from DocLayNet and PubLayNet) | not disclosed | Apache-2.0 | Apache-2.0 |
| PP-DocLayout-M | yes (same paper; M/S also trained on L's pseudo-labels) | not disclosed | Apache-2.0 | Apache-2.0 |
| PP-DocLayout-L | yes (same paper) | not disclosed | Apache-2.0 | Apache-2.0 |
| PP-DocLayout_plus-L | not disclosed (self-built dataset) | not disclosed | Apache-2.0 | Apache-2.0 |
| PP-DocLayoutV3 | not disclosed (in-house 38k; initialised from plus-L) | not disclosed (used as its evaluation set) | Apache-2.0 | Apache-2.0 |
| PP-DocLayoutV4 | not disclosed (no official model card or paper) | not disclosed | Apache-2.0 (our decode port) | PaddlePaddle team's terms (redistributed by OmniDoc) |
| DocLayout-YOLO (DocStructBench) | not disclosed (DocSynth-300K + DocStructBench listed; DocLayNet has separate weights) | not disclosed; 170 OmniDocBench pages are named docstructbench_* (see the column without them) | AGPL-3.0 | Apache-2.0 (HF card) |
| Docling layout heron | yes (incl. train split; arXiv 2509.11720) | not disclosed | transformers Apache-2.0 | Apache-2.0 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | not disclosed (PP-DocLayoutV2: self-built 20k; weights byte-identical to Baidu's) | not disclosed | MinerU Open Source License | Apache-2.0 (PaddlePaddle PP-DocLayoutV2) |
| Surya layout (surya-ocr 0.16.7) | not disclosed (model card empty) | not disclosed | GPL-3.0-or-later | CC BY-NC-SA 4.0 (ModelScope card) |
