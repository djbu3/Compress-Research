#!/usr/bin/env bash
# Use the original Spark study container and mounted checkpoint offline.
set -euo pipefail
umask 077
lab=$(cd "$(dirname "$0")/.." && pwd -P)
model=${1:-"$HOME/gemma4lab_1214_1411/model"}
root=${2:-"$HOME/mnemo-private/belief-20261215"}
image=sha256:2a6de0b03f973f931bcc072e517d94ae6048545a317d8b93ddd75ccaa9144a07
if [[ ! -f "$model/model.safetensors" ]]; then
    echo 'Pass the local Spark model folder and a private output folder as arguments.' >&2
    exit 2
fi
model=$(cd "$model" && pwd -P)
mkdir -p "$root"
root=$(cd "$root" && pwd -P)
case "$root/" in
    "$(cd "$lab/.." && pwd -P)/"*|"$model/"*) echo 'Choose private output outside the checkout and model.' >&2; exit 2 ;;
esac
echo "Spark host output: $root"
exec docker run --rm --pull=never --network none --gpus all --shm-size=4g \
  --user "$(id -u):$(id -g)" --entrypoint bash -e HOME=/tmp -e HF_HOME=/tmp/hf \
  -e PYTORCH_ALLOC_CONF=expandable_segments:True \
  -v "$lab:/repo/gemma_memory_lab:ro" -v "$model:/model:ro" -v "$root:/work" \
  -w /repo/gemma_memory_lab "$image" belief/run.sh spark /model /work
