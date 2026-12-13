#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false PYTHONDONTWRITEBYTECODE=1
/usr/bin/time -f 'exit=%x wall=%e user=%U sys=%S peak_kib=%M' -o timing.txt "${PYTHON_BIN:-$HOME/MEMORY_RESEARCH/.venv/bin/python}" -Bu diagnose.py
/usr/bin/time -f 'exit=%x wall=%e user=%U sys=%S peak_kib=%M' -o opportunity.time "${PYTHON_BIN:-$HOME/MEMORY_RESEARCH/.venv/bin/python}" -Bu opportunity.py
