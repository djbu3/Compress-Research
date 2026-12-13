set -euo pipefail
cd ~/discovery_1213
getfiles(){
  dest=$1; repo=$2; rev=$3; shift 3
  mkdir -p "$dest"
  for x in config.json special_tokens_map.json tokenizer_config.json tokenizer.json "$@" model.safetensors; do
    if ! test -s "$dest/$x"; then
      curl -fsSL --retry 3 "https://huggingface.co/$repo/resolve/$rev/$x" -o "$dest/$x.part" && mv "$dest/$x.part" "$dest/$x"
    fi
    sha256sum "$dest/$x"
  done
}
getfiles ce cross-encoder/ms-marco-MiniLM-L6-v2 233902d25c440f23af6f7d6e94d2946bac0bee0a vocab.txt
getfiles e5 intfloat/e5-small-v2 ffb93f3bd4047442299a41ebb6fa998a38507c52 vocab.txt
getfiles bge BAAI/bge-reranker-base 2cfc18c9415c912f9d8155881c133215df768a70 sentencepiece.bpe.model
