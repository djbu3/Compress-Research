#!/bin/bash
set -eu
cd "$(dirname "$0")"
tag=$1; limit=$2; shift 2
mkdir -p logs
printf '%s %s ' "$(date -u +%FT%TZ)" "$(git rev-parse --short HEAD)" >>logs/commands
printf '%q ' ./timeit.sh "$tag" "$limit" "$@" >>logs/commands
printf '\n' >>logs/commands
/usr/bin/time -f 'exit=%x wall=%e cpu=%U sys=%S rss_KiB=%M' -o logs/$tag.time timeout -k 1 "$limit" ./run "$@" >logs/$tag.log 2>&1 || { tail -15 logs/$tag.log; cat logs/$tag.time; exit 1; }
tail -5 logs/$tag.log; cat logs/$tag.time
