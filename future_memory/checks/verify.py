from lib9 import *
from grading import keys
from scoring import hashx
import itertools
assert read('natural/locked.json')==keys()
w=read('writers.json');a=read('incoming.json')
G={r['id']:r for r in read('natural/packets.json')}
assert len(w)==72 and len(G)==len(a)==96
for i,r in a.items():
    assert w[r['prefix']]+r['extra']==G[i]['history'] and r['turn']==G[i]['utterance']
    assert set(r)=={'prefix','extra','turn'}
for f,n in [('inference',1297),('replay',1248)]:
    D=read(f'results/{f}.json.gz')
    assert len(D)==n
    for z in D.values():
        assert z['sha']==hashx(z['prompt']) and z['inputs']==cost(z['prompt'].encode())
        assert z['outputs']==len(z['logp']) and z['finish']=='stop'
print('prompt and token records verified')
for s in ['dev2','eval']:
    a=rows(f'results/{s}/cases.csv')
    assert len(a)==(192 if s=='dev2' else 768)
    assert all(int(r['present'])==1 for r in a)
    for r in a:
        if r['method'] in ['log','delta','ordered','atom','distinct']:
            assert float(r['action'])==float(r['exact'])==float(r['clean'])==1
R=rows('results/ranked.csv')
assert len(R)==384 and sum(float(z['saving_with_delta'])>0 for z in R)==202
assert not any(float(z['saving_with_delta'])>0 and float(z['usable'])>=.25 for z in R)
for z in rows('results/transfer/means.csv'):
    if z['k']=='2':
        assert float(z['usable'])<=float(z['both'])<=float(z['third'])<=float(z['best'])
print('primary outcomes and held-out arithmetic verified')
for t in rows('results/lang/scores.csv'):
    a=next(z for z in rows('results/replay_summary.csv') if z['method']==t['method'] and z['reader']=='resolve')
    assert t['locked']==a[dict(native='native',pairs='world',follow1='first',follow2='second')[t['panel']]]
print('independent cache joins match')
