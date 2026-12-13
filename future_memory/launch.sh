#!/bin/bash
set -euo pipefail
# SPARK is an existing authenticated private SSH alias, not an endpoint to publish.
sshargs=(-o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 -i "$HOME/.ssh/dgx_spark" "${SPARK:?}")
case "$1" in
start) tar cf - gpu.sh inference.py views.py prompts.json writers.json incoming.json | ssh "${sshargs[@]}" 'umask 077; mkdir ~/future9_1214 && cd ~/future9_1214 && tar xf - && bash gpu.sh' ;;
resume) ssh "${sshargs[@]}" 'cd ~/future9_1214 && bash gpu.sh' ;;
get) ssh "${sshargs[@]}" 'cd ~/future9_1214 && tar czf - cache' | tar xzf - ;;
*) exit 2 ;;
esac
