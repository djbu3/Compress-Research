#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
ulimit -v 983040
ulimit -t 1100
mkdir -p logs results
name=$1; shift
{ date -u +%FT%TZ | tr '\n' '\t'; printf '%q ' ./run.sh "$name" "$@"; printf '\n'; } >> logs/commands.tsv
sha256sum -c --quiet LOCK.sha256
exec /usr/bin/time -o "logs/$name.time" -a -f 'exit=%x wall=%e user=%U sys=%S rss_kib=%M' taskset --cpu-list "${SYNTH_CORE:-1}" "${SYNTH_PYTHON:-../../locomo_compaction/.venv/bin/python}" -Bu "$@" >> "logs/$name.log" 2>&1
