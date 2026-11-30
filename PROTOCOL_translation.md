# OmniDocStructBench, translation track: protocol v1

Written on 2026-11-30 (~22:00 Beijing), before any translation-track number was computed. The owner asked for a score
built around what document translation needs from layout ("翻译对布局有着高要求"), designed and audited by us,
because COCO mAP scores each dataset's own labelling conventions. The rules below are the same for all ten models of
the main board. A change to them makes v2, and every model is scored again. Results are reported whatever the ranking,
and nothing is published before the owner's review.

## What translation needs from layout, and what mAP does not measure

A translation pipeline takes the layout boxes, sends the text boxes to translation, keeps the other regions as they
are (tables to the table rebuild, pictures and formulas untouched), and typesets the translation back into the boxes.
What goes wrong, by the box:

| failure | what the reader gets | mAP |
|---|---|---|
| a text block not detected | that text stays untranslated | one missed box among many; partly hidden by the IoU average |
| text detected as a picture / table / formula | the text stays untranslated | a class error |
| a table / formula / picture detected as text | the table or formula is sent to translation as prose and destroyed | a class error |
| one box over two columns | the two columns' text is translated as one run and typeset across both | barely: one wrong box |
| two text boxes over the same text | the text is translated and printed twice | one false positive |
| a box that cuts part of a block | the cut characters are lost | IoU still >= 0.5 |
| one paragraph split into several boxes | sentences are translated in pieces | a split is one match plus false positives |
| several paragraphs of one column in one box | paragraph breaks and heading sizes are lost | a few missed boxes |
| wrong reading order | text in the wrong order after typesetting | not measured |

mAP also scores what translation does not care about: box tightness up to IoU 0.95, the difference between Title and
Section-header, one box a list item against one box for the list, and every class weighted the same (a page footer as
much as body text). The translation track drops those and scores the failures above.

## Roles instead of classes

Every ground-truth class and every model label gets one role. Roles, not class names, are compared, so a model is not
charged for another dataset's taxonomy.

| role | meaning in translation |
|---|---|
| TEXT | body text to translate: paragraphs, titles and headings, list items, captions, footnotes, references, side notes |
| PERI | page header / footer text (translated or dropped by product choice; never part of the body) |
| KEEP | regions not translated as prose: tables, pictures, charts, seals, logos, display formulas, code / algorithms, forms |
| NUM | page numbers, formula numbers (nothing to translate) |
| SKIP | not scored (inline formula boxes, check boxes, blank) |

Ground truth:

- DocLayNet: TEXT = Text, List-item, Caption, Footnote, Title, Section-header. PERI = Page-header, Page-footer.
  KEEP = Table, Picture, Formula.
- OmniDocBench: TEXT = text_block, title, figure_caption, table_caption, table_footnote, figure_footnote,
  page_footnote, reference, code_txt_caption, equation_explanation. PERI = header, footer. KEEP = figure, table,
  equation_isolated, code_txt. NUM = page_number, equation_caption. GROUP (a second box over boxes already
  annotated: not scored, and it removes nothing) = list_group, equation_semantic. IGNORE (masked or discarded regions:
  neither required nor charged) = abandon, text_mask, chart_mask, table_mask, unknown_mask, need_mask,
  organic_chemical_formula_mask, algorithm_mask.

Model labels: `mappings/roles.json`, one entry per label of every model, written with this protocol. A prediction
inside an IGNORE region (half its area or more) is not counted, and neither is a ground-truth box inside one.

(Correction of 2026-11-30 ~22:00, before any model was scored, found by the self-test below: v1 first listed
list_group and equation_semantic as IGNORE. They are groups over annotated boxes (273 text blocks inside list_group
boxes, 636 display formulas under equation_semantic boxes), so treating them as masked regions removed correct
predictions of those blocks. They are GROUP now, and ground-truth boxes inside a mask are left out like predictions.)

Self-test: the ground truth scored as if it were a model's prediction must come out (almost) clean; what remains is
the annotation's own overlapping boxes. Recorded in `results/translation/selftest_*.json`.

## Predictions scored

Each model's output as it is used in production: the boxes at or above the project's recommended score threshold
(PP-DocLayout-S/M/L, plus-L, V3, V4: 0.5; DocLayout-YOLO: 0.2; Docling heron: 0.6), MinerU's output at its own per-class
thresholds (its prediction files hold only those), Surya's output with no threshold (it applies none). The
predictions are the main board's files (`results/pred_*`); no model is run again.

## Measures

Geometry is exact on integer pixels. cov(g, S) = the share of box g's area covered by the union of the boxes S.
inside(g, p) = the share of g's area inside box p. T = predicted TEXT and PERI boxes, K = predicted KEEP boxes.

For every ground-truth TEXT block g:

- **located**: cov(g, T) >= 0.5.
- **missed**: not located and cov(g, K) < 0.5 (nothing found it).
- **text as keep**: not located and cov(g, K) >= 0.5 (found, but as a picture / table / formula: not translated).
- **clipped**: located and cov(g, T) < 0.85 (part of the block outside every text box).
- **split**: two or more boxes of T have inside(g, p) >= 0.2 each.
- **body as peripheral**: located, cov(g, predicted TEXT) < 0.5 (found only as header / footer / abandon text; lost in
  a pipeline that drops those).

For every ground-truth KEEP region k:

- **keep as text**: cov(k, T) >= 0.5 and cov(k, K) < 0.5 (sent to translation as prose).
- **keep missed**: cov(k, T and K) < 0.5.

For every predicted box p in T:

- **cross-column merge**: p holds two ground-truth TEXT blocks (inside >= 0.5 each) that stand side by side: their
  vertical extents overlap by at least half the shorter one and their horizontal extents do not overlap.
- **vertical merge**: p holds two or more ground-truth TEXT blocks (inside >= 0.5) and no side-by-side pair.
- **duplicate**: another box q in T with |p ∩ q| >= 0.7 x min(|p|, |q|) (counted once a pair).

Text lost:

- OmniDocBench, characters: the characters (non-space) of the TEXT blocks missed or taken as keep, over all TEXT
  characters (the annotation holds each block's text).
- DocLayNet, area: the area of those blocks over all TEXT area (its annotation has no text).

**Translation-ready page**: no missed TEXT block, no text-as-keep block, no keep-as-text region, no cross-column
merge, no duplicate. TEXT blocks smaller than 0.05 % of the page area are left out of this test only (a lone marker such
as "a)"), and counted everywhere else.

**Reading order** (OmniDocBench, models that output an order: PP-DocLayoutV3, V4, MinerU, Surya; the others n/a):
each ground-truth TEXT block with an order is matched to the box of T with the largest inside(g, p) (>= 0.5); per
page with two or more matched blocks, the share of block pairs whose predicted order disagrees with the ground truth
(pairs matched to the same box are not counted); the board gives the mean over pages and the share of pages with no
disagreement.

## Reported

Per dataset (DocLayNet test 4,999 pages; OmniDocBench 1,651 pages, and without its 170 docstructbench_* pages), per
model: translation-ready pages %, text lost %, missed %, text as keep %, keep as text %, cross-column merges and
duplicates per 100 pages, clipped %, split %, vertical merges per 100 pages, body as peripheral %, keep missed %,
reading order. OmniDocBench stays numbers only.

## Audit, model by model

Before the board is shown: for every model, dataset and failure type of the ready-page test (missed, text as keep,
keep as text, cross-column merge, duplicate), up to 3 flagged pages drawn with a fixed seed (20261130) are drawn with
the ground truth and the predictions on the page and looked at. Each flag is judged: a real translation problem, an
annotation error in the dataset, or an artefact of the measure. The board gives each type's audited share of real
problems per model. A type below 70 % real overall is marked unreliable on the board; a fix to it is v2, run again
for every model.

## Added after the v1 results (2026-11-30 ~22:00), labelled as such

The v1 numbers showed that duplicate text boxes decide many pages, and that the projects' own overlap handling was not
treated alike: MinerU ran inside its own module, which removes overlaps, while the other models gave the model API's
boxes (Docling's LayoutPostprocessor, PaddleX's layout_parsing pipeline and our service's business_post did not run).
Two additions, both kept apart from v1:

- **v2, common de-duplication** (`TR_DEDUPE=1`, results in `results/translation/v2/`): before scoring, one rule for
  every model drops a text box (TEXT or PERI) when 70 % or more of its area lies inside a larger text box. Everything
  else is v1. v1 stays the pre-registered result; v2 shows the ranking once no model is charged for overlaps a single
  simple rule removes.
- **Service row** (`pp_doclayoutv4svc`, not ranked with the bare models): our V4 with our service's own
  post-processing (`apply_v4_service_post.py`: filter_boxes "rect" + layout_accel.business_post, as v4_engine._post),
  like the service speed column of the main board. Note that filter_boxes drops "reference" boxes.

## Audit result (2026-11-30 ~22:35) and v3

298 flagged pages (up to 3 per model, dataset and type, seed 20261130) were drawn and judged by five reviewers with one
brief for all ten models; one image drawn with the wrong boxes (an index bug in the audit list, not in the scores:
all 66 result files were identical after the fix) was drawn again and judged by the main session.
`results/translation/audit_summary.json` has the counts per model, dataset and type.

| type | real | annotation error | measure artefact | real share | verdict |
|---|---|---|---|---|---|
| missed | 225 | 4 | 27 | 87.9 % | reliable, but its artefacts fall on models with tight per-line boxes (V4 3 of 9 real) |
| text as keep | 219 | 57 | 14 | 75.5 % | reliable; DocLayNet labels text inside terminal screenshots and logos as body text |
| keep as text | 118 | 9 | 6 | 88.7 % | reliable |
| cross-column merge | 23 | 0 | 73 | 24.0 % | **unreliable in v1** (a label and its value on one line, run-in headings, vertical text lines, rotated pages, form fields) |
| duplicate | 131 | 0 | 2 | 98.5 % | reliable |

v3 (`TR_V3=1`, always with the common de-duplication of v2; `results/translation/v3/`) makes the two fixes the audit
points to, for every model: a TEXT block's coverage is measured on its ink (Otsu minority pixels inside the block)
instead of its area, and a cross-column merge needs two side-by-side blocks each at least 2.5 % of the page tall and 15 %
of its width. Everything else is v1. The flags v3 changes (missed, cross-column merge) are audited again the same way.

### v3 re-audit (2026-11-30 ~23:50)

The two types v3 changed were drawn again from the v3 results (up to 3 pages per model, dataset and type, same seed:
112 pages) and judged by two reviewers with the same brief (`results/translation/audit_summary_v3.json`):

| type | real | annotation error | measure artefact | real share |
|---|---|---|---|---|
| missed | 123 | 4 | 20 | 83.7 % (V4 7 of 7) |
| cross-column merge | 52 | 0 | 8 | 86.7 % (v1: 24.0 %) |

Both pass the 70 % rule. Remaining artefacts: blocks with nothing to translate (numbering such as "(2)", math-only
lines, barcodes / document IDs, names and addresses), and one page of tall side-by-side formula options. Not fixed
(a v4 would skip blocks without word characters).
