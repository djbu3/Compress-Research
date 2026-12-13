#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export TOKENIZERS_PARALLELISM=false RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=17
ulimit -v 983040
mkdir -p logs
run=$1
shift
py="${PYTHON:-$HOME/locomo_compaction/.venv/bin/python}"
{ printf '%s\t' "$(date -u +%FT%TZ)"; printf '%q ' ./run.sh "$run" "$@"; printf '\n'; } >> logs/commands.tsv
exec /usr/bin/time -o "logs/$run.time" -a -f 'exit=%x wall=%e cpu_user=%U cpu_sys=%S maxrss_kib=%M inputs=%I outputs=%O' taskset --cpu-list "${CORE:-3}" "$py" "$@"
