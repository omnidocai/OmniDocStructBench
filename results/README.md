# Results

- `conventional_*`: COCO-style detection scores per model and dataset, speed rounds, and the board (PROTOCOL.md).
- `translation_v1_*`, `translation_v2_*`, `translation_v3_*`: the translation track per version (PROTOCOL_translation.md); `*_board.md` is the table, `*_per_model.json` every model's counts.
- `translation_audit_v1.json`, `translation_audit_v3.json`: the hand audit, counts per model, dataset and failure type.
- `translation_selftest.json`: the ground truth scored as if it were a model.
- `data_v2_*`: the sets added on 2026-12-01 (ICDAR-2023, WikiStruct v0 clean / scan / photo): the table, and every
  model's conventional scores (`score_*`) and translation-track counts (`tr_*`) per set (PROTOCOL_data_v2.md).

OmniDocBench results are numbers only; none of its pages or annotations are here.
