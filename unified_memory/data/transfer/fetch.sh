#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
TM2_CACHE="${TM2_CACHE:-$HOME/.cache/transfer10}"
mkdir -p "$TM2_CACHE"
base='https://raw.githubusercontent.com/google-research-datasets/Taskmaster/d92cb6af3005f1dc09c39e75e7daf4a04905e00b/TM-2-2020/data'
for f in flights hotels music sports
do
    if [[ ! -f "$TM2_CACHE/$f.json" ]]
    then
        curl --fail --silent --show-error --location "$base/$f.json" --output "$TM2_CACHE/$f.part"
        mv "$TM2_CACHE/$f.part" "$TM2_CACHE/$f.json"
    fi
done
(cd "$TM2_CACHE" && sha256sum -c -) < tm2.sha256
