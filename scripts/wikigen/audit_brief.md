Audit of generated layout labels (WikiStruct v0). You check labels; you do not change anything.

Each page in your list is a JPEG with every ground-truth box drawn on it, labelled "k Class" (k = the box's index on that
page). The box list of every page is in boxes.jsonl in the same folder (one line per page: {"page", "boxes": [[k, class]]}).
Open each of your pages with the Read tool and check every box against the page.

Label conventions (DocLayNet's 11 classes):
- Text: a paragraph; one box per column fragment, so a paragraph that runs into the next column has two boxes. Lines of a
  line-broken run (set list, verse) are one box per line.
- List-item: one box per list item, including its bullet or number.
- Section-header: a heading inside the text. Title: the article title on page 1 (large).
- Caption: a figure caption (below a picture) or a table caption (above a table).
- Picture: an image. Table: a table, borders included. Formula: a displayed formula line (MathML), its own extent.
- Footnote: a note at the page bottom under a short rule.
- Page-header / Page-footer: each running element at the top / bottom margin (title, "Wikipedia", page number) on its own.
- Text boxes are the union of the glyph rectangles of their lines: tight to the ink, no padding.
- A formula written inside a list item or inside a sentence is part of that List-item / Text box, not a Formula of its
  own. A bold line ending in a colon that introduces items is Text. A table note under a table is Text.

A label error is any of:
- wrong_content: a box over the wrong thing (not covering its block, or covering two blocks that should be separate);
- wrong_class: a class that breaks the conventions above (e.g. a heading labelled Text, a caption labelled Text);
- missing: a visible block (text, picture, table, formula, header/footer element) with no box;
- off: a box edge off by more than one line height from the block it labels.
Boxes on scan/photo copies are the axis-aligned box around a slightly skewed block, so a few pixels of extra margin on
those copies are expected and are not errors.

Report, as the last thing you write, one JSON object (no prose after it):
{"pages": N, "boxes": total boxes on your pages, "errors": [{"page": "...jpg", "box": k or null for missing,
 "type": "wrong_content|wrong_class|missing|off", "note": "short"}], "observations": ["optional short notes about
 patterns, e.g. ambiguous cases that are not errors"]}
Be strict but fair: report only what the image shows. If unsure, put it under observations, not errors.
