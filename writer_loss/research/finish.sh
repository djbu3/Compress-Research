#!/bin/bash
set -euo pipefail
./measure ce_eval ./run src/evaluate.py pair all test
./measure spot_primary ./run src/spot.py primary
./measure pair_summary ./run src/report.py pair all
./measure tests_final ./run tests/final.py
