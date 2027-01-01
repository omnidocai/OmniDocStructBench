# Large-PDF Scale Structural Corpus & Provider Limit Audit (`2027-01-01`)

A reproducible, Apache-2.0 benchmark module measuring **single-pass ingestion eligibility** and **structural complexity** on ten unmodified public PDFs ranging from **1.53 MB to 403.74 MB** and **76 to 5,364 pages**.

> **Disclosure & methodology.** Maintained by the OmniDoc engineering team. Every PDF in this corpus is an unmodified public document hosted by a third-party institution (NIST, IRS, GNU, arXiv, FRASER / Federal Reserve, PostgreSQL, Pro Git, Intel, IPCC) and referenced only by URL and SHA-256 digest (no third-party PDFs are redistributed here). We use third-party `PyMuPDF` (`fitz 1.28.0`) strictly as a neutral, pip-installable corpus profiler so any independent reviewer can reproduce every byte count, character count, scanned-page count, and link count in one command. (OmniDoc's production web and desktop products use OmniDoc's own native PDF engine rather than PyMuPDF.)
>
> **Scope boundary.** This module evaluates **documented hard ingestion limits without manual PDF splitting** and **document structural density** — it does **not** score translation prose fluency. Layout translation-readiness across 10 open layout models is scored separately in the [root OmniDocStructBench leaderboard](../README.md). Every provider's limits come strictly from its own official documentation, and the corpus intentionally includes two documents (`postgresql_17_a4` at 3,120 pages and `intel_sdm_combined` at 5,364 pages) where **OmniDoc Web itself fails its published 3,000-page ceiling** (requiring OmniDoc Desktop or a self-hosted CLI).

## 1. Corpus Structural Profile (`PyMuPDF 1.28.0`, verified `2027-01-01`)

HuggingFace Dataset Mirror (interactive Parquet table): [omnidoc/OmniDocStructBench-LargePDF](https://huggingface.co/datasets/omnidoc/OmniDocStructBench-LargePDF)

Full machine-readable measurements and SHA-256 checksums: [corpus_manifest.json](corpus_manifest.json) · [results/corpus_profile.json](results/corpus_profile.json).

| Document ID | Publisher / License | Size (MB) | Pages | Extracted Chars | Scanned / Full-Page Raster | Multi-Col Pages (est.) | PDF Links | TOC Entries | `PyMuPDF` Parse (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `nist_sp800_63_3` | NIST (U.S. Public Domain) | 1.53 | 76 | 152,105 | 0 | 0 | 175 | 46 | 0.33 |
| `irs_pub17` | U.S. IRS (Public Domain) | 2.95 | 142 | 973,526 | 0 | 135 | 2,958 | 122 | 1.73 |
| `gcc_manual` | GNU / FSF (GFDL) | 3.23 | 1,269 | 3,296,722 | 0 | 25 | 9,133 | 456 | 5.92 |
| `arxiv_2303_18223` | arXiv (Zhao et al.) | 5.58 | 144 | 860,122 | 0 | 95 | 2,911 | 115 | 1.21 |
| `fraser_fed_ar_1914` | St. Louis Fed FRASER (Public Domain) | 6.67 | 216 | 868,374 | **216** | 11 | 0 | 0 | 0.95 |
| `postgresql_17_a4` | PostgreSQL (PostgreSQL License) | 14.86 | **3,120** | 7,394,962 | 0 | 31 | 18,613 | 3,983 | 10.51 |
| `progit_2e` | Pro Git v2.1.440 (CC BY-NC-SA 3.0) | 17.96 | 501 | 881,632 | 1 | 0 | 951 | 123 | 1.01 |
| `intel_sdm_combined` | Intel Corp. (public vendor PDF) | 25.43 | **5,364** | 13,214,773 | 0 | 580 | 25,647 | 4,106 | 24.55 |
| `arxiv_2104_13478` | arXiv (Bronstein et al.) | **43.00** | 160 | 366,368 | 0 | 1 | 1,067 | 30 | 0.66 |
| `ipcc_ar6_wgi_full` | UN IPCC AR6 WG1 Full Report | **403.74** | **2,409** | 13,589,079 | 2 | **1,939** | 25,485 | 742 | 104.44 |

## 2. Single-Pass Ingestion Eligibility (Published Primary-Doc Limits)

Generated deterministically by `python large_pdf/check_limits.py` from [provider_limits.json](provider_limits.json). Full failure reasons per cell: [results/eligibility_matrix.md](results/eligibility_matrix.md) · [results/eligibility_matrix.json](results/eligibility_matrix.json).

| Provider / Tool | Deployment | Published Hard Caps | Bilingual PDF | Corpus PASS (Single Pass) | Primary Documentation |
|---|---|---|---|---:|---|
| AcademicTranslate (Free) | Cloud web | 30 pages / month | Interleaved PDF | **0 / 10** | [academictranslate.com](https://academictranslate.com/layout-preserving-pdf-translation.html) |
| Doc2X (Free) | Cloud web | 20 MB · ~100 pages / month | Side-by-side reader | **1 / 10** *(only 76 p NIST)* | [doc2x.com/pdf-translator](https://doc2x.com/pdf-translator) |
| Belin Doc (Free Account) | Cloud web | 100 MB · 500 pages / month | Yes | **5 / 10** *(fails >500 p)* | [belindoc.com](https://belindoc.com/tools/free-pdf-translator) |
| Doc2X (Large PDF Paid Tier) | Cloud web | Up to 700 pages / file (paid credits/Pro) | Side-by-side reader | **6 / 10** *(fails 1,269–5,364 p)* | [doc2x.com/pdf-translator](https://doc2x.com/pdf-translator) |
| DeepL Web (Free) | Cloud web | 5 MB · 100,000 chars | No | **0 / 10** | [support.deepl.com](https://support.deepl.com/hc/en-us/articles/360020582359-File-formats-and-limits) |
| Google Cloud Translation v3 | Cloud API | 20 MB · 300 p native · 20 p scanned | No | **3 / 10** | [docs.cloud.google.com](https://docs.cloud.google.com/translate/docs/advanced/translate-documents) |
| Azure AI Translator (Sync) | Cloud API | 10 MB | No | **5 / 10** | [learn.microsoft.com](https://learn.microsoft.com/en-us/azure/ai-services/translator/service-limits) |
| DeepL API Pro | Cloud API | 100 MB · 5,000,000 chars | No | **7 / 10** | [support.deepl.com](https://support.deepl.com/hc/en-us/articles/360020582359-File-formats-and-limits) |
| Azure AI Translator (Async Blob) | Cloud API | 40 MB / file (250 MB / batch) | No | **8 / 10** | [learn.microsoft.com](https://learn.microsoft.com/en-us/azure/ai-services/translator/service-limits) |
| **OmniDoc (Web / REST API)** | Cloud web + API ($0 Free / $4.99 packs / $6.99 Pro) | **500 MB · 3,000 p** (built-in OCR · PP-DocLayoutV4 90.43% #1) | **Yes (Side-by-Side + Clean Translated-Only)** | **8 / 10** *(fails 3,120 p & 5,364 p)* | [omnidoc.top/translate-large-pdf/](https://omnidoc.top/translate-large-pdf/) · [Pricing & Quotas](https://omnidoc.top/pricing/#file-limits) · [docs.omnidoc.top/en/api/service-limits/](https://docs.omnidoc.top/en/api/service-limits/) |
| OmniDoc Desktop (Win/macOS/Linux) | Local desktop | Local RAM/disk bounded | **Yes** | **10 / 10** | [docs.omnidoc.top/en/api/service-limits/](https://docs.omnidoc.top/en/api/service-limits/) |
| BabelDOC / PDFMathTranslate-next | Self-hosted CLI | Local RAM/disk bounded (+ external/local MT API) | **Yes** | **10 / 10** | [github.com/funstory-ai/BabelDOC](https://github.com/funstory-ai/BabelDOC) |

### Key empirical findings
- **Character limits fail before megabytes:** Even a 1.53 MB / 76-page NIST standard (`152,105` chars) exceeds DeepL Free's 100,000-character ceiling; PostgreSQL 17 (`14.86 MB`, `7.39M` chars) and Intel SDM (`25.43 MB`, `13.21M` chars) exceed DeepL API Pro's 5,000,000-character ceiling despite sitting well under 100 MB.
- **Scanned archival PDFs hit a sharp 20-page cliff:** `fraser_fed_ar_1914` is only `6.67 MB`, yet all 216 pages are full-page archival scans — failing Google Cloud Translation v3's 20-page scanned PDF cap by 10.8×.
- **Above 40 MB, almost all cloud APIs reject single-pass uploads:** `arxiv_2104_13478` (`43.00 MB`) exceeds Azure Async Blob (40 MB) and Google Cloud (20 MB); `ipcc_ar6_wgi_full` (`403.74 MB`, `2,409` pages, `1,939` multi-column pages, `25,485` links) exceeds DeepL API Pro (100 MB / 5M chars), Azure Async (40 MB), and Google Cloud (20 MB / 300 p), passing only **OmniDoc Web / REST API** (`500 MB / 3,000 p`), **OmniDoc Desktop**, and self-hosted CLI tools.
- **Above 3,000 pages (`postgresql_17_a4` 3,120 p, `intel_sdm_combined` 5,364 p):** OmniDoc Web also hits its documented 3,000-page ceiling and requires either OmniDoc Desktop, Azure Async Blob (when under 40 MB), or a self-hosted CLI such as BabelDOC / PDFMathTranslate-next.

## 3. Reproduce in Two Commands

```bash
pip install pymupdf
python large_pdf/profile_corpus.py --download --cache-dir /tmp/large_pdf_cache
python large_pdf/check_limits.py
```

Contributions adding verified public-domain or open-license multilingual PDFs (Japanese, Chinese, Arabic, European) or updating official provider limit citations in `provider_limits.json` are welcome via pull request.

## Related Engineering Guides & SDK

- **Official Service Limits & Quotas:** [docs.omnidoc.top/en/api/service-limits/](https://docs.omnidoc.top/en/api/service-limits/)
- **Large PDF, Tables, Math Formulas & Scanned OCR SDK Guide (`pip install omnidoc==0.1.10`):** [docs.omnidoc.top/en/guide/large-pdf-tables-ocr/](https://docs.omnidoc.top/en/guide/large-pdf-tables-ocr/) · [PyPI `omnidoc`](https://pypi.org/project/omnidoc/)
- **Fix Misaligned Translated PDF Tables & Preserve Math Formulas (8 Locales):** [omnidoc.top/guides/translate-pdf-tables-formulas/](https://omnidoc.top/guides/translate-pdf-tables-formulas/)
- **Translate arXiv PDFs & Native LaTeX Papers (9 Locales):** [omnidoc.top/guides/translate-arxiv-latex-pdf/](https://omnidoc.top/guides/translate-arxiv-latex-pdf/)

- **Multilingual AI PDF Translator Hubs (9 Languages — Limits, Layout Accuracy & Pricing vs. Doc2X / DeepL / Google):** [EN](https://omnidoc.top/pdf-translator/) · [中文](https://omnidoc.top/pdf-translator/zh/) · [日本語](https://omnidoc.top/pdf-translator/ja/) · [DE](https://omnidoc.top/pdf-translator/de/) · [FR](https://omnidoc.top/pdf-translator/fr/) · [ES](https://omnidoc.top/pdf-translator/es/) · [KO](https://omnidoc.top/pdf-translator/ko/) · [RU](https://omnidoc.top/pdf-translator/ru/) · [PT](https://omnidoc.top/pdf-translator/pt/)
