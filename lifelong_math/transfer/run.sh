#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONHASHSEED=3721 PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 1400000
label=$1
shift
py="${PYTHON:-$HOME/locomo_compaction/.venv/bin/python}"
printf '%s\t' "$(date -u +%FT%TZ)" >> logs/commands.tsv
printf '%q ' ./run.sh "$label" "$@" >> logs/commands.tsv
echo >>logs/commands.tsv
exec /usr/bin/time -o "logs/$label.time" -a -f 'exit=%x wall=%e cpu_user=%U cpu_sys=%S maxrss_kib=%M inputs=%I outputs=%O' taskset --cpu-list "${CORE:-3}" "$py" -Bu "$@" 2>&1 | tee "logs/$label.out"
