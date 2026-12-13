#!/usr/bin/env bash
# From an intact archive, stage a disposable study for a partial or full replay.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
case "${1:-}" in
  stage|stage-frozen)
    ./run -c 'import freeze; freeze.verify()'
    root=$(mktemp -d)
    sub="$root/learned_structures"
    sib="$root/Five_Second_Memory_20261213/five_second_memory"
    mkdir -p "$sib" "$sub"/{checks,models,logs,results,research}
    cp -a ../Five_Second_Memory_20261213/five_second_memory/{world.py,assets} "$sib/"
    cp -a *.py run PROTOCOL.md FINAL.md plans.lock plans transfer textbase "$sub/"
    cp -a checks/*.py checks/replay.sh "$sub/checks/"
    cp -a research/scores.py research/local.py "$sub/research/"
    chmod +x "$sub/run"
    if [[ "$1" == stage-frozen ]]; then cp models/*.pt "$sub/models/"; fi
    echo "$1" >"$sub/.scratch"
    echo "$sub"
    exit 0 ;;
esac
[[ -f .scratch ]] || { echo "Stage and cd into the scratch directory first." >&2; exit 2; }
task() {
    local tag=$1
    shift
    printf '%q ' ./run "$@" >>logs/commands
    printf '\n' >>logs/commands
    /usr/bin/time -f 'exit=%x wall=%e cpu=%U sys=%S rss_KiB=%M' -o "logs/$tag.time" ./run "$@" | tee "logs/$tag.log"
}
case "${1:-}" in
  fit)
    [[ $(cat .scratch) == stage ]] || { echo "Use a trainable stage." >&2; exit 2; }
    task gate checks/gate.py
    task isolation checks/learned.py
    task controls trial.py dev oracle,hand,linear,cnn,transformer,shuffle .012
    task controls2 trial.py dev linear,cnn,transformer .006
    task A-dev explore.py dev A 17 .012
    task Bdev explore.py dev B 17 .012
    for seed in 17 53; do
      for lr in .012 .006; do
        task "repA-$seed-$lr" explore.py rep cnn,cfboth,unpaired,margin,orient,orientationcontrol,shortest,longest "$seed" "$lr"
        task "repB-$seed-$lr" explore.py rep ptrMask,ptrClosedMask,ptrRandom,ptrKeyRule,ptrCopy,ptrClass "$seed" "$lr"
      done
    done
    task Cdev contrast.py dev
    task Ddev nuisance.py dev ptrDual,ptrNeg,ptrDualClass,ptrMask,ptrCopy,ptrRandom 17 .012
    ./run -c 'import freeze; print(freeze.verify())' ;;
  score)
    ./run -c 'import freeze; print(freeze.verify())'
    task rawdev raw.py dev
    for panel in axes few test; do
      if [[ ! -f results/final-$panel/DONE ]]; then task "final-$panel" final.py "$panel" run; fi
    done
    task final-raw raw.py final ;;
  summarize)
    [[ -f results/search-dev/ptrMask_17_0.012.gz ]] || { echo "Requires development scores in the same scratch study." >&2; exit 2; }
    ./run research/scores.py ;;
  *) echo 'Use stage, stage-frozen, fit, score, or summarize.' >&2; exit 2 ;;
esac
