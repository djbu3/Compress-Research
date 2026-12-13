#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p assets
url='https://huggingface.co/datasets/voidful/MuSiQue/resolve/main/musique_ans_v1.0_dev.jsonl'
f=assets/musique_ans_v1.0_dev.jsonl
s=15fa63794d18a94ce12411aca6e2327e65b6e83b0b1490efab3f1962e48abf3b
if [[ ! -f "$f" ]]; then
    curl -fsSL --connect-timeout 10 --max-time 120 "$url" -o "$f.tmp"
    printf '%s  %s\n' "$s" "$f.tmp" | sha256sum --check
    mv "$f.tmp" "$f"
fi
printf '%s  %s\n' "$s" "$f" | sha256sum --check
wc -c -l "$f"
