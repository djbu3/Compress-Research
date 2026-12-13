#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
source <(sed -n '/^one(){/,/^}/p' neural/jobs.sh)
case "$1" in
 smoke)
  one smoke_adapter neural/replicate.py smoke nn,linear,hidden,phrase,deep,hard,joint,marginal,grammar,schema
  one smoke_leak neural/replicate.py smoke check
  one smoke_report neural/replicate.py smoke summary
  ;;
 rep)
  for k in nn linear hidden phrase deep hard joint marginal grammar schema;do
   if [[ -f neural/rep/$k.gz && -f neural/logs/rep_$k.time ]] && grep -q '^exit=0 ' neural/logs/rep_$k.time;then continue;fi
   one "rep_$k" neural/replicate.py rep "$k"
  done
  one rep_report neural/replicate.py rep summary
  ;;
 *) exit 2;;
esac
