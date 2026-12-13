#!/bin/bash
set -euo pipefail
sha256sum "$HOME/locomo_1213/model/"{model.safetensors,tokenizer.json} | sed 's| .*/|  |'
exec timeout 570 docker run --rm --gpus all --network none --name future9-repeat-1214 --shm-size=4g --user "$(id -u):$(id -g)" -e HOME=/tmp -e VLLM_HOST_IP=127.0.0.1 -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 -e VLLM_USE_DEEP_GEMM=0 -e VLLM_DISABLED_KERNELS=DeepGemmFp8BlockScaledMMKernel -e HF_HUB_OFFLINE=1 -e HF_HOME=/tmp/hf -e TOKENIZERS_PARALLELISM=false -e OMP_NUM_THREADS=2 -v "$PWD:/work" -v "$HOME/locomo_1213/model:/model:ro" -w /work --entrypoint python3 vllm/vllm-openai:qwen38 -Bu inference2.py
