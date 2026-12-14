set -eu
for arm in "$@"; do
 while [ ! -s "g/$arm.result" ]; do sleep 6; done
 python3 evaluate.py g "$arm" --panel dev --targets dev_targets --enqueue
done
