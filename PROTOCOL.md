# OmniDocStructBench: evaluation protocol v1

(The board was called OmniDocLayoutBench until 2026-11-30 ~20:00, when the owner renamed it. The rules are unchanged.)

Fixed on 2026-11-30, before any model is run. Every model is measured under the same rules. A change to these rules
makes a new version (v2, ...), and every model is run again under it. Customer files are never used.

## Data

| set | pages | licence | use |
|---|---|---|---|
| DocLayNet v1.2, test split | 4,999 (1025 x 1025 PNG, as distributed) | CDLA-Permissive-1.0 | main accuracy table |
| OmniDocBench (version recorded at run time) | 1,651 | the HF card says CC BY-NC 4.0, research only; the ModelScope listing says Apache 2.0 | second accuracy table, **numbers only**: pages and annotations are never redistributed, only cited by link |
| parity set v1 | 470 (195 arXiv cs.CV CC BY 4.0, 275 DocLayNet test) | per page in `layout_parity/set_v1/pages.json` | speed only (the arXiv pages have no labels) |

Every page is read from its file and given to the model as the image itself. The only resizing is whatever the
model's own recommended pipeline does.

## Accuracy on DocLayNet

- **Classes**: all 11 DocLayNet classes: Caption, Footnote, Formula, List-item, Page-footer, Page-header, Picture,
  Section-header, Table, Text, Title.
- **Class mapping**: each model has its own written mapping, recorded with its results, from its classes to these 11.
  - A DocLayNet class the model has no class for scores AP 0. It counts as missed, not dropped.
  - Model classes with no DocLayNet counterpart (for example seal, number, aside text) are dropped from the
    predictions before scoring. The mapping lists them.
- **mAP and AP50**: pycocotools `COCOeval` (iouType bbox, maxDets 100, area range all). The board's figure is the
  mean over the 11 classes. Per-class AP is reported too.
  - Predictions: every detection the model returns at its lowest usable score, up to 100 a page, highest score
    first. "Lowest usable" means the confidence threshold set to 0.001 (the COCO convention) where the API takes a
    threshold. Where it cannot be set that low, the project's own lowest setting is used and recorded. (This detail
    was written down before the first model run.)
  - "Usable" means the low-threshold run still returns every box the model's default-threshold run returns. This
    was checked on 20 DocLayNet pages for each model with a reading-order head:
    - PP-DocLayoutV3 under PaddleX fails it. The boxes it kept at 0.5 / 0.3 / 0.05 / 0.01 / 0.001: 321 / 318 /
      284 / 52 / 40, because its post-processing suppresses the high-score boxes.
    - So does MinerU's PP-DocLayoutV2.
    - Both run at their default thresholds (0.5 / MinerU's class thresholds). This lowers their AP against models
      scored down to 0.001; the board says so.
    - PP-DocLayout-L and _plus-L pass: all 332 / 373 boxes of the 0.5 run are kept at 0.001.
  - A model that gives no scores gets score 1.0 for every box, which makes its AP a single precision/recall point.
    The board notes this.
- **F1**: precision, recall and F1 at IoU 0.5 for every class pooled together, class-aware.
  - Boxes are matched greedily by IoU.
  - Only detections at or above the model's recommended confidence threshold count; 0.5 if the project gives none.
    The threshold used is recorded.
- **Cross-check**: `layout_accuracy.py`'s own AP is reported beside the pycocotools AP, marked "own". It is not used
  for the ranking.

## Accuracy on OmniDocBench

- OmniDocBench's official layout evaluation code (opendatalab/OmniDocBench), with its category mapping, if it runs on
  our prediction format. Otherwise `layout_accuracy.py`'s OmniDocBench loader with a written mapping, marked "own".
- **Reading order**: OmniDocBench's reading-order measure, only for a model that outputs an order itself. Every other
  model gets "n/a". An order made by our own sorting would measure the sorting, not the model, so none is added.

## Speed

- **Hardware**: the build box V100-SXM2-16GB (driver R550), with no other process on the GPU for the whole run (the
  collab thread is told before each window).
- **Process**: one process per model, pinned with `numactl --cpunodebind=0 --membind=0`, CPU governor as found (it is
  recorded).
- **Input**: the 470 parity pages, decoded from PNG inside the timed loop. The model is called page by page (batch 1)
  through its own Python API, after 20 warm-up pages.
- **Settings**: each project's recommended confidence threshold, not the 0.001 used for AP (written down before
  any speed run). At 0.001, PaddleX's post-processing for PP-DocLayoutV3 takes about 1.3 s a page, which is not how
  anyone runs it.
- **Rounds**: 3, interleaved across models (A B C ... A B C ...). The board's figure is the median pages/s.
- **Memory**: peak VRAM is the largest per-process memory nvidia-smi shows, sampled every 0.5 s.
- **Our deployed engine**: our own layout service (V4 `v4_fp32_ncid` behind `/predict`, batch 16) is also measured
  the way it is deployed. That number goes in a separate "service" column; the batch-1 column is the comparable one.

## Recorded for every model

- name, project version or commit, and the date fetched;
- weights file name and sha256;
- code licence and weights licence, as read from the project at run time;
- training data, as the project states it. Contamination column: trained on DocLayNet train? On OmniDocBench? On
  data of unknown origin?
- input resolution, confidence threshold, NMS and other post-processing settings (the project's recommended ones);
- class mapping;
- runtime: venv path, torch / paddle / onnxruntime version, precision (FP32 unless the project's recommended setting
  says otherwise; recorded either way).

## Models (v1)

| model | role |
|---|---|
| DocLayout-YOLO, DocStructBench weights | external |
| MinerU's layout model, the one its pipeline ships (identified from its source at run time) | external |
| Surya layout | external |
| Docling layout (docling-ibm-models, the weights Docling uses by default) | external |
| PP-DocLayout-L / -M / -S (PaddleX), PP-DocLayout_plus-L if cheap | external (Baidu) |
| PP-DocLayoutV3, PP-DocLayoutV4 | re-run under this protocol |
| v4_fp32_ncid (our AOTI package of V4) | speed (same boxes as V4: 0 of 34,943 boxes differ, `layout_v4/README.md`) |

## Layout of the work

- `tools/v100_bench/layout_board/` in this repository holds:
  - the scripts: one adapter per model that writes predictions in one JSON format, the scorers, the speed harness;
  - `results/<model>.json`: predictions summary, metrics, and the record above.
- On the build box: `/data/erase-v100/board/<model>/` holds the venv, weights and raw predictions. Nothing is
  installed system-wide.
