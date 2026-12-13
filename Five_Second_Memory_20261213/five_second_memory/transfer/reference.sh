#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
file="${DISCOVERY:-$HOME/locomo_discovery}/tables/match_ext_dev/summary.csv"
awk -F, 'NR==1 || (($1=="raw_all" || $1=="event_all" || $1=="atom_all") && $2=="lexpair32" && $3=="positive")' "$file" >assets/pair_dev.csv
sha256sum "$file" |cut -d" " -f1 >assets/pair_dev_source.hash
