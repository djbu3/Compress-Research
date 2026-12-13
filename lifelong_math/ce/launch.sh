#!/bin/bash
set -euo pipefail
cd "$HOME/math_lifelong_1213/ce"
mkdir -p score
exec docker run --rm --gpus all --network none --name math-ce-1213 --shm-size=2g --user "$(id -u):$(id -g)" -e HOME=/tmp -e HF_HUB_OFFLINE=1 -e HF_HOME=/tmp/hf -e TOKENIZERS_PARALLELISM=false -e OMP_NUM_THREADS=2 -v "$PWD:/work" -v "$HOME/discovery_1213/ce:/work/ce:ro" -v "$HOME/locomo_1213/model:/model:ro" -w /work --entrypoint python3 vllm/vllm-openai:qwen38 -Bu src/matched_ce.py
