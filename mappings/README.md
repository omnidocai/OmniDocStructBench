# Class mappings onto DocLayNet's 11 classes (protocol v1)

One JSON per model family: `{"<model label>": "<DocLayNet class>" | null}`.

- `null`: the label has no DocLayNet counterpart, and its boxes are dropped before scoring.
- `"PAGE_NUMBER"`: the box becomes Page-header when its centre is in the top half of the page, otherwise Page-footer
  (`score_doclaynet.py`).
- A DocLayNet class that no label maps to scores AP 0. This happens for **List-item** with every model here: none of
  them has a list class, and protocol v1 counts List-item as missed. Our earlier evaluation (`layout_accuracy.py`)
  scored List-item as Text instead.

Choices that are not one to one, the same for every model where they apply:

| model label | DocLayNet | why |
|---|---|---|
| paragraph_title / title (DocStructBench) | Section-header | DocLayNet's Title is the document title only. DocStructBench's `title` covers both kinds, so it goes to the far more frequent Section-header. |
| doc_title | Title | |
| figure_title, table_title, chart_title, figure_caption, table_caption | Caption | |
| image, chart, seal | Picture | |
| abstract, content, reference, reference_content, algorithm, aside_text, vertical_text, plain text | Text | |
| header_image / footer_image | Page-header / Page-footer | |
| number (page number), abandon (DocStructBench: headers, footers, page numbers, page notes) | Page-header / Page-footer by position | |
| table_footnote, vision_footnote, footnote | Footnote | |
| formula, display_formula, isolate_formula | Formula | |
| formula_number, formula_caption, inline_formula | none | DocLayNet has no class for them. |

# Class mappings onto OmniDocBench's layout evaluation (protocol v1)

`odb_*.json` map onto the 10 block categories of OmniDocBench's official `layout_detection.yaml` (v1_5 branch):
title, text, abandon, figure, figure_caption, table, table_caption, table_footnote, isolate_formula, formula_caption.
The ground-truth mapping is the official one, used as is: abandon = headers, footers, page numbers and page footnotes;
code blocks count as figure.

| model label | OmniDocBench | note |
|---|---|---|
| paragraph_title, doc_title | title | |
| footnote (page footnote), header, footer, number, header_image, footer_image | abandon | |
| algorithm | figure | OmniDocBench counts code as figure |
| figure_title (and chart_title) | figure_caption | PP-DocLayout_plus-L and V3/V4 have one caption class for figures and tables, so their table captions score as figure_caption, which counts against them |
| table_title | table_caption | PP-DocLayout-L/M/S only |
| vision_footnote | table_footnote | the evaluation has no figure_footnote |
| formula / display_formula | isolate_formula | |
| formula_number | formula_caption | |
| inline_formula | none | |

## Docling heron (17 classes; the first 11 are DocLayNet's own)

- DocLayNet: the 11 shared classes one to one. Document Index and Code become Text. Checkbox-Selected,
  Checkbox-Unselected, Form and Key-Value Region are dropped.
- OmniDocBench: Caption becomes figure_caption (one caption class, as for V3/V4). Footnote, Page-header and
  Page-footer become abandon. List-item and Document Index become text. Code becomes figure. Checkbox, Form and
  Key-Value Region are dropped.

## Surya layout (surya-ocr 0.16.7, 17 classes)

- DocLayNet: ListItem becomes List-item (Surya and Docling are the only models here with a list class).
  SectionHeader becomes Section-header. Surya has no title class, so DocLayNet Title scores 0. Equation becomes
  Formula. Picture and Figure become Picture. TextInlineMath, Code, TableOfContents and Handwriting become Text.
  Blank and Form are dropped.
- OmniDocBench: SectionHeader becomes title. Caption becomes figure_caption. Footnote, PageHeader and PageFooter
  become abandon. Equation becomes isolate_formula. Code becomes figure. ListItem, TableOfContents, Handwriting and
  TextInlineMath become text.

## MinerU layout (PP-DocLayoutV2 in MinerU 4.0.12)

The same 25 labels as PP-DocLayoutV3/V4, so it uses the `*_pp_doclayout_v3_v4.json` mappings.
