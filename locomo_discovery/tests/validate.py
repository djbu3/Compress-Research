"""Validate the private release offline. No weights or network required."""
from common import *
from codec import decode,restore
from memory import unpack,plain,tokens
from judge import panel
from policies import quant
def main():
    t0=now();n=0;steps=0;max_cost=collections.Counter()
    for h in TEST:
        raw=read(f'snap/{h}/raw.json')
        switch=Path('deployment',h,'switch.z').read_bytes()
        assert plain(decode(restore(switch)[0]))==raw['memory']
        assert len(panel(h))==len(read(f'jobs/test/{h}.json')['qs'])
        for name in ['mini','e5','ce','ext','chunks']:
            assert read(f'emb/test/{h}/{name}.json')['digest']==sha(Path('jobs/test',h+'.json').read_bytes())
        for path in Path('chron',h).glob('*.json'):
            snap=read('snap/'+h+'/'+path.name);previous='';hist=read(path);limit=snap['cap']
            for step,r in enumerate(hist,1):
                assert r['step']==step and r['prior']==sha(previous) and r['sha']==sha(r['state'])
                assert r['text_bytes']==len(r['state'].encode()) and (not limit or r['tokens']<=limit)
                previous=r['state'];steps+=1;max_cost[limit]=max(max_cost[limit],r['tokens'])
            assert snap['memory']==previous and snap['tokens']==tokens(previous)
            n+=1
        with np.load(f'emb/test/{h}/mini.npz') as a:
            d=a['raw__one']
            for k in [1,4,8,16]:
                r,b=quant(d,k);assert len(b)==len(d)*(384*k//8+2*(k in [4,8]))
    print('checked states',n,'updates',steps,'maximum tokens',max_cost)
    tables=readcsv('tables/report/scores.csv');assert len(tables)==1120*20
    for r in tables:
        assert int(r['n'])==(1001 if r['kind']=='positive' else 334)
        assert sum(int(r[c]) for c in 'complete missing conflict lost'.split())==int(r['n'])
        if r['cut'].startswith('b'):assert float(r['spent'])<=int(r['cut'][1:])
    for path in ['reread/checks.csv','extension/checks.csv']:
        print(path,collections.Counter((r['initial']=='E',r['second']=='E') for r in readcsv(path)))
    assert all(i['match']=='1' for i in readcsv('tables/report/payloads.csv'))
    prior={(r['arm'],r['cut']):float(r['rate']) for r in readcsv(BASE/'tables/review/main.csv') if r['cohort']=='comparison' and r['kind']=='positive' and r['category']=='all'}
    delta=[]
    for r in tables:
        a='raw' if r['arm']=='raw_all' else r['arm'];cut=r['cut']
        if r['rank']=='mini' and r['kind']=='positive' and (a,cut) in prior:
            d=float(r['rate'])-prior[a,cut]
            if cut=='full':assert abs(d)<1e-5
            if abs(d)>1e-5:delta.append((a,cut,round(d,4)))
    print('MiniLM rerun vs earlier archive, point differences',delta)
    print('Verified',len(tables),'summary rows. Elapsed',now()-t0)
if __name__=='__main__':main()
