set -eu
mkdir -p ~/locomo_1213/model
cd ~/locomo_1213/model
base=https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507-FP8/resolve/8591804019c8b22094c3b5b4454e0edc05dffc98
for f in LICENSE config.json generation_config.json merges.txt tokenizer.json tokenizer_config.json vocab.json model.safetensors; do
  curl -fLsS --retry 3 "$base/$f" -o "$f"
  sha256sum "$f"
done
