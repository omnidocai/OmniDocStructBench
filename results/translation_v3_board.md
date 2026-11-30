# OmniDocStructBench translation track (v3: v2 plus the audit's two fixes (ink coverage of text blocks; cross-column merge of column blocks)) - draft, not for publication before the owner's review

## DocLayNet v1.2 test (4,999 pages; text lost by area)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 83.88 | 3.27 | 0.53 | 2.74 | 5.18 | 0.02 | 0.00 | 0.18 | 1.17 | 24.46 | 1.15 | 10.45 |
| Docling heron | 0.6 | 83.62 | 3.06 | 1.93 | 2.22 | 2.99 | 0.22 | 0.00 | 0.34 | 0.73 | 13.80 | 0.41 | 3.20 |
| PP-DocLayoutV4 | 0.5 | 82.12 | 3.25 | 1.43 | 2.22 | 4.00 | 0.02 | 0.00 | 0.29 | 1.71 | 25.47 | 1.02 | 11.39 |
| Surya 0.16.7 | none | 80.50 | 2.46 | 0.66 | 2.97 | 5.56 | 0.04 | 0.00 | 0.80 | 1.09 | 17.06 | 0.25 | 3.18 |
| PP-DocLayout_plus-L | 0.5 | 76.70 | 2.51 | 2.40 | 1.93 | 8.59 | 0.10 | 0.00 | 0.75 | 0.54 | 36.15 | 0.90 | 12.88 |
| DocLayout-YOLO | 0.2 | 74.41 | 3.02 | 2.00 | 3.10 | 8.85 | 0.12 | 0.00 | 1.46 | 0.57 | 65.27 | 2.37 | 9.46 |
| PP-DocLayoutV3 | 0.5 | 71.29 | 4.52 | 4.46 | 2.68 | 3.52 | 0.04 | 0.00 | 0.32 | 0.70 | 18.30 | 0.76 | 14.45 |
| PP-DocLayout-L | 0.5 | 70.01 | 5.97 | 6.73 | 4.21 | 5.08 | 0.14 | 0.00 | 0.82 | 0.73 | 32.13 | 0.83 | 16.11 |
| PP-DocLayout-M | 0.5 | 29.59 | 22.01 | 25.59 | 8.56 | 2.94 | 0.22 | 0.00 | 3.48 | 0.45 | 30.75 | 1.04 | 26.24 |
| PP-DocLayout-S | 0.5 | 27.79 | 16.48 | 31.95 | 3.22 | 6.35 | 0.64 | 0.00 | 2.11 | 0.69 | 34.77 | 0.83 | 30.58 |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 81.62 | 3.35 | 1.50 | 2.33 | 3.98 | 0.02 | 0.00 | 0.34 | 0.97 | 20.92 | 1.01 | 11.97 |

## OmniDocBench (1,651 pages; text lost in characters; numbers only)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 86.61 | 0.78 | 0.92 | 1.17 | 5.84 | 0.67 | 0.00 | 0.66 | 2.28 | 41.37 | 0.36 | 2.94 | 0.013 / 86.0 |
| PP-DocLayoutV4 | 0.5 | 85.04 | 1.03 | 1.22 | 1.09 | 2.56 | 0.30 | 0.00 | 0.95 | 2.64 | 34.65 | 0.28 | 3.57 | 0.008 / 90.4 |
| DocLayout-YOLO | 0.2 | 75.17 | 3.27 | 1.86 | 5.98 | 8.71 | 0.73 | 0.00 | 0.71 | 1.66 | 56.45 | 1.35 | 2.87 | n/a |
| PP-DocLayout_plus-L | 0.5 | 73.05 | 2.44 | 3.74 | 2.63 | 4.27 | 0.73 | 0.00 | 1.42 | 1.49 | 44.64 | 0.28 | 4.27 | n/a |
| PP-DocLayoutV3 | 0.5 | 70.26 | 2.81 | 6.10 | 0.93 | 2.53 | 0.12 | 0.00 | 0.82 | 1.88 | 27.80 | 0.29 | 4.54 | 0.006 / 87.7 |
| Docling heron | 0.6 | 66.87 | 4.78 | 5.00 | 4.76 | 3.38 | 0.18 | 0.00 | 1.72 | 1.73 | 24.29 | 0.22 | 8.01 | n/a |
| PP-DocLayout-L | 0.5 | 58.15 | 7.34 | 10.44 | 3.84 | 3.33 | 0.73 | 0.00 | 1.61 | 1.29 | 35.55 | 0.34 | 9.39 | n/a |
| Surya 0.16.7 | none | 56.09 | 10.27 | 2.66 | 15.56 | 9.22 | 2.18 | 0.00 | 3.08 | 3.82 | 71.96 | 0.13 | 2.73 | 0.047 / 70.1 |
| PP-DocLayout-M | 0.5 | 26.83 | 40.86 | 34.66 | 15.34 | 1.30 | 1.88 | 0.00 | 3.23 | 0.77 | 29.44 | 0.20 | 17.52 | n/a |
| PP-DocLayout-S | 0.5 | 17.38 | 33.30 | 37.87 | 9.63 | 1.81 | 0.61 | 0.00 | 2.70 | 0.61 | 37.25 | 0.20 | 25.34 | n/a |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 84.86 | 1.03 | 1.24 | 1.09 | 2.58 | 0.24 | 0.00 | 1.03 | 2.32 | 31.86 | 0.28 | 3.62 | 0.009 / 90.3 |

## OmniDocBench without the 170 docstructbench_* pages (1,481 pages)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 85.42 | 0.86 | 0.97 | 1.25 | 6.31 | 0.74 | 0.00 | 0.68 | 2.35 | 45.51 | 0.34 | 3.14 | 0.013 / 85.5 |
| PP-DocLayoutV4 | 0.5 | 83.79 | 1.13 | 1.28 | 1.15 | 2.77 | 0.34 | 0.00 | 0.99 | 2.73 | 36.53 | 0.26 | 3.82 | 0.008 / 90.0 |
| DocLayout-YOLO | 0.2 | 73.13 | 3.65 | 1.94 | 6.38 | 9.40 | 0.74 | 0.00 | 0.72 | 1.75 | 60.16 | 1.35 | 3.09 | n/a |
| PP-DocLayout_plus-L | 0.5 | 70.76 | 2.73 | 3.97 | 2.80 | 4.61 | 0.81 | 0.00 | 1.44 | 1.56 | 47.27 | 0.28 | 4.58 | n/a |
| PP-DocLayoutV3 | 0.5 | 68.80 | 3.07 | 6.34 | 0.97 | 2.75 | 0.14 | 0.00 | 0.85 | 1.95 | 30.52 | 0.29 | 4.89 | 0.007 / 86.8 |
| Docling heron | 0.6 | 64.35 | 5.34 | 5.23 | 5.08 | 3.61 | 0.20 | 0.00 | 1.79 | 1.80 | 26.00 | 0.21 | 8.48 | n/a |
| PP-DocLayout-L | 0.5 | 55.10 | 7.99 | 10.96 | 4.08 | 3.59 | 0.81 | 0.00 | 1.66 | 1.35 | 37.00 | 0.34 | 9.97 | n/a |
| Surya 0.16.7 | none | 53.61 | 11.51 | 2.83 | 16.48 | 9.79 | 2.36 | 0.00 | 3.21 | 3.92 | 78.26 | 0.13 | 2.90 | 0.047 / 70.5 |
| PP-DocLayout-M | 0.5 | 23.97 | 44.71 | 36.14 | 16.39 | 1.39 | 2.03 | 0.00 | 3.22 | 0.79 | 30.25 | 0.19 | 18.48 | n/a |
| PP-DocLayout-S | 0.5 | 15.26 | 36.41 | 39.28 | 10.25 | 1.94 | 0.68 | 0.00 | 2.65 | 0.60 | 38.22 | 0.20 | 26.43 | n/a |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 83.66 | 1.14 | 1.30 | 1.15 | 2.80 | 0.27 | 0.00 | 1.08 | 2.38 | 34.98 | 0.26 | 3.87 | 0.009 / 89.9 |

## Audit (pages looked at by hand; share of flags that are real translation problems)

| model | dataset | type | flags looked at | real | annotation error | measure artefact |
|---|---|---|---|---|---|---|
| DocLayout-YOLO | dln | cross_column_merge | 3 | 3 | 0 | 0 |
| DocLayout-YOLO | dln | missed | 6 | 6 | 0 | 0 |
| DocLayout-YOLO | odb | cross_column_merge | 4 | 4 | 0 | 0 |
| DocLayout-YOLO | odb | missed | 8 | 4 | 0 | 4 |
| Docling heron | dln | cross_column_merge | 4 | 4 | 0 | 0 |
| Docling heron | dln | missed | 5 | 5 | 0 | 0 |
| Docling heron | odb | cross_column_merge | 3 | 3 | 0 | 0 |
| Docling heron | odb | missed | 3 | 2 | 1 | 0 |
| MinerU (PP-DocLayoutV2) | dln | cross_column_merge | 1 | 1 | 0 | 0 |
| MinerU (PP-DocLayoutV2) | dln | missed | 4 | 4 | 0 | 0 |
| MinerU (PP-DocLayoutV2) | odb | cross_column_merge | 5 | 2 | 0 | 3 |
| MinerU (PP-DocLayoutV2) | odb | missed | 5 | 1 | 1 | 3 |
| PP-DocLayout-L | dln | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout-L | dln | missed | 10 | 9 | 0 | 1 |
| PP-DocLayout-L | odb | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout-L | odb | missed | 10 | 8 | 0 | 2 |
| PP-DocLayout-M | dln | cross_column_merge | 4 | 4 | 0 | 0 |
| PP-DocLayout-M | dln | missed | 11 | 10 | 0 | 1 |
| PP-DocLayout-M | odb | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout-M | odb | missed | 7 | 7 | 0 | 0 |
| PP-DocLayout_plus-L | dln | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout_plus-L | dln | missed | 3 | 0 | 1 | 2 |
| PP-DocLayout_plus-L | odb | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout_plus-L | odb | missed | 10 | 6 | 0 | 4 |
| PP-DocLayout-S | dln | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout-S | dln | missed | 9 | 9 | 0 | 0 |
| PP-DocLayout-S | odb | cross_column_merge | 3 | 2 | 0 | 1 |
| PP-DocLayout-S | odb | missed | 16 | 16 | 0 | 0 |
| PP-DocLayoutV3 | dln | cross_column_merge | 2 | 2 | 0 | 0 |
| PP-DocLayoutV3 | dln | missed | 4 | 4 | 0 | 0 |
| PP-DocLayoutV3 | odb | cross_column_merge | 2 | 0 | 0 | 2 |
| PP-DocLayoutV3 | odb | missed | 5 | 4 | 1 | 0 |
| PP-DocLayoutV4 | dln | cross_column_merge | 1 | 1 | 0 | 0 |
| PP-DocLayoutV4 | dln | missed | 4 | 4 | 0 | 0 |
| PP-DocLayoutV4 | odb | cross_column_merge | 4 | 2 | 0 | 2 |
| PP-DocLayoutV4 | odb | missed | 3 | 3 | 0 | 0 |
| Surya 0.16.7 | dln | cross_column_merge | 2 | 2 | 0 | 0 |
| Surya 0.16.7 | dln | missed | 4 | 4 | 0 | 0 |
| Surya 0.16.7 | odb | cross_column_merge | 4 | 4 | 0 | 0 |
| Surya 0.16.7 | odb | missed | 20 | 17 | 0 | 3 |

Ready page: no missed text block, no text taken as a picture/table/formula, no table/formula/picture taken as text,
no cross-column merge, no duplicate text box (PROTOCOL_translation.md). Ground truth scored as a model: DocLayNet
99.92 %, OmniDocBench 99.27 % ready (the rest are the annotation's own overlapping boxes).
