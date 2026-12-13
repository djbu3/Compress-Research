#!/bin/bash
set -euo pipefail
root=$PWD
parent=$(mktemp -d)
python3 research/setup_copy.py "$parent/work"
cd "$parent/work"
git init -q
git -c user.name='Reproduction' -c user.email='private@localhost' commit --allow-empty -qm 'Clean local replay'
./trial environment world_test.py
./trial boundaries tests/gate.py
./trial oracle tests/exact.py
./trial neuralGradient neural/study.py gradient
./trial development baselines.py gate classical plain
./trial endtoend finalrun.py --smoke
./run - "$root" <<'PY'
from bench import *
root=Path(sys.argv[1]);assert read('data/pass.json')==read(root/'data/pass.json')
n=0
for f in sorted(Path('scores/baselines').glob('*.gz'))+sorted(Path('scores/debugfinal').glob('*.gz')):
    a,b=gz(f),gz(root/f)
    if 'mirror' in str(f):
        def scrub(x):return [{k:v for k,v in t.items() if not k.endswith('ms')} for t in x['rows']]
        assert scrub(a)==scrub(b)
    else:
        for x,y in zip(a['rows'],b['rows'],strict=True):
            for k in ('seed','family','items','tokens','bytes','steps','pres','full'):
                assert x[k]==y[k],(f,k)
    n+=1
print(n,'score files identical for item judgments, positions and state traces, timing ignored')
assert n==60
PY
./trial training neural/study.py dev linear 810 0.035
./run - "$root" <<'PY'
from bench import *
root=Path(sys.argv[1])
p=Path('neural/dev/linear_810_035')
x,y=(np.load(t.with_suffix('.npz')) for t in [p,root/p])
assert all(np.array_equal(x[k],y[k]) for k in x.files)
for v in ['plain','paraphrase']:
    a,b=(gz(t.with_suffix('.gz'))[v] for t in [p,root/p])
    assert [t['items'] for t in a['rows']]==[t['items'] for t in b['rows']]
print('independently refit linear weights and all 320 development items identical')
PY
cat logs/*.time
echo 'CLEAN PASS'
