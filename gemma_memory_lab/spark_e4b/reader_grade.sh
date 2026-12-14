set -eu
for tag in dev_brief_linked_0 dev_direct_linked_0 dev_direct_raw_0 dev_ground_linked_0; do
  while [ ! -s "r/$tag.result" ]; do sleep 4; done
  python3 evaluate.py r "$tag" --panel dev --targets dev_targets --enqueue
done
touch r/STOP
