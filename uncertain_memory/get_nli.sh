#!/bin/bash
set -euo pipefail
mkdir -p "$HOME/.cache/uncertain8/nli"
cd "$HOME/.cache/uncertain8/nli"
for p in config.json tokenizer.json tokenizer_config.json added_tokens.json special_tokens_map.json model.safetensors; do
  if [[ ! -s "$p" ]]; then
    curl -fsSL --proto '=https' --proto-redir '=https' --max-time 125 --retry 2 "https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall/resolve/a150876415327c80daeff35ca6f68f5ed8cf5c24/$p" -o "$p.tmp"
    mv "$p.tmp" "$p"
  fi
  sha256sum "$p"
done
