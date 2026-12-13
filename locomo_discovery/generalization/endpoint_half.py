"""Budget-specific Half endpoint control. Uses prior Pair32 logits only."""
import csv
import gzip
import hashlib
import json
import statistics
import time
from collections import defaultdict
from tokenizers import Tokenizer
from endpoints import base, ordered, out, PrefixCache
from projection import TOKENIZER, TOKENIZER_SHA, verify, ROOT, put
from retriever import CAPS
from score import metrics, table


def half_members(group, pair_cost, budget, ranks):
    if len(group) == 1 or 2 * pair_cost <= budget:
        return group
    assert any(k in ranks for k in group)
    return (min(group, key=lambda k: (ranks.get(k, 10**9), k)),)


def render(groups, cells, ranks, cache, budget):
    payload = ''
    emitted = []
    groups_seen = []
    ids = set()
    cost = 0
    for g in groups:
        text = ''.join(cells[i][0] for i in g)
        pair_cost = len(cache.encode(text).ids)
        chosen = half_members(g, pair_cost, budget, ranks)
        groups_seen.append((g, pair_cost, chosen))
        for i in chosen:
            if i in ids:
                continue
            ids.add(i)
            candidate = payload + cells[i][0]
            n = len(cache.encode(candidate).ids)
            if n > budget:
                assert cost <= budget
                return dict(groups=groups_seen, ranked=emitted+[i], cost=cost, over=n,
                            loc=[cells[k][1] for k in emitted],
                            sha256=hashlib.sha256(payload.encode()).hexdigest())
            payload = candidate
            emitted.append(i)
            cost = n
    raise ValueError('Insufficient cached tail')


def tests():
    assert half_members((8,), 400, 256, {}) == (8,)
    assert half_members((1,2), 128, 256, {}) == (1,2)
    assert half_members((1,2), 129, 256, {1:5,2:5}) == (1,)
    assert half_members((1,2), 129, 256, {2:3}) == (2,)
    class CharCache:
        def encode(self, text):
            return type('Encoding', (), {'ids': text})
    # First pair costs 4. The overlapping next pair costs 5 before deduplication.
    # Since the already-returned chunk wins, skip its shorter neighbor.
    r = render([(1,2),(2,3),(4,)], {1:('a',1),2:('bbb',2),3:('cc',3),4:('ddddd',4)},
               {2:0,3:1}, CharCache(), 8)
    assert r['ranked']==[1,2,4] and r['cost']==4 and r['over']==9
    assert r['groups'][1][1:]==(5,(2,))
    print('Half tests passed',flush=True)


def generate():
    tests()
    verify(TOKENIZER,TOKENIZER_SHA)
    tok=Tokenizer.from_file(str(TOKENIZER))
    extra=json.loads((out/'supplement.json').read_text())
    matched=defaultdict(int)
    max_pair=0
    start=time.perf_counter()
    with (base/'candidates.jsonl').open() as src, gzip.open(base/'lme_results.jsonl.gz','rt') as logits, (out/'traces.jsonl').open() as prev, (out/'half_traces.jsonl').open('x') as fp:
        for j,(d,b) in enumerate(zip(map(json.loads,src),map(json.loads,prev),strict=True),1):
            assert d['case']==b['case']==j+11
            bs=b['methods']['Both']
            gs=ordered(d,json.loads(next(logits)))
            cells={int(k):v for k,v in d['cells'].items()}
            ranks={k:n for n,k in enumerate(d['one']+extra.get(str(d['case']),[]))}
            cache=PrefixCache(tok)
            traced={}
            for cap in CAPS:
                p=f't{cap}'
                r=render(gs,cells,ranks,cache,cap)
                n=len(r['loc'])
                assert r['cost']<=cap<r['over'] and n+1==len(r['ranked'])
                max_pair=max(max_pair,max(v[1] for v in r['groups']))
                same=(bs['ranked'][:n+1]==r['ranked'] and [n,r['cost']]==bs['points'][p])
                if all(g==chosen for g,c,chosen in r['groups']):
                    assert same
                matched[p]+=int(same)
                traced[p]=r
            put(fp,dict(case=d['case'],points=traced))
            if j%100==0:print(j,round(time.perf_counter()-start,2),flush=True)
        stats=json.loads(next(logits))['stats']
        verify(base/'lme_inputs.jsonl.gz',stats['input_sha'])
        assert not logits.read().strip() and j==488
    print('Through-overflow prefix matches vs Both', dict(matched), 'of',j,'max visited group cost',max_pair,flush=True)


def score():
    with (ROOT/'offline'/'test.jsonl').open() as f:
        labels={d['case']:d for d in map(json.loads,f) if not d['abstain']}
    cells=defaultdict(list)
    outcomes=[]
    with (out/'half_traces.jsonl').open() as fp:
        for d in map(json.loads,fp):
            i=d['case']
            if i not in labels:
                continue
            targets=set(labels[i]['targets'])
            marks=set(map(tuple,labels[i]['marked']))
            for p,r in d['points'].items():
                n=len(r['loc'])
                sessions={loc[0] for loc in r['loc']}
                item=dict(case=i,method='Half',budget=p,gold=len(targets),distinct=len(sessions),n=n,
                          tokens=r['cost'],**metrics(r['loc'],n,targets,marks))
                outcomes.append(item)
                for z in ('all','one' if len(targets)==1 else 'multi'):
                    cells[p,z].append(item)
    assert len(outcomes)==459*4
    table(out/'half_per_query.csv',outcomes)
    summary=[]
    for (p,z),items in cells.items():
        assert len(items)=={'all':459,'one':165,'multi':294}[z]
        fields=['all','partial','any','marked_all','marked_partial','joint','distinct','n','tokens','empty']
        summary.append(dict(method='Half',budget=p,targets=z,queries=len(items),
                **{k:statistics.fmean(r[k] for r in items) for k in fields}))
    table(out/'half_summary.csv',summary)
    with (out/'summary.csv').open() as f:
        refs={(r['method'],r['budget']):r for r in csv.DictReader(f) if r['targets']=='all'}
    rows={(r['budget'],r['targets']):r for r in summary}
    def pct(x):return f"{100*float(x):.2f}"
    def pair(r):return f"{pct(r['all'])} / {pct(r['marked_all'])}"
    for cap in CAPS:
        p=f't{cap}'
        row=[str(cap)]
        for z in ('all','one','multi'):
            r=rows[p,z]
            row.append(f"{pair(r)} / {r['distinct']:.3f}")
        row.extend(f"{rows[p,'all'][k]:.2f}" for k in ('n','tokens'))
        row.extend(pair(refs[m,p]) for m in ('Both','HigherBM25'))
        print('| '+' | '.join(row)+' |')
    print('Scored',len(outcomes),'Half outcomes')


if __name__=='__main__':
    generate()
    score()
