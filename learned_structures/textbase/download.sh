#!/bin/bash
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"
download_checkpoint() {
  local target=$1 model=$2 revision=$3 manifest=$4 file
  mkdir -p "$target"
  for file in config.json tokenizer.json tokenizer_config.json special_tokens_map.json model.safetensors; do
    if [[ ! -s "$target/$file" ]]; then
      curl --proto '=https' --proto-redir '=https' -fsSL --connect-timeout 15 --retry 2 --max-time 120 "https://huggingface.co/$model/resolve/$revision/$file" -o "$target/$file.partial"
      mv "$target/$file.partial" "$target/$file"
    fi
  done
  (cd "$target" && sha256sum -c "$manifest")
}
download_checkpoint "${TEXT_CE_MODEL:-$HOME/.cache/memory-text/ms-marco-TinyBERT-L2-v2}" cross-encoder/ms-marco-TinyBERT-L2-v2 81d1926f67cb8eee2c2be17ca9f793c7c3bd20cc "$here/ce.sha256"
download_checkpoint "${TEXT_DENSE_MODEL:-$HOME/MEMORY_RESEARCH/.local/models/all-MiniLM-L6-v2}" sentence-transformers/all-MiniLM-L6-v2 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 "$here/dense.sha256"
