#!/bin/bash
set -eu
cd ~/retrieval_1213
mkdir -p screen
docker run --rm --gpus all --network none --user "$(id -u):$(id -g)" -e HF_HUB_OFFLINE=1 -e HF_HOME=/tmp/hf -e TOKENIZERS_PARALLELISM=false -e OMP_NUM_THREADS=2 -v "$PWD:/work" -w /work --entrypoint python3 vllm/vllm-openai:qwen38 -Bu screen.py "$@"
