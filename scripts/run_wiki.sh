#!/bin/bash
# data v2 (PROTOCOL_data_v2.md): every board model on the generated sets, then the DocLayNet metrics and the
# translation track v3 for each (scoring in the background so the GPU does not wait). Accuracy only; speed is v1's.
#   SETS="wiki_v0 wiki_v0_scan wiki_v0_photo" MODELS="..." setsid -f bash run_wiki.sh > results/run_wiki.log 2>&1 < /dev/null
# Each set is data/<set>/coco_gt.json + data/<set>/pages. Existing prediction files are skipped (BOARD_FORCE=1 reruns).
set -u
cd /data/erase-v100/board
. ./board_models.sh
SETS=${SETS:-"wiki_v0 wiki_v0_scan wiki_v0_photo"}
MODELS=${MODELS:-$ALL_MODELS}
for s in $SETS; do
    G=$B/data/$s/coco_gt.json; P=$B/data/$s/pages
    for t in $MODELS; do
        echo "$(date '+%F %T') $t $s start"
        go $t "accuracy --gt $G --pages $P --out results/pred_${t}_${s}.json"
        ( $B/score_venv/bin/python -I score_doclaynet.py $G results/pred_${t}_${s}.json mappings/dln_${MAP[$t]}.json               results/score_${t}_${s}.json 2>&1 | tail -1 | sed "s/^/$t $s map: /"
          TR_GT=$G TR_PAGES=$P TR_DEDUPE=1 TR_V3=1 $B/score_venv/bin/python -I score_translation.py coco $t               results/pred_${t}_${s}.json results/tr_${t}_${s}.json 2>&1 | tail -1 | sed "s/^/$t $s tr: /" ) &
    done
done
wait
echo "$(date '+%F %T') all done"
