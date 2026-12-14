set -eu
while [ ! -s g/dev_distill_linked_0.result ]; do sleep 5; done
for mode in brief ground; do
  python3 arms.py g "$mode" linked --panel dev
  python3 arms.py r "$mode" linked --panel dev
done
bash grade.sh dev_brief_linked_0 dev_ground_linked_0
