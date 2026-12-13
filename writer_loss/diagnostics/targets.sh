#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -d prior/inputs && -z "${ORIGIN:-}" ]]; then export LIFELONG_MATH="${LIFELONG_MATH:-$PWD/prior}"; fi
export LIFELONG_MATH="${LIFELONG_MATH:-$(dirname "${ORIGIN:-$HOME/lifelong_math/inputs}")}"
export ORIGIN="${ORIGIN:-$LIFELONG_MATH/inputs}"
if [[ ! -s diagnostics/oracle.csv ]]; then bash diagnostics/run.sh; fi
for key in E3 E3A E4 Graph E5R E5 Pre Pre5 Prop; do
    test -s "models/$key.json" || { echo "Missing frozen model $key" >&2; exit 1; }
done
/usr/bin/time -f 'exit=%x wall=%e user=%U sys=%S peak_kib=%M' -o diagnostics/line_final.time \
    ./run diagnostics/targets.py --teacher raw atom --synthetic --controls > diagnostics/line_final.log
grep pooled diagnostics/line_bound.csv diagnostics/line_selections.csv
