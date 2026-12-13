#!/bin/bash
set -euo pipefail
export EXPECT="$PWD" ORIGIN="$PWD/prior/inputs" LIFELONG_MATH="$PWD/prior"
cd "$1"
target="$PWD"
./run src/raw_codec.py
source <(sed -n '/^for key in early/,$p' "$EXPECT/replay.sh")
