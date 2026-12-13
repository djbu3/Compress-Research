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
getfiles mini sentence-transformers/all-MiniLM-L6-v2 1110a243fdf4706b3f48f1d95db1a4f5529b4d41
