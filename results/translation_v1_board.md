# OmniDocStructBench translation track (protocol v1) - draft, not for publication before the owner's review

## DocLayNet v1.2 test (4,999 pages; text lost by area)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 82.78 | 3.42 | 0.63 | 2.73 | 5.18 | 0.94 | 1.32 | 2.56 | 1.17 | 23.54 | 1.15 | 10.45 |
| Surya 0.16.7 | none | 79.66 | 2.51 | 0.73 | 2.96 | 5.56 | 0.76 | 0.46 | 5.81 | 1.12 | 16.36 | 0.24 | 3.18 |
| PP-DocLayoutV4 | 0.5 | 74.99 | 3.40 | 1.52 | 2.20 | 4.00 | 0.96 | 53.83 | 2.34 | 6.60 | 24.76 | 1.01 | 11.39 |
| PP-DocLayoutV3 | 0.5 | 70.49 | 4.64 | 4.58 | 2.66 | 3.52 | 0.70 | 0.38 | 4.50 | 0.71 | 17.64 | 0.76 | 14.45 |
| Docling heron | 0.6 | 65.87 | 3.26 | 2.14 | 2.24 | 2.99 | 0.98 | 75.42 | 7.87 | 4.46 | 13.78 | 0.38 | 3.20 |
| PP-DocLayout_plus-L | 0.5 | 60.11 | 2.63 | 2.63 | 1.91 | 8.59 | 1.26 | 77.34 | 24.93 | 7.45 | 36.25 | 0.82 | 12.88 |
| PP-DocLayout-L | 0.5 | 52.43 | 6.16 | 7.01 | 4.19 | 5.08 | 1.16 | 43.53 | 23.06 | 4.52 | 33.33 | 0.77 | 16.11 |
| DocLayout-YOLO | 0.2 | 33.41 | 3.12 | 2.12 | 3.11 | 8.85 | 1.60 | 168.79 | 2.67 | 15.02 | 73.21 | 1.90 | 9.46 |
| PP-DocLayout-M | 0.5 | 24.66 | 22.32 | 26.07 | 8.55 | 2.94 | 0.88 | 25.17 | 17.70 | 2.74 | 31.09 | 1.02 | 26.24 |
| PP-DocLayout-S | 0.5 | 23.92 | 16.73 | 32.21 | 3.21 | 6.35 | 1.52 | 21.36 | 10.80 | 3.46 | 36.19 | 0.82 | 30.58 |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 80.72 | 3.53 | 1.63 | 2.31 | 3.98 | 0.96 | 0.00 | 4.40 | 0.97 | 19.98 | 1.01 | 11.97 |

## OmniDocBench (1,651 pages; text lost in characters; numbers only)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 81.71 | 1.19 | 1.38 | 1.12 | 5.84 | 4.66 | 0.48 | 6.03 | 2.30 | 37.37 | 0.36 | 2.94 | 0.013 / 86.0 |
| PP-DocLayoutV4 | 0.5 | 72.62 | 1.40 | 1.64 | 1.04 | 2.56 | 3.21 | 47.37 | 6.59 | 4.72 | 32.10 | 0.27 | 3.57 | 0.008 / 90.4 |
| PP-DocLayoutV3 | 0.5 | 65.96 | 3.42 | 6.71 | 0.87 | 2.53 | 2.24 | 0.06 | 7.10 | 1.90 | 25.68 | 0.28 | 4.54 | 0.006 / 87.7 |
| Surya 0.16.7 | none | 49.49 | 11.33 | 3.70 | 15.51 | 9.22 | 9.27 | 7.03 | 17.07 | 4.48 | 66.32 | 0.14 | 2.73 | 0.046 / 70.1 |
| PP-DocLayout_plus-L | 0.5 | 46.94 | 3.67 | 5.10 | 2.55 | 4.27 | 5.39 | 127.74 | 24.09 | 5.87 | 42.76 | 0.26 | 4.27 | n/a |
| PP-DocLayout-L | 0.5 | 38.70 | 8.70 | 11.91 | 3.75 | 3.33 | 3.69 | 55.78 | 22.11 | 4.52 | 35.07 | 0.30 | 9.39 | n/a |
| Docling heron | 0.6 | 34.10 | 6.98 | 6.86 | 5.17 | 3.38 | 1.88 | 187.89 | 21.26 | 7.03 | 23.99 | 0.16 | 8.01 | n/a |
| DocLayout-YOLO | 0.2 | 26.17 | 3.46 | 2.16 | 5.92 | 8.71 | 6.36 | 241.07 | 4.12 | 12.65 | 59.24 | 1.20 | 2.87 | n/a |
| PP-DocLayout-M | 0.5 | 19.62 | 42.46 | 36.13 | 15.30 | 1.30 | 3.39 | 32.16 | 15.62 | 2.49 | 29.74 | 0.17 | 17.52 | n/a |
| PP-DocLayout-S | 0.5 | 14.54 | 34.42 | 38.91 | 9.58 | 1.81 | 1.88 | 14.84 | 11.49 | 1.56 | 36.71 | 0.20 | 25.34 | n/a |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 80.62 | 1.51 | 1.72 | 1.04 | 2.58 | 3.15 | 0.00 | 7.88 | 2.32 | 28.95 | 0.28 | 3.62 | 0.009 / 90.3 |

## OmniDocBench without the 170 docstructbench_* pages (1,481 pages)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 80.08 | 1.34 | 1.45 | 1.19 | 6.31 | 5.20 | 0.07 | 6.06 | 2.36 | 41.05 | 0.34 | 3.14 | 0.013 / 85.5 |
| PP-DocLayoutV4 | 0.5 | 71.64 | 1.57 | 1.72 | 1.11 | 2.77 | 3.58 | 34.03 | 6.66 | 3.80 | 33.69 | 0.26 | 3.82 | 0.008 / 90.0 |
| PP-DocLayoutV3 | 0.5 | 64.28 | 3.75 | 6.96 | 0.92 | 2.75 | 2.50 | 0.07 | 7.19 | 1.97 | 28.16 | 0.28 | 4.89 | 0.007 / 86.8 |
| Surya 0.16.7 | none | 47.06 | 12.67 | 3.85 | 16.43 | 9.79 | 10.13 | 7.77 | 17.11 | 4.63 | 72.11 | 0.14 | 2.90 | 0.047 / 70.5 |
| PP-DocLayout_plus-L | 0.5 | 44.63 | 4.09 | 5.35 | 2.72 | 4.61 | 6.01 | 87.31 | 24.09 | 5.00 | 45.17 | 0.25 | 4.58 | n/a |
| PP-DocLayout-L | 0.5 | 35.52 | 9.49 | 12.45 | 4.00 | 3.59 | 4.12 | 59.82 | 21.99 | 4.58 | 36.39 | 0.29 | 9.97 | n/a |
| Docling heron | 0.6 | 31.80 | 7.80 | 7.17 | 5.53 | 3.61 | 2.09 | 190.55 | 21.37 | 6.83 | 25.52 | 0.15 | 8.48 | n/a |
| DocLayout-YOLO | 0.2 | 23.77 | 3.89 | 2.26 | 6.32 | 9.40 | 6.95 | 256.79 | 4.09 | 13.03 | 63.20 | 1.21 | 3.09 | n/a |
| PP-DocLayout-M | 0.5 | 16.95 | 46.44 | 37.64 | 16.35 | 1.39 | 3.65 | 33.56 | 15.20 | 2.47 | 30.45 | 0.17 | 18.48 | n/a |
| PP-DocLayout-S | 0.5 | 12.90 | 37.65 | 40.31 | 10.20 | 1.94 | 2.09 | 14.65 | 11.21 | 1.48 | 37.47 | 0.20 | 26.43 | n/a |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 79.27 | 1.67 | 1.79 | 1.11 | 2.80 | 3.51 | 0.00 | 7.93 | 2.38 | 31.74 | 0.26 | 3.87 | 0.009 / 89.9 |

## Audit (pages looked at by hand; share of flags that are real translation problems)

| model | dataset | type | flags looked at | real | annotation error | measure artefact |
|---|---|---|---|---|---|---|
| DocLayout-YOLO | dln | cross_column_merge | 3 | 1 | 0 | 2 |
| DocLayout-YOLO | dln | duplicate | 3 | 3 | 0 | 0 |
| DocLayout-YOLO | dln | keep_as_text | 3 | 3 | 0 | 0 |
| DocLayout-YOLO | dln | missed | 3 | 2 | 1 | 0 |
| DocLayout-YOLO | dln | text_as_keep | 8 | 1 | 2 | 5 |
| DocLayout-YOLO | odb | cross_column_merge | 10 | 0 | 0 | 10 |
| DocLayout-YOLO | odb | duplicate | 8 | 8 | 0 | 0 |
| DocLayout-YOLO | odb | keep_as_text | 6 | 6 | 0 | 0 |
| DocLayout-YOLO | odb | missed | 4 | 3 | 0 | 1 |
| DocLayout-YOLO | odb | text_as_keep | 9 | 9 | 0 | 0 |
| Docling heron | dln | cross_column_merge | 7 | 1 | 0 | 6 |
| Docling heron | dln | duplicate | 28 | 28 | 0 | 0 |
| Docling heron | dln | keep_as_text | 3 | 1 | 2 | 0 |
| Docling heron | dln | missed | 4 | 3 | 0 | 1 |
| Docling heron | dln | text_as_keep | 8 | 3 | 5 | 0 |
| Docling heron | odb | cross_column_merge | 3 | 2 | 0 | 1 |
| Docling heron | odb | duplicate | 7 | 7 | 0 | 0 |
| Docling heron | odb | keep_as_text | 4 | 3 | 1 | 0 |
| Docling heron | odb | missed | 135 | 134 | 0 | 1 |
| Docling heron | odb | text_as_keep | 7 | 6 | 0 | 1 |
| MinerU (PP-DocLayoutV2) | dln | cross_column_merge | 3 | 0 | 0 | 3 |
| MinerU (PP-DocLayoutV2) | dln | duplicate | 13 | 13 | 0 | 0 |
| MinerU (PP-DocLayoutV2) | dln | keep_as_text | 3 | 0 | 1 | 2 |
| MinerU (PP-DocLayoutV2) | dln | missed | 12 | 4 | 0 | 8 |
| MinerU (PP-DocLayoutV2) | dln | text_as_keep | 25 | 23 | 2 | 0 |
| MinerU (PP-DocLayoutV2) | odb | cross_column_merge | 5 | 0 | 0 | 5 |
| MinerU (PP-DocLayoutV2) | odb | duplicate | 8 | 8 | 0 | 0 |
| MinerU (PP-DocLayoutV2) | odb | keep_as_text | 5 | 4 | 0 | 1 |
| MinerU (PP-DocLayoutV2) | odb | missed | 14 | 12 | 1 | 1 |
| MinerU (PP-DocLayoutV2) | odb | text_as_keep | 5 | 0 | 5 | 0 |
| PP-DocLayout-L | dln | cross_column_merge | 3 | 2 | 0 | 1 |
| PP-DocLayout-L | dln | duplicate | 3 | 3 | 0 | 0 |
| PP-DocLayout-L | dln | keep_as_text | 3 | 2 | 1 | 0 |
| PP-DocLayout-L | dln | missed | 7 | 2 | 0 | 5 |
| PP-DocLayout-L | dln | text_as_keep | 8 | 3 | 5 | 0 |
| PP-DocLayout-L | odb | cross_column_merge | 6 | 1 | 0 | 5 |
| PP-DocLayout-L | odb | duplicate | 3 | 3 | 0 | 0 |
| PP-DocLayout-L | odb | keep_as_text | 3 | 3 | 0 | 0 |
| PP-DocLayout-L | odb | missed | 4 | 4 | 0 | 0 |
| PP-DocLayout-L | odb | text_as_keep | 6 | 4 | 2 | 0 |
| PP-DocLayout-M | dln | cross_column_merge | 3 | 1 | 0 | 2 |
| PP-DocLayout-M | dln | duplicate | 4 | 4 | 0 | 0 |
| PP-DocLayout-M | dln | keep_as_text | 4 | 3 | 0 | 1 |
| PP-DocLayout-M | dln | missed | 13 | 13 | 0 | 0 |
| PP-DocLayout-M | dln | text_as_keep | 40 | 32 | 0 | 8 |
| PP-DocLayout-M | odb | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout-M | odb | duplicate | 6 | 6 | 0 | 0 |
| PP-DocLayout-M | odb | keep_as_text | 3 | 2 | 1 | 0 |
| PP-DocLayout-M | odb | missed | 4 | 4 | 0 | 0 |
| PP-DocLayout-M | odb | text_as_keep | 61 | 54 | 7 | 0 |
| PP-DocLayout_plus-L | dln | cross_column_merge | 9 | 1 | 0 | 8 |
| PP-DocLayout_plus-L | dln | duplicate | 7 | 7 | 0 | 0 |
| PP-DocLayout_plus-L | dln | keep_as_text | 5 | 5 | 0 | 0 |
| PP-DocLayout_plus-L | dln | missed | 5 | 5 | 0 | 0 |
| PP-DocLayout_plus-L | dln | text_as_keep | 31 | 31 | 0 | 0 |
| PP-DocLayout_plus-L | odb | cross_column_merge | 6 | 0 | 0 | 6 |
| PP-DocLayout_plus-L | odb | duplicate | 6 | 6 | 0 | 0 |
| PP-DocLayout_plus-L | odb | keep_as_text | 57 | 57 | 0 | 0 |
| PP-DocLayout_plus-L | odb | missed | 4 | 2 | 0 | 2 |
| PP-DocLayout_plus-L | odb | text_as_keep | 5 | 3 | 2 | 0 |
| PP-DocLayout-S | dln | cross_column_merge | 3 | 2 | 0 | 1 |
| PP-DocLayout-S | dln | duplicate | 3 | 3 | 0 | 0 |
| PP-DocLayout-S | dln | keep_as_text | 4 | 4 | 0 | 0 |
| PP-DocLayout-S | dln | missed | 16 | 16 | 0 | 0 |
| PP-DocLayout-S | dln | text_as_keep | 5 | 3 | 2 | 0 |
| PP-DocLayout-S | odb | cross_column_merge | 3 | 3 | 0 | 0 |
| PP-DocLayout-S | odb | duplicate | 7 | 7 | 0 | 0 |
| PP-DocLayout-S | odb | keep_as_text | 4 | 4 | 0 | 0 |
| PP-DocLayout-S | odb | missed | 8 | 8 | 0 | 0 |
| PP-DocLayout-S | odb | text_as_keep | 32 | 30 | 2 | 0 |
| PP-DocLayoutV3 | dln | cross_column_merge | 5 | 0 | 0 | 5 |
| PP-DocLayoutV3 | dln | duplicate | 3 | 1 | 0 | 2 |
| PP-DocLayoutV3 | dln | keep_as_text | 3 | 2 | 0 | 1 |
| PP-DocLayoutV3 | dln | missed | 4 | 4 | 0 | 0 |
| PP-DocLayoutV3 | dln | text_as_keep | 8 | 3 | 5 | 0 |
| PP-DocLayoutV3 | odb | cross_column_merge | 3 | 0 | 0 | 3 |
| PP-DocLayoutV3 | odb | duplicate | 1 | 1 | 0 | 0 |
| PP-DocLayoutV3 | odb | keep_as_text | 7 | 5 | 2 | 0 |
| PP-DocLayoutV3 | odb | missed | 3 | 3 | 0 | 0 |
| PP-DocLayoutV3 | odb | text_as_keep | 8 | 3 | 5 | 0 |
| PP-DocLayoutV4 | dln | cross_column_merge | 4 | 2 | 0 | 2 |
| PP-DocLayoutV4 | dln | duplicate | 6 | 6 | 0 | 0 |
| PP-DocLayoutV4 | dln | keep_as_text | 3 | 2 | 0 | 1 |
| PP-DocLayoutV4 | dln | missed | 4 | 2 | 2 | 0 |
| PP-DocLayoutV4 | dln | text_as_keep | 8 | 5 | 3 | 0 |
| PP-DocLayoutV4 | odb | cross_column_merge | 7 | 1 | 0 | 6 |
| PP-DocLayoutV4 | odb | duplicate | 8 | 8 | 0 | 0 |
| PP-DocLayoutV4 | odb | keep_as_text | 5 | 4 | 1 | 0 |
| PP-DocLayoutV4 | odb | missed | 5 | 1 | 0 | 4 |
| PP-DocLayoutV4 | odb | text_as_keep | 8 | 0 | 8 | 0 |
| Surya 0.16.7 | dln | cross_column_merge | 7 | 0 | 0 | 7 |
| Surya 0.16.7 | dln | duplicate | 3 | 3 | 0 | 0 |
| Surya 0.16.7 | dln | keep_as_text | 3 | 3 | 0 | 0 |
| Surya 0.16.7 | dln | missed | 3 | 0 | 0 | 3 |
| Surya 0.16.7 | dln | text_as_keep | 3 | 2 | 1 | 0 |
| Surya 0.16.7 | odb | cross_column_merge | 3 | 3 | 0 | 0 |
| Surya 0.16.7 | odb | duplicate | 6 | 6 | 0 | 0 |
| Surya 0.16.7 | odb | keep_as_text | 5 | 5 | 0 | 0 |
| Surya 0.16.7 | odb | missed | 4 | 3 | 0 | 1 |
| Surya 0.16.7 | odb | text_as_keep | 5 | 4 | 1 | 0 |

Ready page: no missed text block, no text taken as a picture/table/formula, no table/formula/picture taken as text,
no cross-column merge, no duplicate text box (PROTOCOL_translation.md). Ground truth scored as a model: DocLayNet
99.92 %, OmniDocBench 99.27 % ready (the rest are the annotation's own overlapping boxes).
