"""Read old scored identifiers, then verify the new sample directly from release indices."""
import gzip
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent
S7 = D.parents[1] / 'learned_structures'
C = Path(os.environ.get('FEWREL_CACHE', Path.home()/'.cache'/'learned_structures'/'fewrel'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert __debug__
    old_ids = set()
    old_files = sorted((S7 / 'results' / 'final-few').glob('*_few.gz'))
    assert old_files, 'Requires one or more saved Study 7 transfer panels'
    for f in old_files:
        with gzip.open(f) as src:
            traces = json.load(src)['natural']['rows']
        ids = Counter(r['key'] for r in traces)
        assert len(ids) == 288 and set(ids.values()) == {2}
        if old_ids:
            assert old_ids == set(ids)
        old_ids = set(ids)
    for row in (S7/'transfer'/'source.sha256').read_text().splitlines():
        digest, fn = row.split()
        if fn in ('train_wiki.json', 'val_wiki.json'):
            assert digest == sha(C/fn)
    for name, expected in json.loads((D/'overlap.json').read_bytes())['sha256'].items():
        assert sha(D/name) == expected
    pool = {k: json.loads((C/(k+'.json')).read_bytes()) for k in ('train_wiki','val_wiki')}
    blind = json.loads((D/'blind.json').read_bytes())
    key = json.loads((D/'key.json').read_bytes())
    assert len(blind) == len(key) == 72
    groups = Counter()
    seen = [set() for _ in range(5)]

    def check(source, example=None, label=None):
        split, pid, idx = source.split('/')
        row = pool[split][pid][int(idx)]
        assert pid in ('P22','P25','P40')
        child, parent = (row['t'], row['h']) if pid == 'P40' else (row['h'], row['t'])
        entities = {child[1], parent[1]}
        assert len(entities) == 2 and all(len(e[2]) == 1 for e in (child,parent))
        c, p = child[2][0], parent[2][0]
        assert set(c).isdisjoint(p)
        for span in (c,p):
            assert span == list(range(min(span), max(span)+1))
        marked = list(row['tokens'])
        anonymous = list(marked)
        for span, name in zip(sorted([c,p],reverse=True), ['@Owen','@Nora']):
            marked[min(span):max(span)+1] = [name]
            anonymous[min(span):max(span)+1] = ['@']
        def normalized(tokens):
            return ' '.join(' '.join(tokens).lower().split())
        features = [{source}, {frozenset(entities)}, {normalized(row['tokens'])},
                    {normalized(anonymous)}, entities]
        if example:
            assert all(a.isdisjoint(b) for a,b in zip(seen,features))
            assert set(example) == {'id','text'}
            assert example['id'] == label['id'] and label['pid'] == pid
            assert example['text'] == ' '.join(marked)
            assert label['first_child'] == int(c[0] < p[0])
            groups[pid,label['first_child']] += 1
        for a,b in zip(seen,features):
            a.update(b)
    for source in old_ids:
        check(source)
    for i,(example,label) in enumerate(zip(blind,key,strict=True),1):
        assert label['id']==f'n{i:02}'
        check(label['source'],example,label)
    assert len(groups)==6 and set(groups.values())=={12}
    print(len(old_files), 'old trace files, 288 old IDs. All 72 new labels, exact visible tokens, six strata and five exclusion tests passed.')
    if '--confirm' in sys.argv:
        groups.clear()
        for name, expected in json.loads((D/'confirm_overlap.json').read_bytes())['sha256'].items():
            assert sha(D/name) == expected
        blind = json.loads((D/'confirm.json').read_bytes())
        key = json.loads((D/'confirm_key.json').read_bytes())
        assert len(blind) == len(key) == 48
        for i,(example,label) in enumerate(zip(blind,key,strict=True),1):
            assert label['id']==f'c{i:02}'
            check(label['source'],example,label)
        assert len(groups)==6 and set(groups.values())=={8}
        print('All 48 additional rows independently verified. Zero overlap with 288 + 72 by all five criteria.')


if __name__=='__main__':
    main()
