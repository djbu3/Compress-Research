#!/usr/bin/env bash
set -euo pipefail
mkdir -p pair
sed -e '/^from preference import supervised/d' -e 's/("A","B")/("YES","NO")/' -e '/^def fit(/,$d' train.py > pair/pair_base.py
cp jobs.py pair_train.py pair/
