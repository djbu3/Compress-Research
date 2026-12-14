#!/usr/bin/env bash
# Retrospective raw-source coverage only. Run from gemma_memory_lab with the venv active.
set -euo pipefail
umask 077
: "${RAW:?Set RAW to the private source root}"
: "${OUT:?Set OUT to a fresh private directory}"
mkdir -p "$OUT"
for dataset in locomo beam longmemeval; do
  case "$dataset" in
    locomo) src="$RAW/locomo/locomo10.json"; split_args=() ;;
    longmemeval) src="$RAW/longmemeval-s/longmemeval_s_cleaned.json"; split_args=(--dev-only) ;;
    beam) src="$RAW/beam"; split_args=(--dev-only) ;;
  esac
  dir="$OUT/$dataset"
  python -m gemma_memory_lab prepare --format "$dataset" --data "$src" --out "$dir"
  python -m gemma_memory_lab split --questions "$dir/questions.json" --out "$dir/split.json" "${split_args[@]}"
  audit=(python -m gemma_memory_lab.diagnostics --format "$dataset" --data "$src" --split "$dir/split.json")
  "${audit[@]}" --out "$dir/baseline.json"
  "${audit[@]}" --linked --out "$dir/links.json"
  "${audit[@]}" --linked --rerank --out "$dir/rerank.json"
  "${audit[@]}" --linked --out "$dir/replay.json"
  python - "$dir" <<'PY'
import json, sys
from pathlib import Path
def read(tag):
    return json.loads((Path(sys.argv[1]) / (tag + ".json")).read_text())["rows"]
a, b, c, d = map(read, ("baseline", "links", "rerank", "replay"))
assert b == d
for left, right in ((a, b), (b, c)):
    for x, y in zip(left, right, strict=True):
        for k, v in x.items():
            if k in ("hits", "sizes"):
                assert all(y[k][arm] == score for arm, score in v.items())
            else:
                assert y[k] == v
PY
done
