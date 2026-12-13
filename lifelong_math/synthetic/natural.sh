#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONHASHSEED=0
ulimit -v 983040
ulimit -t 270
tag=$1
{ date -u +%FT%TZ | tr '\n' '\t'; printf '%q ' ./natural.sh "$tag"; printf '\n'; } >> logs/commands.tsv
sha256sum -c --quiet NATURAL-LOCK.sha256
cd ..
exec /usr/bin/time -o "synthetic/logs/natural_$tag.time" -a -f 'exit=%x wall=%e user=%U sys=%S rss_kib=%M' taskset --cpu-list "${SYNTH_CORE:-1}" ./run synthetic/natural.py "$tag" >> "synthetic/logs/natural_$tag.log" 2>&1
