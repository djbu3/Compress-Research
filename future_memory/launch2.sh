#!/bin/bash
set -euo pipefail
# SPARK is an existing authenticated private SSH alias, not an endpoint to publish.
sshargs=(-o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 -i "$HOME/.ssh/dgx_spark" "${SPARK:?}")
case "$1" in
start) tar cf - gpu2.sh inference2.py views.py prompts2.json writers.json incoming.json initial.json | ssh "${sshargs[@]}" 'umask 077; cd ~/future9_1214 && test -d cache && test ! -e cache2 && tar xf - && bash gpu2.sh' ;;
resume) ssh "${sshargs[@]}" 'cd ~/future9_1214 && bash gpu2.sh' ;;
get) ssh "${sshargs[@]}" 'cd ~/future9_1214 && tar czf - cache2' | tar xzf - ;;
*) exit 2 ;;
esac
