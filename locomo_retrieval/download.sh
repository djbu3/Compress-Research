set -eu
mkdir -p ~/retrieval_1213/nli
cd ~/retrieval_1213/nli
base=https://huggingface.co/cross-encoder/nli-distilroberta-base/resolve/b14d131f9d32668a5e6a982729b57ff6ed5dfcbd
for f in config.json tokenizer_config.json tokenizer.json special_tokens_map.json model.safetensors; do
  curl -fLsS --retry 3 "$base/$f" -o "$f"
  sha256sum "$f"
done
cat config.json
