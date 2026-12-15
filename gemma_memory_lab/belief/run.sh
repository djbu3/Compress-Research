#!/usr/bin/env bash
# Controlled run, private output, no network. Usage from any working directory.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")/.." && pwd -P)
export PYTHONPATH="$here/../mnemo_luna${PYTHONPATH:+:$PYTHONPATH}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
export HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
case "${1:-}" in
  smoke)
    groups=12
    collect=(--tiny --device cpu)
    fit=(--hidden 16 --epochs 2)
    root="${2:-$(mktemp -d)}"
    echo 'SMOKE ONLY. Random Gemma 4 weights. Accuracy has no scientific meaning.'
    ;;
  spark)
    if [[ $# -ne 3 || ! -d "$2" ]]; then
      echo 'Usage: bash belief/run.sh spark MODEL_DIR PRIVATE_OUTPUT_DIR' >&2
      exit 2
    fi
    groups=120
    collect=(--model "$(cd "$2" && pwd -P)" --device cuda)
    fit=(--hidden 128 --epochs 15)
    root=$3
    ;;
  *)
    echo 'Usage: bash belief/run.sh smoke [PRIVATE_OUTPUT_DIR] | spark MODEL_DIR PRIVATE_OUTPUT_DIR' >&2
    exit 2
    ;;
esac
mkdir -p "$root"
root=$(cd "$root" && pwd -P)
cd "$here"
case "$root/" in
    "$(cd .. && pwd -P)/"*) echo 'Keep private artifacts outside the repository.' >&2; exit 2 ;;
esac
echo "Private run directory: $root"
candidate=$(mktemp -d "$root/.cases-XXXXXXXX")
python3 -m belief.controlled --groups "$groups" --seed 17 --out "$candidate"
if [[ -e "$root/data" ]]; then
    cmp "$candidate/inputs.jsonl" "$root/data/inputs.jsonl"
    cmp "$candidate/targets.jsonl" "$root/data/targets.jsonl"
    rm "$candidate/inputs.jsonl" "$candidate/targets.jsonl"
    rmdir "$candidate"
else
    mv "$candidate" "$root/data"
fi
python3 -m belief.collect "${collect[@]}" --layers 24 30 36 \
    --inputs "$root/data/inputs.jsonl" --out "$root/traces"
python3 -m belief.train --data "$root/data" --traces "$root/traces" \
    --out "$root/layer30" --layer 30 --seeds 17 23 41 "${fit[@]}"
# Check that a fresh CPU process with no target argument reproduces the held-out decisions.
replay=$(mktemp -d "$root/replay-XXXXXXXX")
python3 -m belief.apply --inputs "$root/data/inputs.jsonl" --traces "$root/traces" \
    --trained "$root/layer30" --arm hybrid_gru --seed 17 --test-only --out "$replay/selected.jsonl"
python3 - "$root" "$replay" <<'PY'
import sys
from pathlib import Path
from belief.io_utils import records
a = records(Path(sys.argv[1]) / "layer30" / "hybrid_gru-17.jsonl")
b = records(Path(sys.argv[2]) / "selected.jsonl")
for orig, fresh in zip(a, b, strict=True):
    if orig != {key: fresh[key] for key in orig}:
        raise ValueError("Reloaded tracker disagreed with the recorded predictions")
print(f"Verified {len(a)} held-out decisions. Results in {sys.argv[1]}/layer30/results.json")
PY
