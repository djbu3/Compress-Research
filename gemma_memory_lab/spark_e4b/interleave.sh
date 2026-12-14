#!/usr/bin/env bash
set -eu
umask 077
while docker ps -a --format '{{.Names}}' | grep -q '^e4-study1411-j$'; do sleep 5; done
while [ "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -lt 30000000 ]; do sleep 5; done
bash run_training.sh >fit.log 2>&1
