"""Use frozen training artifacts. Neither held-out nor replication examples are used for fitting."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
import bench
from . import study
HASHES={f:h for h,f in (s.split() for s in Path('neural/weights.sha256').read_text().splitlines())}

def load(key,seed=810,lr=.035):
    assert key in study.ALL
    prefix=Path('neural/dev')/study.name(key,seed,lr)
    for ext in ('.json','.npz'):
        file=str(prefix)+ext
        assert HASHES[file]==sha256(Path(file).read_bytes()).hexdigest()
    m=bench.read(str(prefix)+'.json')
    assert m['key']==key and m['seed']==seed and m['lr']==lr
    train=bench.block('train')+bench.block('train',1)
    assert list(map(tuple,m['blocks']))==([] if key in study.GATE else train)
    assert all(h in ('town','harbor') and s<1000 for s,h in train)
    assert m['n']==(0 if key in study.GATE else 640)
    with np.load(str(prefix)+'.npz',allow_pickle=False) as data:
        m['params']=[data['arr_'+str(j)] for j in range(len(data.files))]
    assert [v.size for v in m['params']]==m['modules']
    for v in m['params']:v.setflags(write=False)
    return m

def evaluate(key,M,histories,variant='plain'):
    assert key==M['key'] and variant in ('plain','paraphrase')
    histories=list(histories)
    assert len(histories)==len(set(histories))>0
    assert all(s>=1000 for s,h in histories)
    return study.evaluate(key,M,histories,variant)
