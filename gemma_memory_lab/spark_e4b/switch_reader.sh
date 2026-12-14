#!/usr/bin/env bash
# Private DGX only. Release just this study's completed Gemma worker after
# verifying all queued work is persisted and both reader briefs are staged.
set -eu
umask 077
while [ ! -s r/reserved_ground_linked_0.job ] || [ ! -s r/reserved_brief_linked_0.job ]; do sleep 8; done
for f in g/*.job; do
  while [ ! -s "${f%.job}.result" ]; do sleep 8; done
done
touch g/STOP
while docker ps -a --format '{{.Names}}' | grep -q '^e4-study1411-g$'; do sleep 8; done
while [ "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -lt 24000000 ]; do sleep 10; done
exec bash reader_start.sh r
