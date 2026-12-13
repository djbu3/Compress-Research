#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c lock.sha256
export PYTHONHASHSEED=3721 PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 1400000
echo "$(date -u +%FT%TZ) bash check.sh" >> commands.log
/usr/bin/time -o cost.log -a -f 'exit=%x wall=%e cpu_user=%U cpu_sys=%S maxrss_kib=%M' taskset --cpu-list "${CORE:-3}" "${PYTHON:-$HOME/locomo_compaction/.venv/bin/python}" -Bu replay_bytes.py 2>&1 | tee check.log
