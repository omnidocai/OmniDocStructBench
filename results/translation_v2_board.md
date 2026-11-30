# OmniDocStructBench translation track (v2: v1 plus one common de-duplication for every model, decided after the v1 results) - draft, not for publication before the owner's review

## DocLayNet v1.2 test (4,999 pages; text lost by area)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 83.06 | 3.42 | 0.63 | 2.73 | 5.18 | 0.94 | 0.00 | 2.56 | 1.17 | 23.54 | 1.15 | 10.45 |
| Docling heron | 0.6 | 82.46 | 3.26 | 2.14 | 2.24 | 2.99 | 0.92 | 0.00 | 7.89 | 0.73 | 13.10 | 0.41 | 3.20 |
| PP-DocLayoutV4 | 0.5 | 81.36 | 3.40 | 1.52 | 2.20 | 4.00 | 0.96 | 0.00 | 2.41 | 1.71 | 24.52 | 1.01 | 11.39 |
| Surya 0.16.7 | none | 79.80 | 2.51 | 0.73 | 2.96 | 5.56 | 0.76 | 0.00 | 5.81 | 1.10 | 16.34 | 0.24 | 3.18 |
| PP-DocLayout_plus-L | 0.5 | 75.24 | 2.63 | 2.63 | 1.91 | 8.59 | 1.20 | 0.00 | 24.97 | 0.53 | 35.05 | 0.90 | 12.88 |
| DocLayout-YOLO | 0.2 | 73.73 | 3.12 | 2.12 | 3.11 | 8.85 | 1.38 | 0.00 | 2.81 | 0.58 | 64.01 | 2.36 | 9.46 |
| PP-DocLayoutV3 | 0.5 | 70.55 | 4.64 | 4.58 | 2.66 | 3.52 | 0.70 | 0.00 | 4.50 | 0.70 | 17.64 | 0.76 | 14.45 |
| PP-DocLayout-L | 0.5 | 68.55 | 6.16 | 7.01 | 4.19 | 5.08 | 1.04 | 0.00 | 23.10 | 0.72 | 31.23 | 0.82 | 16.11 |
| PP-DocLayout-M | 0.5 | 28.97 | 22.32 | 26.09 | 8.55 | 2.94 | 0.86 | 0.00 | 17.77 | 0.45 | 30.11 | 1.03 | 26.24 |
| PP-DocLayout-S | 0.5 | 27.45 | 16.74 | 32.22 | 3.21 | 6.35 | 1.40 | 0.00 | 10.93 | 0.69 | 34.01 | 0.83 | 30.58 |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 80.72 | 3.53 | 1.63 | 2.31 | 3.98 | 0.96 | 0.00 | 4.40 | 0.97 | 19.98 | 1.01 | 11.97 |

## OmniDocBench (1,651 pages; text lost in characters; numbers only)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 81.89 | 1.19 | 1.38 | 1.12 | 5.84 | 4.66 | 0.00 | 6.03 | 2.29 | 37.37 | 0.36 | 2.94 | 0.013 / 86.0 |
| PP-DocLayoutV4 | 0.5 | 81.41 | 1.40 | 1.64 | 1.04 | 2.56 | 3.21 | 0.00 | 6.67 | 2.66 | 31.74 | 0.28 | 3.57 | 0.008 / 90.4 |
| DocLayout-YOLO | 0.2 | 72.02 | 3.46 | 2.16 | 5.92 | 8.71 | 5.75 | 0.00 | 4.19 | 1.65 | 51.42 | 1.37 | 2.87 | n/a |
| PP-DocLayoutV3 | 0.5 | 65.96 | 3.42 | 6.71 | 0.87 | 2.53 | 2.24 | 0.00 | 7.10 | 1.89 | 25.68 | 0.28 | 4.54 | 0.006 / 87.7 |
| PP-DocLayout_plus-L | 0.5 | 65.48 | 3.67 | 5.11 | 2.55 | 4.27 | 5.21 | 0.00 | 24.12 | 1.45 | 40.16 | 0.28 | 4.27 | n/a |
| Docling heron | 0.6 | 59.24 | 6.98 | 6.86 | 5.17 | 3.38 | 1.76 | 0.00 | 21.30 | 1.70 | 22.71 | 0.21 | 8.01 | n/a |
| PP-DocLayout-L | 0.5 | 51.97 | 8.70 | 11.91 | 3.75 | 3.33 | 3.33 | 0.00 | 22.15 | 1.27 | 32.95 | 0.34 | 9.39 | n/a |
| Surya 0.16.7 | none | 51.00 | 11.33 | 3.71 | 15.51 | 9.22 | 8.48 | 0.00 | 17.08 | 3.81 | 65.66 | 0.14 | 2.73 | 0.047 / 70.1 |
| PP-DocLayout-M | 0.5 | 24.77 | 42.46 | 36.13 | 15.30 | 1.30 | 3.33 | 0.00 | 15.67 | 0.74 | 27.98 | 0.19 | 17.52 | n/a |
| PP-DocLayout-S | 0.5 | 16.05 | 34.45 | 38.93 | 9.58 | 1.81 | 1.88 | 0.00 | 11.52 | 0.59 | 35.98 | 0.20 | 25.34 | n/a |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 80.62 | 1.51 | 1.72 | 1.04 | 2.58 | 3.15 | 0.00 | 7.88 | 2.32 | 28.95 | 0.28 | 3.62 | 0.009 / 90.3 |

## OmniDocBench without the 170 docstructbench_* pages (1,481 pages)

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MinerU (PP-DocLayoutV2) | MinerU's per-class | 80.15 | 1.34 | 1.45 | 1.19 | 6.31 | 5.20 | 0.00 | 6.06 | 2.36 | 41.05 | 0.34 | 3.14 | 0.013 / 85.5 |
| PP-DocLayoutV4 | 0.5 | 79.81 | 1.57 | 1.72 | 1.11 | 2.77 | 3.58 | 0.00 | 6.73 | 2.74 | 33.29 | 0.26 | 3.82 | 0.008 / 90.0 |
| DocLayout-YOLO | 0.2 | 69.62 | 3.89 | 2.27 | 6.32 | 9.40 | 6.28 | 0.00 | 4.15 | 1.73 | 54.63 | 1.37 | 3.09 | n/a |
| PP-DocLayoutV3 | 0.5 | 64.28 | 3.75 | 6.97 | 0.92 | 2.75 | 2.50 | 0.00 | 7.19 | 1.96 | 28.16 | 0.28 | 4.89 | 0.007 / 86.8 |
| PP-DocLayout_plus-L | 0.5 | 62.86 | 4.10 | 5.36 | 2.72 | 4.61 | 5.81 | 0.00 | 24.11 | 1.51 | 42.27 | 0.28 | 4.58 | n/a |
| Docling heron | 0.6 | 56.38 | 7.80 | 7.17 | 5.53 | 3.61 | 1.96 | 0.00 | 21.42 | 1.77 | 24.24 | 0.21 | 8.48 | n/a |
| PP-DocLayout-L | 0.5 | 48.95 | 9.49 | 12.45 | 4.00 | 3.59 | 3.71 | 0.00 | 22.03 | 1.32 | 34.10 | 0.34 | 9.97 | n/a |
| Surya 0.16.7 | none | 48.68 | 12.67 | 3.86 | 16.43 | 9.79 | 9.25 | 0.00 | 17.11 | 3.91 | 71.37 | 0.14 | 2.90 | 0.047 / 70.5 |
| PP-DocLayout-M | 0.5 | 21.88 | 46.44 | 37.64 | 16.35 | 1.39 | 3.58 | 0.00 | 15.25 | 0.76 | 28.70 | 0.18 | 18.48 | n/a |
| PP-DocLayout-S | 0.5 | 14.04 | 37.68 | 40.33 | 10.20 | 1.94 | 2.09 | 0.00 | 11.24 | 0.58 | 36.80 | 0.21 | 26.43 | n/a |

Service row, not ranked with the bare models above (our V4 with the service's own post-processing,
apply_v4_service_post.py; the other projects' pipeline post-processing was not run):

| model | threshold | ready pages % | text lost % | missed % | text as picture/table % | table/formula/picture as text % | cross-column merges /100 p | duplicates /100 p | clipped % | split % | paragraphs merged /100 p | body as header/footer % | table/figure missed % | reading order: disagreeing pairs / pages in order % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PP-DocLayoutV4, our service | 0.5 | 79.27 | 1.67 | 1.79 | 1.11 | 2.80 | 3.51 | 0.00 | 7.93 | 2.38 | 31.74 | 0.26 | 3.87 | 0.009 / 89.9 |

Ready page: no missed text block, no text taken as a picture/table/formula, no table/formula/picture taken as text,
no cross-column merge, no duplicate text box (PROTOCOL_translation.md). Ground truth scored as a model: DocLayNet
99.92 %, OmniDocBench 99.27 % ready (the rest are the annotation's own overlapping boxes).
