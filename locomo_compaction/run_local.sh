#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=17 TOKENIZERS_PARALLELISM=false
exec .venv/bin/python -u "$@"
