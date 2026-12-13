#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
root=$(mktemp -d)
sub="$root/uncertain_memory"
mkdir -p "$sub"/{results,logs} "$root/Five_Second_Memory_20261213/five_second_memory"
cp -a ../Five_Second_Memory_20261213/five_second_memory/assets "$root/Five_Second_Memory_20261213/five_second_memory/"
cp -a *.py *.md *.json *.txt run natural analysis tests plans lit qwen retired "$sub/"
cp results/{controls,kin,repeat_prob}.json "$sub/results/"
chmod u+x "$sub/run"
echo "$sub"
