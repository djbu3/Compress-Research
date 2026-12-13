#!/bin/bash
set -euo pipefail
case "$1" in
 large)
 root="$HOME/.cache/huggingface/hub"
 model=/models/models--nvidia--Qwen3.8-27B-NVFP4/snapshots/482ca0f3832238542f8f5295dde86b5f22711d80
 target=/models
 ;;
 write|small)
 root="$HOME/locomo_1213/model";model=/model;target=/model
 sha256sum "$root/"{model.safetensors,tokenizer.json} | sed 's| .*/|  |'
 ;;
 *) exit 2 ;;
esac
docker image inspect vllm/vllm-openai:qwen38 --format "{{.Id}}"
exec timeout 1100 docker run --rm --gpus all --network none --name unity10-"$1" --shm-size=4g --user "$(id -u):$(id -g)" -e HOME=/tmp -e VLLM_HOST_IP=127.0.0.1 -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 -e VLLM_USE_DEEP_GEMM=0 -e VLLM_DISABLED_KERNELS=DeepGemmFp8BlockScaledMMKernel -e HF_HUB_OFFLINE=1 -e HF_HOME=/tmp/hf -e TOKENIZERS_PARALLELISM=false -e OMP_NUM_THREADS=2 -e MODEL="$model" -v "$PWD:/work" -v "$root:$target:ro" -w /work --entrypoint python3 vllm/vllm-openai:qwen38 -Bu worker.py "$1"
