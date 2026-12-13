#!/bin/bash
set -eu
url=https://raw.githubusercontent.com/thunlp/FewRel/278a2315d2138810a379cd8d5718914dc56e2582/data
cd "$(dirname "$0")"
cache="${FEWREL_CACHE:-$HOME/.cache/learned_structures/fewrel}"
mkdir -p "$cache"
for f in train_wiki.json val_wiki.json pid2name.json; do
  if [ ! -s "$cache/$f" ]; then
    curl -fSs --retry 2 --connect-timeout 8 --max-time 100 "$url/$f" -o "$cache/$f.part"
    mv "$cache/$f.part" "$cache/$f"
  fi
done
if [ -f source.sha256 ]; then
  source_file="$PWD/source.sha256"
  (cd "$cache" && sha256sum --check "$source_file")
else
  (cd "$cache" && sha256sum train_wiki.json val_wiki.json pid2name.json)
fi
