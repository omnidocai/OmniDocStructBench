# OmniDocStructBench: data v2 (more languages, scans and photos)

Written on 2026-12-01 (Beijing afternoon), before any model is run on the new data. The owner asked for richer
data ("版面榜也要补充更丰富的数据", relayed by the xml_json session on 12-01). The two v1 sets are English-heavy:
DocLayNet test is 4,999 born-digital pages with mostly English text, and OmniDocBench is shown as numbers only.
v2 adds sets whose labels are exact by construction, in ten languages, with scan-like and photo-like copies. The
v1 rules (PROTOCOL.md, PROTOCOL_translation.md v3) stay as they are, and every model is run on the new sets under
them. Customer files are never used.

## WikiStruct: typeset Wikipedia pages with exact labels (`wikigen/`)

- **Source.** Wikipedia articles in en, zh, ja, ko, ar, ru, hi, de, fr and es, fetched as Parsoid HTML with their
  revision ids (`fetch_wiki.py`). Per language:
  - random main-namespace articles of 20-150 kB wikitext;
  - articles found by `insource:"<math"` (display formulas) and by `insource:"wikitable"` (tables), picked in random
    order among the search hits.
  - The article list is the record. Wikipedia's random draw is not seeded by us.
- **Pictures.** Only files whose licence is public domain, CC0, CC BY or CC BY-SA. Licence, author and file page
  are kept per file (`pictures.jsonl`). Fair-use and other non-free files are never downloaded.
- **Content filter, before rendering.** Articles are left out when their title or first 3,000 characters match
  either of these lists, and the skipped keys are logged. It is a keyword rule, not a judgement on the content.
  - politically sensitive subjects in China;
  - atrocity and terrorism words, and adult content.
- **Typesetting.** Each article gets one template drawn from its own seed (`render_pages.py`):
  - 1, 2 or 3 columns (1-2 for Arabic and Hindi), A4 / Letter-like page sizes;
  - a font installed on the generating PC, per script, plus size, line height, justification, indents and spacing;
  - header / footer / page-number variants, page-bottom footnotes drawn from the article's references;
  - table styles: grid, rules or zebra; caption style.
  Arabic pages are set right to left. Chrome (Playwright, the installed Chrome 157) lays out every page. Paragraphs
  run across columns and across pages; a paragraph cut at a page end continues on the next page. At most 4 pages
  are taken per article. Pages are images at device scale 1.5 (about 1190 x 1685 px for A4).
- **Labels.** Every box is read from the laid-out DOM, so no person and no model draws them. Classes are DocLayNet's
  11. The conventions:
  - Text: a paragraph, one box per column fragment, so a paragraph that runs into the next column has two boxes.
    A line-broken run (set list, verse) has one box per line, and numbered lines are List-items.
  - List-item: one box per item, including its bullet or number.
  - Section-header: h2-h4. Title: the article title on page 1.
  - Caption: figure captions (below) and table captions (above).
  - Picture, Table, Formula: the element's box. A table includes its borders; a formula is the display MathML.
  - Footnote: each page-bottom note.
  - Page-header / Page-footer: each running element on its own (title, "Wikipedia", page number).
  - Text boxes are the union of the glyph rectangles of their lines.
- **Scan and photo copies** (`degrade.py`, seed 20261201). The same pages, with the boxes moved by the same geometry:
  - scan: rotation within 1 degree, grey or faded colour, paper tone, blur, noise, JPEG 40-75; one page in eight
    thresholded like a fax;
  - photo: perspective with corners moved up to 3 % of the page, a desk background, uneven light and a shadow,
    colour cast, blur, noise, JPEG 55-85.
  Boxes are the axis-aligned box around the four moved corners (the corners are kept as a polygon). A first try
  with 7 % corner shifts made neighbouring paragraph boxes overlap, so the skew is kept to about 1-2 degrees. At
  3 %, a full-width line gains about 20 px.
- **Licence of the set.** Page images and labels are CC BY-SA 4.0 (the text's licence). Each page names its article,
  revision and pictures in `pages.jsonl`. No font files are distributed.

## Public labelled sets (licence audit of 2026-12-01)

Licences were read from each set's own README, LICENSE file, dataset card or paper. Three verdicts:

- (a) pages and labels may be redistributed;
- (b) cite it and ship a download script, numbers only;
- (c) not usable (no licence, terms against it, or not downloadable).

| set | verdict | use in v2 |
|---|---|---|
| ICDAR-2023 DocLayNet competition set (498 pages with released ground truth, DocLayNet's 11 classes; reports, manuals, patents and other) | a: CDLA-Permissive-1.0 (LICENSE in the archive; the HF card's YAML says Apache-2.0, also permissive) | scored now, exactly like DocLayNet test |
| M6Doc test (2,724 pages, Chinese and English, textbooks, exams, magazines, newspapers, notes; scans and photos; 74 classes) | b: CC BY-NC-ND 4.0 | numbers only, with a written mapping. Next round. DocSynth-300K (DocLayout-YOLO's pre-training data) was built from M6Doc test elements, so DocLayout-YOLO is flagged as contaminated there. |
| NDL-DocL (2,290 Japanese pages: classical books and post-Meiji print, vertical text) | a: public domain mark | its text labels are lines, not blocks: usable for the translation track's text-lost and keep metrics only. Next round. |
| PubLayNet val (11,245 biomedical pages, 5 classes) | annotations CDLA-Permissive-1.0; page images carry each PMC article's own licence | numbers only unless pages are filtered to commercial-use licences. Its "list" is one box per list, where DocLayNet boxes each item. Later. |
| IndicDLP test (Hindi, Bengali and 10 more languages) | b, behind a click-through on a Hugging Face account | needs the owner to accept the terms; not used until then |
| DocBank, TableBank, D4LA, FinTabNet, PRImA, HJDataset, XFUND, FUNSD, Chronicling Germany, BaDLAD | b (research-only, non-commercial or gated) | not planned |
| DocGenome, DocSynth-300K, DocStructBench, CDLA, ICDAR-2013, cTDaR 2019, IIIT-AR-13K, SlideVQA, BCE-Arabic, KITAB layout, RanLayNet | c | not used |

There is no usable Arabic layout set (the two candidates state no licence). WikiStruct's Arabic pages fill that gap.
The OmniDocBench card now has no licence tag and says research use only, not commercial; numbers only stays the
rule.

## Audit before any number is published

- A fixed random sample is drawn from each set (seed 1): at least 60 clean pages, 20 scan and 20 photo. Every box
  is drawn on its page (`overlay.py`) and checked by eye.
- A label error is:
  - a box on the wrong content;
  - a class that breaks the conventions above;
  - a visible block with no box;
  - a box off by more than one line height.
- The error rate (errors / boxes in the sample) is written next to the set on the board. A set with more than 1 %
  is fixed and re-audited before it is scored.

## Metrics on the new sets

- The DocLayNet metrics: pycocotools mAP and AP50 over the 11 classes, and F1 at IoU 0.5 at each model's threshold.
  Each model uses its DocLayNet class mapping (`mappings/dln_*.json`).
- The translation track v3 with DocLayNet's roles, through `score_translation.py coco` with TR_GT / TR_PAGES.
- Per-language breakdowns of translation-ready pages and mAP.
- The scan and photo columns report the change from the clean pages.

## Contamination

No model on the board can have trained on these renders: they were made on 2026-12-01. Wikipedia text is in many
training corpora, but the page layouts are ours.

## Audit results (WikiStruct v0)

Five reviewers (agents with the brief in `wikigen/audit_brief.md`) each checked about 20 pages, box by box, on
numbered overlays.

- **Audit 1** (seed 1; the first build, 417 pages). Four of the five groups reported: 20 errors in 1,502 boxes,
  1.33 %. The photo group was lost to a network error and was not re-run, since that build was replaced. Above 1 %,
  so the generator was fixed (commit c8897ee) and the set rebuilt (415 pages, 7,732 boxes). The errors were:
  - a formula wider than its column spilled into the next column, giving duplicate and cut boxes;
  - a table taller than a column was split across two columns under one box;
  - quotes and verse with several paragraphs or lines were one column-wide box, because the block elements inside
    them were measured at full width;
  - `<br>` tags that stack superscripts in particle templates broke a paragraph into pieces;
  - one formula box was as wide as the column.
- **Audit 2** (a fresh sample, seeds 2 / 3 / 4, on the rebuilt set):

  | copy | pages | boxes | errors | rate |
  |---|---|---|---|---|
  | clean | 60 | 1,062 | 3 | 0.28 % |
  | scan | 20 | 413 | 4 | 0.97 % |
  | photo | 20 | 352 | 2 | 0.57 % |
  | all | 100 | 1,827 | 9 | 0.49 % |

  Under 1 %, so v0 is scored as built. The nine errors come from three known generator limits, left for v0.1 so that
  the scored set is the audited one:
  - bold one-line pseudo-headings (`;` lines) are Text, not Section-header (one German page, counted in both the
    clean and the scan sample);
  - a `<wiki-chart>` SVG inside a paragraph leaves a Text box over blank space (one Russian page);
  - a formula line with plain-text units after the MathML is Text, not Formula (one Korean page).
- **Not counted as errors** (the reviewers' observations): on photo copies the axis-aligned box of a tilted block
  can overlap the block above by up to about a line; bold lines that introduce list items are Text; table notes are
  Text.

## Run notes

- 2026-12-01 18:34: in the first ICDAR-2023 run, PP-DocLayoutV3 was given threshold 0.001. The shared model table
  (`board_models.sh`, copied from v1's run_rest.sh) had lost the `--low-threshold 0.5` that v1 passed through
  run_v3_05.sh. The run returned 3.5 boxes per page at 0.5 or above (DocLayNet in v1: 14.3), and its scores were
  mAP 8.76 and 2.6 % translation-ready. That run is set aside in `results/v3_at_0001_v2/`. The table now passes 0.5,
  and V3 was run again on every v2 set. No other model was affected: their v1 settings are the adapters' defaults.

## Version

The first build is v0 (pilot), shown as a pilot until its audit passes. The code, seeds, article list and template
record (`pages.jsonl`) regenerate it with the same fonts and Chrome version.
