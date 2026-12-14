set -eu
M=$HOME/.cache/huggingface/hub/models--nvidia--Qwen3.8-27B-NVFP4/snapshots/482ca0f3832238542f8f5295dde86b5f22711d80
for file in "$M"/model-0*.safetensors; do
    actual=$(sha256sum "$file" | cut -d' ' -f1)
    test "$actual" = "$(basename "$(readlink "$file")")"
    echo "$actual"
done > judge.sha256
while [ "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -lt 34500000 ]; do sleep 10; done
exec bash judge_start.sh j
