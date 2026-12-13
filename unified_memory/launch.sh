#!/bin/bash
set -euo pipefail
sshargs=(-o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 -i "$HOME/.ssh/dgx_spark" "${SPARK:?}")
case "$1" in
write) tar cf - gpu.sh worker.py prompts.json inputs.json | ssh "${sshargs[@]}" 'umask 077; mkdir ~/unified10_1214 && cd ~/unified10_1214 && tar xf - && bash gpu.sh write' ;;
small|large) extra=''; if [ "$1" = small ]; then extra='extra.json lookup.json post.json journal.py'; fi; tar cf - gpu.sh worker.py prompts.json contexts.json $extra | ssh "${sshargs[@]}" "cd ~/unified10_1214 && tar xf - && bash gpu.sh $1" ;;
get) case "$2" in write|small|large) ssh "${sshargs[@]}" "cd ~/unified10_1214 && tar czf - $2" | tar xzf - ;; *) exit 2 ;;esac ;;
resume) case "$2" in write|small|large) ssh "${sshargs[@]}" "cd ~/unified10_1214 && bash gpu.sh $2" ;; *) exit 2 ;;esac ;;
*) exit 2 ;;
esac
