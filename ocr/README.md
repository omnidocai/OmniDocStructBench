# Block-level OCR: PaddleOCR-VL-1.8, qwen3.7-flash, OXR-1.0 and Claude Opus 5.5 (agent test)

An independent test of OCR on cropped text blocks, the way a layout-then-OCR pipeline (document translation, parsing)
uses a recogniser: every model reads the same crops with the same prompt rules. Tested 2026-12-03 on a 16 GB V100.

- Full review in Chinese: [review_zh.md](review_zh.md) (static), interactive version:
  https://site.unidoc.top/s/d5ecabdb5a466263a703787247757776b8c2086e21389518?pwd=uerb
- Data (crops, text answers, every model's output): the
  [wikistruct-ocr-v0 release](https://github.com/omnidocai/OmniDocStructBench/releases/tag/wikistruct-ocr-v0),
  CC BY-SA 4.0.
- Scoring scripts: [scripts/](scripts/); scores: [results/](results/).

## Results

Character accuracy (%), 1 - edit distance / max(length), averaged over blocks:

| | general text (1,500) | text with inline formulas (972) | real paper lines (1,450) | display formulas (980) |
|---|---|---|---|---|
| **PaddleOCR-VL-1.8** | **98.17** | **98.21** | **96.77** | **97.19** |
| qwen3.7-flash (API) | 97.98 | 98.10 | 96.01 | 97.11 |
| OXR-1.0 | 86.67 | 91.38 | 94.16 | 96.53 |

PaddleOCR-VL-1.8 - qwen3.7-flash, paired bootstrap 95 % intervals: general +0.19 [-0.10, +0.47], inline formulas
+0.11 [-0.18, +0.39], real paper lines +0.76 [+0.33, +1.21], display formulas +0.08 [-0.33, +0.52] (real paper and
textbook formulas alone +1.39 [+0.16, +2.73]). PaddleOCR-VL-1.8 needs its formula prompt for display formulas (95.02
with "OCR:"). OXR-1.0 fails Arabic (28.9), Korean (70.2) and Hindi (82.2).

Claude Opus 5.5 on a stratified 340-crop subset, **as an agent** (subagents reading each crop image with the same
prompt rules; one enlarged small crops; about 57 crops per conversation). A single API call per crop was not tested
and may score lower. Cost per 1,000 general blocks (estimate, below):

| | all 340 | display formulas 80 | cost per 1,000 blocks | relative to Opus 5.5 |
|---|---|---|---|---|
| Claude Opus 5.5 (agent test) | **99.10** | 97.43 | CNY 24-38 | 1 |
| **PaddleOCR-VL-1.8** | 97.92 | **98.01** | **CNY 0.05** | **1/470-1/740** |
| qwen3.7-flash (API) | 97.89 | 96.61 | CNY 0.14 | 1/180-1/280 |
| OXR-1.0 | 92.37 | 96.67 | CNY 0.54 | 1/45-1/70 |

Opus 5.5 - PaddleOCR-VL-1.8: +1.18 [+0.49, +1.92] on the subset; PaddleOCR-VL-1.8 is ahead on display formulas.

## Setup and assumptions

- Data: WikiStruct v0 (this repository's layout set, Wikipedia text in ten languages, clean / scan / photo) for the
  general, inline-formula and most display-formula blocks; public paper pages (arXiv, IEEE) and OmniDocBench formulas
  for the rest. Only the WikiStruct part is redistributed; the other sets are reported as numbers.
- Open models run with their official Transformers code and prompts on a 16 GB V100 in **FP16, not their native
  BF16** (the V100 has no BF16), which may cost a little accuracy; an FP32 re-run of PaddleOCR-VL-1.8 on 300 blocks
  gave identical scores on 299. Speed is the stock implementation, no inference acceleration: PaddleOCR-VL-1.8 4.31
  blocks/s (batch 16), OXR-1.0 0.41 blocks/s (batch 6).
- qwen3.7-flash: Alibaba Cloud Model Studio API, temperature 0.1, thinking off. One block was blocked by the API's
  content moderation (scored 0) and 22 inline-formula blocks came back without `$` delimiters.
- Cost: V100 at CNY 0.8 per hour; qwen3.7-flash CNY 0.2 / 0.8 per million input / output tokens (Beijing, 0-32K);
  Claude Opus 5.5 USD 4 / 20 per million tokens plus 0-100 thinking tokens per block, USD 1 = CNY 7.1. Token counts are
  measured on the crops (`scripts/cost_tokens.py`): about 89 image tokens (70 for qwen) and 76 answer tokens per block,
  plus a 300-token prompt. Estimates, not bills.

## Scripts

- `build_crops.py`: crops blocks from page images by COCO boxes (grown by 4 px).
- `render_text.py`, `match_text.py`: recover each block's exact text from the deterministic WikiStruct layout.
- `score_ocr.py`: character accuracy with NFKC and formula simplification (`--latex`), per language and condition.
- `score_formula.py`: LaTeX token accuracy for display formulas, with structural canonicalisation.
- `paired.py`: paired bootstrap of the difference between two systems.
- `cost_tokens.py`: image and answer token counts per crop.

Code: Apache-2.0 (as the repository). Data: CC BY-SA 4.0.
