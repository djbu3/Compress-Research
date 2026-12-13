set -eu
mkdir -p ~/retrieval_1213/judge
cd ~/retrieval_1213/judge
base=https://huggingface.co/Qwen/Qwen3-8B-FP8/resolve/220b46e3b2180893580a4454f21f22d3ebb187d3
for f in LICENSE config.json tokenizer_config.json generation_config.json merges.txt vocab.json tokenizer.json model.safetensors.index.json model-00001-of-00002.safetensors model-00002-of-00002.safetensors; do
  curl -fLsS --retry 3 "$base/$f" -o "$f"
  sha256sum "$f"
done
