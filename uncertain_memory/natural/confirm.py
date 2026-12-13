"""Second disjoint natural-language panel, with the same sampling rules as sample.py."""
import json, re, sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
SRC = OUT.parents[1] / 'learned_structures' / 'transfer'
sys.path.insert(0, str(SRC))
import fewrel as f


def norm(s):
    return ' '.join(s.casefold().split())


def save(filename, data):
    b = (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode()
    p = OUT / filename
    if p.exists():
        assert p.read_bytes() == b, 'changed panel: ' + filename
    else:
        with p.open('xb') as out:
            out.write(b)
    return f.digest(b)


def main():
    assert __debug__
    old, _ = f.panel()
    assert len(old) == 288 and f.digest(f.serialize(old)) == (SRC / 'panel.sha256').read_text().strip()
    pool = {}
    for split in ('train_wiki', 'val_wiki'):
        data = json.loads((f.C / (split + '.json')).read_bytes())
        for pid in f.PIDS:
            for i, row in enumerate(data.get(pid, [])):
                v = f.spans(row)
                if not v:
                    continue
                text, hf = v
                pair = frozenset([row['h'][1], row['t'][1]])
                key = f'{split}/{pid}/{i}'
                pool[key] = (pair, norm(text), norm(' '.join(row['tokens'])), text, pid, hf ^ (pid=='P40'))
    def signature(keys):
        return [set(keys), {pool[k][0] for k in keys}, {pool[k][1] for k in keys},
                {pool[k][2] for k in keys}, {q for k in keys for q in pool[k][0]}]
    prior = [k for k, *_ in old]
    for k, text, y, p in old:
        assert pool[k][3:] == (text, p, y)
    first_bytes = (OUT/'key.json').read_bytes()
    assert f.digest(first_bytes)=='fe7aceefeafa921834b1e62ab267b6a4c520666c11a39299701ecd92930d6377'
    first = [r['source'] for r in json.loads(first_bytes)]
    assert len(first)==72
    seen = signature(prior + first)
    selected, cells = [], Counter()
    for k in sorted(pool, key=lambda k: f.digest('uncertain-8-confirm-sample-v1/' + k)):
        pair, _, _, text, pid, y = pool[k]
        if cells[pid, y] >= 8 or re.search(r'\b(?:nora|owen)\b', text, re.I):
            continue
        sig = signature([k])
        if any(a & b for a,b in zip(seen, sig)):
            continue
        for a, b in zip(seen, sig):
            a.update(b)
        selected.append(k)
        cells[pid,y] += 1
    assert len(selected) == 48, cells
    assert set(cells.values()) == {8}
    new = signature(selected)
    assert list(map(len,new)) == [48]*4 + [96]
    dims = ('source','pair','masked','original','entity')
    overlap = {dim:len(a&b) for dim,a,b in zip(dims,new,signature(prior+first))}
    assert not any(overlap.values())
    blind, labels = [], []
    for i,k in enumerate(sorted(selected, key=lambda k:f.digest('uncertain-8-confirm-permute-v1/' + k)), 1):
        _, _, _, text, p, y = pool[k]
        a,b,c = text.split('@')
        question = a + '@Nora' + b + '@Owen' + c
        assert re.findall('@[a-zA-Z]+', question)==['@Nora','@Owen']
        id_ = f'c{i:02}'
        blind.append(dict(id=id_,text=question))
        labels.append(dict(id=id_,first_child=y,pid=p,source=k))
    sha = {k:save(k, d) for k,d in [('confirm.json',blind),('confirm_key.json',labels)]}
    log = dict(rows=len(selected),study7=len(old),study8_first=len(first),pool_after_span_filter=len(pool),overlap=overlap,
               cell_counts={f'{p}/{y}':v for (p,y),v in sorted(cells.items())},sha256=sha)
    save('confirm_overlap.json',log)
    print(json.dumps(log,indent=2))

if __name__=='__main__':
    main()
