#!/bin/bash
set -euo pipefail
export EXPECT="$PWD"
cd "$1"
target="$PWD"
source <(sed -n '/^for f in tables/,$p' "$EXPECT/replay.sh")
for f in tables/intervention.csv tables/displacement.csv tables/pair_paired.csv tables/dense_paired.csv diagnostics/line_selections.csv diagnostics/line_bound.csv diagnostics/line_roc.csv; do cmp "$f" "$EXPECT/$f"; done
echo 'Core scores, paired estimates, ranking intervention and offline opportunity analysis match.'
