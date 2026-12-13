#!/bin/bash
set -eu
for i in $(seq 1 120); do
  if curl --silent --fail --max-time 5 http://127.0.0.1:18723/v1/models > served.json; then
    ./run_local.sh chain.py pilot conv-41 --horizon 3 --workers 8 > pilot.log 2>&1
    ./run_local.sh validate.py pilot | tee pilot_check.log
    break
  fi
  sleep 4
done
test -f pilot_check.log
