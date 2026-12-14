#!/usr/bin/env bash
set -euo pipefail
umask 077
image=sha256:2a6de0b03f973f931bcc072e517d94ae6048545a317d8b93ddd75ccaa9144a07
mkdir -p tune
exec docker run --rm --gpus all --network none --user "$(id -u):$(id -g)" \
  --name e4-study1411-train --shm-size=4g -e HOME=/tmp -e HF_HOME=/tmp/hf \
  -e HF_HUB_OFFLINE=1 -e DO_NOT_TRACK=1 -e OMP_NUM_THREADS=2 \
  -e TOKENIZERS_PARALLELISM=false -e PYTORCH_ALLOC_CONF=expandable_segments:True \
  -v "$PWD/model:/model:ro" -v "$PWD/tune:/work" \
  -v "$PWD/train.py:/src/train.py:ro" -v "$PWD/preference.py:/src/preference.py:ro" \
  -v "$PWD/jobs.py:/src/jobs.py:ro" -v "$PWD/controlled.py:/src/controlled.py:ro" \
  -w /work --entrypoint python3 "$image" -Bu /src/train.py
