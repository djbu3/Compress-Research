#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p neural/logs
one(){
 local name="$1"
 shift
 printf '%s %s ' "$(date -u +%FT%TZ)" "$(git log -1 --format=%h -- neural/study.py)" >>neural/logs/commands
 printf '%q ' "$@" >>neural/logs/commands
 echo >>neural/logs/commands
 /usr/bin/time -o "neural/logs/$name.time" -f 'exit=%x wall=%e user=%U sys=%S peak_kib=%M' timeout -k 1 7 ./run "$@" >"neural/logs/$name.log" 2>&1 || { tail -12 "neural/logs/$name.log"; return 1; }
 tail -2 "neural/logs/$name.log"
}
dev(){
 local key="$1" seed="$2" rate="$3"
 local file="${key}_${seed}_${rate}"
 [[ -s neural/dev/$file.gz && -s neural/logs/$file.time ]] && grep -q '^exit=0 ' neural/logs/$file.time && return 0
 one "$file" neural/study.py dev "$key" "$seed" "0.$rate"
}
case "${1:-}" in
 smoke)
  one gradient neural/study.py gradient
  one smoke1 neural/study.py tiny bm25,schema,grammar,nn,linear,joint 810 0.035
  one smoke2 neural/study.py tiny hidden,phrase,deep,side,binary,names 810 0.035
  one smoke3 neural/study.py tiny digits,sorted,hard,plain,rare,shuffle 810 0.035
  one smoke4 neural/study.py tiny local,backward,nodate,nopolarity,marginal 810 0.035
  one smokeledger neural/ledger.py tiny
  ;;
 dev)
  for key in bm25 schema grammar nn linear joint hidden phrase deep side binary names digits sorted hard plain rare shuffle local backward nodate nopolarity marginal; do dev "$key" 810 035; done
  one ledger neural/ledger.py dev
  ;;
 sensitivity)
  for key in linear phrase deep hidden "$2";do
    dev "$key" 810 012
    dev "$key" 411 035
    dev "$key" 411 012
  done
  one sensitivity neural/ledger.py dev
  ;;
 *) echo 'smoke, dev, sensitivity METHOD'; exit 2;;
esac
