### ICDAR-2023 DocLayNet competition set (498 pages; CDLA-Permissive-1.0)

498 pages.

| model | mAP | AP50 | F1 | translation-ready % | text lost % | missed % | cross-column merges / 100 pages | tables, formulas, pictures sent to translation % |
|---|---|---|---|---|---|---|---|---|
| Docling layout heron | 56.23 | 79.3 | 79.8 | 81.73 | 1.38 | 4.94 | 0.0 | 3.1 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 30.94 | 46.81 | 62.75 | 79.52 | 3.46 | 0.96 | 0.0 | 8.89 |
| PP-DocLayoutV4 | 32.87 | 53.1 | 64.29 | 75.9 | 3.42 | 3.34 | 0.0 | 6.51 |
| DocLayout-YOLO (DocStructBench) | 32.98 | 45.16 | 63.41 | 70.48 | 4.17 | 3.76 | 0.0 | 13.24 |
| PP-DocLayout_plus-L | 26.88 | 47.24 | 59.63 | 69.68 | 3.75 | 4.06 | 0.0 | 11.58 |
| Surya layout (surya-ocr 0.16.7) | 30.84 | 46.69 | 77.89 | 69.48 | 1.98 | 3.92 | 0.0 | 6.31 |
| PP-DocLayoutV3 | 33.4 | 48.74 | 63.26 | 64.06 | 5.34 | 6.01 | 0.0 | 4.55 |
| PP-DocLayout-L | 24.97 | 43.13 | 56.86 | 61.04 | 8.2 | 10.3 | 0.2 | 5.17 |
| PP-DocLayout-M | 19.13 | 32.64 | 44.47 | 15.26 | 30.85 | 26.38 | 3.01 | 1.45 |
| PP-DocLayout-S | 18.37 | 32.67 | 46.4 | 10.24 | 23.41 | 40.24 | 0.8 | 4.86 |

### WikiStruct v0, clean (Wikipedia in 10 languages, exact labels)

415 pages.

| model | mAP | AP50 | F1 | translation-ready % | text lost % | missed % | cross-column merges / 100 pages | tables, formulas, pictures sent to translation % |
|---|---|---|---|---|---|---|---|---|
| DocLayout-YOLO (DocStructBench) | 46.34 | 63.56 | 73.01 | 94.22 | 0.27 | 0.42 | 0.0 | 1.32 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 48.13 | 68.39 | 69.07 | 92.29 | 0.47 | 0.34 | 0.0 | 1.58 |
| PP-DocLayout_plus-L | 51.08 | 77.57 | 67.28 | 91.33 | 0.75 | 2.9 | 0.0 | 0.26 |
| PP-DocLayoutV4 | 51.17 | 74.54 | 70.18 | 90.6 | 0.61 | 3.8 | 0.0 | 0.79 |
| Docling layout heron | 62.67 | 91.8 | 91.44 | 88.67 | 0.4 | 1.08 | 0.0 | 1.05 |
| Surya layout (surya-ocr 0.16.7) | 41.17 | 61.16 | 82.95 | 84.1 | 0.8 | 0.47 | 0.72 | 5.79 |
| PP-DocLayout-L | 50.34 | 77.11 | 67.06 | 79.76 | 3.29 | 8.03 | 0.72 | 0.53 |
| PP-DocLayoutV3 | 47.17 | 66.33 | 68.79 | 71.57 | 1.96 | 7.63 | 0.0 | 1.05 |
| PP-DocLayout-M | 42.57 | 67.93 | 61.55 | 34.46 | 7.61 | 16.31 | 0.24 | 1.05 |
| PP-DocLayout-S | 38.43 | 60.39 | 58.68 | 20.72 | 9.46 | 28.91 | 0.24 | 2.89 |

Translation-ready pages by language (%):

| model | ar (33) | de (49) | en (51) | es (52) | fr (38) | hi (26) | ja (34) | ko (49) | ru (44) | zh (39) |
|---|---|---|---|---|---|---|---|---|---|---|
| DocLayout-YOLO (DocStructBench) | 72.7 | 95.9 | 100.0 | 94.2 | 100.0 | 100.0 | 97.1 | 91.8 | 90.9 | 97.4 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 81.8 | 95.9 | 98.0 | 90.4 | 97.4 | 92.3 | 91.2 | 91.8 | 93.2 | 87.2 |
| PP-DocLayout_plus-L | 69.7 | 95.9 | 98.0 | 90.4 | 100.0 | 100.0 | 97.1 | 81.6 | 93.2 | 87.2 |
| PP-DocLayoutV4 | 51.5 | 95.9 | 98.0 | 94.2 | 100.0 | 92.3 | 97.1 | 89.8 | 93.2 | 84.6 |
| Docling layout heron | 69.7 | 93.9 | 94.1 | 92.3 | 84.2 | 92.3 | 94.1 | 87.8 | 90.9 | 82.1 |
| Surya layout (surya-ocr 0.16.7) | 72.7 | 87.8 | 92.2 | 86.5 | 86.8 | 88.5 | 85.3 | 65.3 | 93.2 | 82.1 |
| PP-DocLayout-L | 42.4 | 83.7 | 86.3 | 80.8 | 97.4 | 84.6 | 88.2 | 73.5 | 79.5 | 76.9 |
| PP-DocLayoutV3 | 30.3 | 77.6 | 84.3 | 73.1 | 89.5 | 69.2 | 79.4 | 73.5 | 68.2 | 59.0 |
| PP-DocLayout-M | 6.1 | 36.7 | 31.4 | 44.2 | 42.1 | 38.5 | 29.4 | 44.9 | 27.3 | 35.9 |
| PP-DocLayout-S | 9.1 | 20.4 | 19.6 | 32.7 | 23.7 | 38.5 | 11.8 | 18.4 | 20.5 | 12.8 |

### WikiStruct v0, scan copy

415 pages.

| model | mAP | AP50 | F1 | translation-ready % | text lost % | missed % | cross-column merges / 100 pages | tables, formulas, pictures sent to translation % |
|---|---|---|---|---|---|---|---|---|
| DocLayout-YOLO (DocStructBench) | 45.06 | 63.16 | 72.48 | 92.29 | 0.74 | 1.62 | 0.0 | 1.58 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 47.93 | 66.59 | 68.29 | 91.81 | 0.38 | 0.33 | 0.0 | 2.63 |
| PP-DocLayout_plus-L | 47.0 | 78.33 | 68.17 | 89.64 | 0.58 | 2.09 | 0.0 | 2.63 |
| PP-DocLayoutV4 | 50.88 | 73.33 | 69.89 | 89.16 | 0.71 | 3.26 | 0.0 | 0.53 |
| Docling layout heron | 64.18 | 92.21 | 87.55 | 88.67 | 0.37 | 1.25 | 0.0 | 2.37 |
| Surya layout (surya-ocr 0.16.7) | 36.05 | 57.19 | 81.63 | 83.13 | 0.89 | 0.25 | 1.2 | 9.21 |
| PP-DocLayout-L | 45.9 | 76.99 | 67.0 | 79.76 | 3.18 | 6.64 | 0.96 | 2.11 |
| PP-DocLayoutV3 | 46.49 | 64.96 | 68.94 | 68.92 | 2.17 | 8.17 | 0.0 | 0.53 |
| PP-DocLayout-M | 35.88 | 62.08 | 56.36 | 22.41 | 19.45 | 21.21 | 0.48 | 0.26 |
| PP-DocLayout-S | 35.64 | 59.25 | 57.06 | 17.11 | 12.38 | 29.55 | 0.48 | 4.47 |

Translation-ready pages by language (%):

| model | ar (33) | de (49) | en (51) | es (52) | fr (38) | hi (26) | ja (34) | ko (49) | ru (44) | zh (39) |
|---|---|---|---|---|---|---|---|---|---|---|
| DocLayout-YOLO (DocStructBench) | 69.7 | 85.7 | 100.0 | 90.4 | 100.0 | 96.2 | 100.0 | 95.9 | 93.2 | 89.7 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 78.8 | 89.8 | 94.1 | 96.2 | 94.7 | 100.0 | 97.1 | 91.8 | 88.6 | 87.2 |
| PP-DocLayout_plus-L | 69.7 | 89.8 | 94.1 | 92.3 | 97.4 | 96.2 | 94.1 | 91.8 | 93.2 | 74.4 |
| PP-DocLayoutV4 | 51.5 | 89.8 | 100.0 | 92.3 | 94.7 | 88.5 | 97.1 | 89.8 | 93.2 | 84.6 |
| Docling layout heron | 66.7 | 87.8 | 86.3 | 96.2 | 89.5 | 100.0 | 91.2 | 85.7 | 95.5 | 87.2 |
| Surya layout (surya-ocr 0.16.7) | 75.8 | 89.8 | 94.1 | 88.5 | 86.8 | 92.3 | 85.3 | 65.3 | 88.6 | 64.1 |
| PP-DocLayout-L | 39.4 | 81.6 | 88.2 | 78.8 | 94.7 | 88.5 | 82.4 | 71.4 | 90.9 | 76.9 |
| PP-DocLayoutV3 | 18.2 | 79.6 | 76.5 | 78.8 | 81.6 | 61.5 | 64.7 | 69.4 | 77.3 | 61.5 |
| PP-DocLayout-M | 6.1 | 30.6 | 27.5 | 36.5 | 18.4 | 30.8 | 14.7 | 18.4 | 11.4 | 23.1 |
| PP-DocLayout-S | 3.0 | 16.3 | 9.8 | 26.9 | 23.7 | 30.8 | 8.8 | 18.4 | 20.5 | 12.8 |

### WikiStruct v0, photo copy

415 pages.

| model | mAP | AP50 | F1 | translation-ready % | text lost % | missed % | cross-column merges / 100 pages | tables, formulas, pictures sent to translation % |
|---|---|---|---|---|---|---|---|---|
| DocLayout-YOLO (DocStructBench) | 44.67 | 63.25 | 72.2 | 90.6 | 0.53 | 0.94 | 0.0 | 1.58 |
| PP-DocLayoutV4 | 52.52 | 74.56 | 69.95 | 90.12 | 0.44 | 2.18 | 0.0 | 0.79 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 48.0 | 65.74 | 67.85 | 87.47 | 0.61 | 0.83 | 0.0 | 2.11 |
| PP-DocLayout_plus-L | 45.66 | 78.35 | 68.32 | 86.75 | 0.91 | 2.6 | 0.0 | 0.26 |
| Docling layout heron | 63.76 | 91.41 | 87.4 | 85.54 | 0.42 | 1.11 | 0.0 | 1.58 |
| Surya layout (surya-ocr 0.16.7) | 26.05 | 46.04 | 76.09 | 82.41 | 0.88 | 0.53 | 0.0 | 10.79 |
| PP-DocLayout-L | 44.66 | 77.7 | 67.5 | 80.96 | 2.84 | 9.14 | 0.72 | 0.0 |
| PP-DocLayoutV3 | 47.76 | 65.01 | 68.77 | 69.16 | 2.28 | 8.72 | 0.0 | 0.79 |
| PP-DocLayout-S | 29.09 | 50.91 | 47.65 | 11.33 | 23.71 | 44.24 | 0.24 | 2.11 |
| PP-DocLayout-M | 26.88 | 47.87 | 38.74 | 11.33 | 42.18 | 32.57 | 0.24 | 0.53 |

Translation-ready pages by language (%):

| model | ar (33) | de (49) | en (51) | es (52) | fr (38) | hi (26) | ja (34) | ko (49) | ru (44) | zh (39) |
|---|---|---|---|---|---|---|---|---|---|---|
| DocLayout-YOLO (DocStructBench) | 66.7 | 89.8 | 100.0 | 94.2 | 97.4 | 96.2 | 97.1 | 89.8 | 88.6 | 82.1 |
| PP-DocLayoutV4 | 57.6 | 93.9 | 98.0 | 92.3 | 97.4 | 92.3 | 100.0 | 87.8 | 90.9 | 84.6 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | 75.8 | 87.8 | 96.1 | 88.5 | 86.8 | 92.3 | 97.1 | 85.7 | 86.4 | 76.9 |
| PP-DocLayout_plus-L | 72.7 | 89.8 | 92.2 | 92.3 | 86.8 | 84.6 | 94.1 | 87.8 | 88.6 | 71.8 |
| Docling layout heron | 75.8 | 83.7 | 88.2 | 90.4 | 86.8 | 100.0 | 85.3 | 81.6 | 86.4 | 79.5 |
| Surya layout (surya-ocr 0.16.7) | 75.8 | 81.6 | 90.2 | 84.6 | 89.5 | 92.3 | 79.4 | 81.6 | 84.1 | 64.1 |
| PP-DocLayout-L | 45.5 | 89.8 | 84.3 | 86.5 | 89.5 | 80.8 | 94.1 | 79.6 | 81.8 | 69.2 |
| PP-DocLayoutV3 | 27.3 | 73.5 | 74.5 | 65.4 | 84.2 | 65.4 | 82.4 | 75.5 | 77.3 | 56.4 |
| PP-DocLayout-S | 3.0 | 16.3 | 5.9 | 9.6 | 13.2 | 11.5 | 8.8 | 12.2 | 15.9 | 15.4 |
| PP-DocLayout-M | 12.1 | 14.3 | 7.8 | 23.1 | 23.7 | 15.4 | 2.9 | 6.1 | 6.8 | 0.0 |

Change from the clean pages, scan copy (points):

| model | mAP | translation-ready |
|---|---|---|
| PP-DocLayout-S | -2.79 | -3.61 |
| PP-DocLayout-M | -6.69 | -12.05 |
| PP-DocLayout-L | -4.44 | +0.0 |
| PP-DocLayout_plus-L | -4.08 | -1.69 |
| PP-DocLayoutV3 | -0.68 | -2.65 |
| PP-DocLayoutV4 | -0.29 | -1.44 |
| DocLayout-YOLO (DocStructBench) | -1.28 | -1.93 |
| Docling layout heron | +1.51 | +0.0 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | -0.2 | -0.48 |
| Surya layout (surya-ocr 0.16.7) | -5.12 | -0.97 |

Change from the clean pages, photo copy (points):

| model | mAP | translation-ready |
|---|---|---|
| PP-DocLayout-S | -9.34 | -9.39 |
| PP-DocLayout-M | -15.69 | -23.13 |
| PP-DocLayout-L | -5.68 | +1.2 |
| PP-DocLayout_plus-L | -5.42 | -4.58 |
| PP-DocLayoutV3 | +0.59 | -2.41 |
| PP-DocLayoutV4 | +1.35 | -0.48 |
| DocLayout-YOLO (DocStructBench) | -1.67 | -3.62 |
| Docling layout heron | +1.09 | -3.13 |
| MinerU layout (PP-DocLayoutV2, MinerU 4.0.12 pipeline) | -0.13 | -4.82 |
| Surya layout (surya-ocr 0.16.7) | -15.12 | -1.69 |
