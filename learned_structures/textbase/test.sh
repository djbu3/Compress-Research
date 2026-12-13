#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false PYTHONHASHSEED=0 NUMEXPR_NUM_THREADS=1
exec /usr/bin/time -f 'exit=%x wall=%e user=%U system=%S peak_KiB=%M' timeout -k 1 24 "${PYTHON_BIN:-$HOME/MEMORY_RESEARCH/.venv/bin/python}" -Bu -m textbase.check
