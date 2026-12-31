# Large-PDF Single-Pass Ingestion Eligibility Matrix (2027-01-01)

Deterministic evaluation of 10 unmodified public PDFs against each provider's published hard file-size, page-count, scanned-page, and character limits (no manual PDF splitting).

## 1. Cloud Web / REST API Services (Published Hard Caps)

| Document | Size (MB) | Pages | Chars | Scanned p. | DeepL Web (Free) | DeepL API Pro | Google Cloud Translation v3 | Azure AI Translator (Sync) | Azure AI Translator (Async Blob) | OmniDoc (Web / REST API) |
|---|---:|---:|---:|---:|---|---|---|---|---|---|
| `nist_sp800_63_3` | 1.53 | 76 | 152,105 | 0 | FAIL (chars 152,105 > 100,000) | PASS | PASS | PASS | PASS | PASS |
| `irs_pub17` | 2.95 | 142 | 973,526 | 0 | FAIL (chars 973,526 > 100,000) | PASS | PASS | PASS | PASS | PASS |
| `gcc_manual` | 3.23 | 1,269 | 3,296,722 | 0 | FAIL (chars 3,296,722 > 100,000) | PASS | FAIL (pages 1,269 > 300) | PASS | PASS | PASS |
| `arxiv_2303_18223` | 5.58 | 144 | 860,122 | 0 | FAIL (size 5.58 MB > 5 MB; chars 860,122 > 100,000) | PASS | PASS | PASS | PASS | PASS |
| `fraser_fed_ar_1914` | 6.67 | 216 | 868,374 | 216 | FAIL (size 6.67 MB > 5 MB; chars 868,374 > 100,000) | PASS | FAIL (scanned 216 p > 20 p) | PASS | PASS | PASS |
| `postgresql_17_a4` | 14.86 | 3,120 | 7,394,962 | 0 | FAIL (size 14.86 MB > 5 MB; chars 7,394,962 > 100,000) | FAIL (chars 7,394,962 > 5,000,000) | FAIL (pages 3,120 > 300) | FAIL (size 14.86 MB > 10 MB) | PASS | FAIL (pages 3,120 > 3,000) |
| `progit_2e` | 17.96 | 501 | 881,632 | 1 | FAIL (size 17.96 MB > 5 MB; chars 881,632 > 100,000) | PASS | FAIL (pages 501 > 300) | FAIL (size 17.96 MB > 10 MB) | PASS | PASS |
| `intel_sdm_combined` | 25.43 | 5,364 | 13,214,773 | 0 | FAIL (size 25.43 MB > 5 MB; chars 13,214,773 > 100,000) | FAIL (chars 13,214,773 > 5,000,000) | FAIL (size 25.43 MB > 20 MB; pages 5,364 > 300) | FAIL (size 25.43 MB > 10 MB) | PASS | FAIL (pages 5,364 > 3,000) |
| `arxiv_2104_13478` | 43.00 | 160 | 366,368 | 0 | FAIL (size 43.00 MB > 5 MB; chars 366,368 > 100,000) | PASS | FAIL (size 43.00 MB > 20 MB) | FAIL (size 43.00 MB > 10 MB) | FAIL (size 43.00 MB > 40 MB) | PASS |
| `ipcc_ar6_wgi_full` | 403.74 | 2,409 | 13,589,079 | 2 | FAIL (size 403.74 MB > 5 MB; chars 13,589,079 > 100,000) | FAIL (size 403.74 MB > 100 MB; chars 13,589,079 > 5,000,000) | FAIL (size 403.74 MB > 20 MB; pages 2,409 > 300) | FAIL (size 403.74 MB > 10 MB) | FAIL (size 403.74 MB > 40 MB) | PASS |
| **Total PASS (single pass)** | | | | | **0 / 10** | **7 / 10** | **3 / 10** | **5 / 10** | **8 / 10** | **8 / 10** |

## 2. Local Desktop & Self-Hosted CLI Tools (Local RAM / Disk Bounded)

| Tool | Deployment | Hard Upload / Page Cap | Bilingual PDF Output | Pass Count (Local Resource Bounded) | Source |
|---|---|---|---|---|---|
| OmniDoc Desktop (Win/macOS/Linux) | `local_desktop` | None published (bounded by local RAM/disk) | Yes | **10 / 10** | https://docs.omnidoc.top/en/api/service-limits/ |
| BabelDOC / PDFMathTranslate-next (OSS CLI) | `self_hosted_cli` | None published (bounded by local RAM/disk) | Yes | **10 / 10** | https://github.com/funstory-ai/BabelDOC |

## 3. Primary Documentation Sources

- **DeepL Web (Free)**: DeepL Help Center: Free account PDF limit 5 MB and 100,000 characters per file. ([official docs](https://support.deepl.com/hc/en-us/articles/360020582359-File-formats-and-limits))
- **DeepL API Pro**: DeepL Help Center / API docs: API Pro PDF limit 100 MB and 5,000,000 characters per file. ([official docs](https://support.deepl.com/hc/en-us/articles/360020582359-File-formats-and-limits))
- **Google Cloud Translation v3**: Google Cloud Docs: 20 MB max; up to 300 pages for native digital PDF (isTranslateNativePdfOnly=true); 20 pages max for scanned PDFs. ([official docs](https://docs.cloud.google.com/translate/docs/advanced/translate-documents))
- **Azure AI Translator (Sync)**: Microsoft Learn: Synchronous single-file Document Translation limit 10 MB. ([official docs](https://learn.microsoft.com/en-us/azure/ai-services/translator/service-limits))
- **Azure AI Translator (Async Blob)**: Microsoft Learn: Asynchronous batch Document Translation limit 40 MB per file (250 MB per batch). ([official docs](https://learn.microsoft.com/en-us/azure/ai-services/translator/service-limits))
- **OmniDoc (Web / REST API)**: OmniDoc Developer Docs: 500 MB max upload, 3,000 pages per PDF online (built-in OCR shares the 3,000-page ceiling). Files >3,000 pages require OmniDoc Desktop or splitting. ([official docs](https://docs.omnidoc.top/en/api/service-limits/))
- **OmniDoc Desktop (Win/macOS/Linux)**: OmniDoc Developer Docs: No hard page or MB cap; bounded by local RAM/disk. ([official docs](https://docs.omnidoc.top/en/api/service-limits/))
- **BabelDOC / PDFMathTranslate-next (OSS CLI)**: Open-source self-hosted CLI: no fixed upload cap; bounded by local RAM/disk and configured external/local LLM/MT endpoint. ([official docs](https://github.com/funstory-ai/BabelDOC))
