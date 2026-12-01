#!/bin/bash
# The board's ten models: how each adapter is started (RUN) and which class mapping it uses (MAP), as in run_rest.sh
# (v1), shared by the later runs. Source it from /data/erase-v100/board.
B=/data/erase-v100/board; E=/data/erase-v100
export PADDLE_PDX_CACHE_HOME=$B/paddlex_home PADDLE_PDX_MODEL_SOURCE=bos PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True
NUMA="numactl --cpunodebind=0 --membind=0"
ALL_MODELS="pp_doclayout_s pp_doclayout_m pp_doclayout_l pp_doclayout_plus_l pp_doclayoutv3 pp_doclayoutv4 doclayout_yolo docling_heron mineru surya"
declare -A RUN MAP
RUN[pp_doclayout_s]="$E/svc_venv/bin/python -I adapter_paddlex.py %s --model PP-DocLayout-S"
RUN[pp_doclayout_m]="$E/svc_venv/bin/python -I adapter_paddlex.py %s --model PP-DocLayout-M"
RUN[pp_doclayout_l]="$E/svc_venv/bin/python -I adapter_paddlex.py %s --model PP-DocLayout-L"
RUN[pp_doclayout_plus_l]="$E/svc_venv/bin/python -I adapter_paddlex.py %s --model PP-DocLayout_plus-L"
# V3 runs at its default threshold 0.5 (protocol v1: at 0.001 its post-processing suppresses the high-score boxes;
# v1 used run_v3_05.sh for this, and the first data-v2 run of 12-01 missed it)
RUN[pp_doclayoutv3]="$E/svc_venv/bin/python -I adapter_paddlex.py %s --model PP-DocLayoutV3 --model-dir $E/paddlex_home/official_models/PP-DocLayoutV3 --low-threshold 0.5"
RUN[pp_doclayoutv4]="$E/svc_venv/bin/python -I adapter_v4.py %s --model-dir $E/models/pp_doclayoutv4_dl/extracted/PP-DocLayoutV4_infer"
RUN[doclayout_yolo]="$B/doclayout_yolo/venv/bin/python -I adapter_doclayout_yolo.py %s --weights $B/doclayout_yolo/weights/doclayout_yolo_docstructbench_imgsz1024.pt"
RUN[docling_heron]="$B/docling/venv/bin/python -I adapter_docling.py %s --weights $B/docling/weights/docling-layout-heron"
RUN[mineru]="$B/mineru/venv/bin/python -I adapter_mineru.py %s --weights $B/mineru/weights/PDF-Extract-Kit-1.0/models/Layout/PP-DocLayoutV2 --variant default"
RUN[surya]="bash -c '. $E/tools/mixed/coexist_env.sh; exec $B/surya016/venv/bin/python -I adapter_surya.py \"\$@\"' _ %s --weights $B/surya/weights/surya_layout"
MAP[pp_doclayout_s]=pp_doclayout_lms; MAP[pp_doclayout_m]=pp_doclayout_lms; MAP[pp_doclayout_l]=pp_doclayout_lms
MAP[pp_doclayout_plus_l]=pp_doclayout_plus; MAP[pp_doclayoutv3]=pp_doclayout_v3_v4; MAP[pp_doclayoutv4]=pp_doclayout_v3_v4
MAP[doclayout_yolo]=doclayout_yolo_docstructbench; MAP[docling_heron]=docling_heron; MAP[mineru]=pp_doclayout_v3_v4
MAP[surya]=surya_layout
go() {  # TAG MODE-ARGS...   (the adapter's mode and data arguments)
    local t=$1; shift
    local cmd; printf -v cmd "${RUN[$t]}" "$*"
    eval "$NUMA $cmd" 2>&1 | grep -v -i "warn\|ccache\|Layout Predict\|Loading weights\|it/s\]" | tail -1
}
